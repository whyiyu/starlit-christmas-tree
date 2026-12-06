# -*- coding: utf-8 -*-
"""
发布站点的访问保护要求每个页面 URL 都带 ?sharecode=xxx。
本脚本做两件事：
  1. 页面内所有站内链接自动补上当前 URL 的 sharecode（选择页卡片、返回入口等）
  2. 「生成专属链接」生成的 URL 保留 sharecode，否则朋友打开发现 403

幂等。需在 build_aurora.py / build_classic.py / add_heart.py / add_share_link.py 之后运行。
用法：python tools/fix_sharecode.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
MARKER = "SHARECODE-AWARE"

PATCH_SCRIPT = """<script>
/* SHARECODE-AWARE 发布站的访问码随站内链接传递 */
(function () {
  var code = new URLSearchParams(location.search).get('sharecode');
  if (!code) return;
  document.querySelectorAll('a[href]').forEach(function (a) {
    var href = a.getAttribute('href');
    if (!href || /^(https?:|mailto:|tel:|javascript:|#)/i.test(href)) return;
    var u = new URL(href, location.href);
    if (!u.searchParams.has('sharecode')) u.searchParams.set('sharecode', code);
    a.setAttribute('href', href + (href.indexOf('?') >= 0 ? '&' : '?') + 'sharecode=' + encodeURIComponent(code));
  });
})();
</script>
"""

# 两处「生成链接」都先清空 search，必须把访问码加回来
CLASSIC_GEN_OLD = """    var url = new URL(location.href);
    url.search = '';
    url.hash = '';
    if (name) url.searchParams.set('to', name);"""
CLASSIC_GEN_NEW = """    var url = new URL(location.href);
    var shareCode = new URLSearchParams(location.search).get('sharecode');
    url.search = '';
    url.hash = '';
    if (shareCode) url.searchParams.set('sharecode', shareCode);
    if (name) url.searchParams.set('to', name);"""

AURORA_GEN_OLD = """  const url = new URL(location.href);
  url.search = '';
  url.hash = '';
  url.searchParams.set('to', recipientInput.value.trim() || 'XXX');"""
AURORA_GEN_NEW = """  const url = new URL(location.href);
  const shareCode = new URLSearchParams(location.search).get('sharecode');
  url.search = '';
  url.hash = '';
  if (shareCode) url.searchParams.set('sharecode', shareCode);
  url.searchParams.set('to', recipientInput.value.trim() || 'XXX');"""


def patch(path, gen_old, gen_new, gen_expected):
    html = path.read_text(encoding="utf-8")
    if MARKER in html:
        print("跳过（已处理）", path.name)
        return
    if gen_expected and html.count(gen_old) != 1:
        raise SystemExit("生成链接锚点异常 %s: %d" % (path.name, html.count(gen_old)))
    if gen_expected:
        html = html.replace(gen_old, gen_new, 1)
    html = html.replace("</body>", PATCH_SCRIPT + "\n</body>", 1)
    path.write_text(html, encoding="utf-8")
    print("补访问码 %-22s" % path.name)


def main():
    classic = ["dream-gold.html", "dream.html", "cosmic.html",
               "classic.html", "ice.html", "pink.html"]
    aurora = ["aurora-gold.html", "aurora-dream.html", "aurora-cosmic.html",
              "aurora-classic.html", "aurora-ice.html", "aurora-pink.html"]
    for name in classic:
        patch(SITE / name, CLASSIC_GEN_OLD, CLASSIC_GEN_NEW, True)
    for name in aurora:
        patch(SITE / name, AURORA_GEN_OLD, AURORA_GEN_NEW, True)
    patch(SITE / "index.html", "", "", False)


if __name__ == "__main__":
    main()
