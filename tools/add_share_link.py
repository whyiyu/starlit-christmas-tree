# -*- coding: utf-8 -*-
"""
给经典系列六页接入「生成专属链接」与分享视图。

  生成端：设置页填收件人 + 祝福语 → 生成 ?to=&wish=&hideName= 链接并复制。
  接收端：带参数打开时跳过授权 / 设置页，直接显示 For 名字 + 祝福语。

幂等：已注入的页面跳过。重跑 build_classic.py 后需再跑本脚本。
用法：python tools/add_share_link.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
MARKER = "SHARE-LINK-INJECTED"

DEMO_ANCHOR = """            if (DEMO) {
                document.getElementById('system-loader').style.display = 'none';
                document.getElementById('setup-screen').style.display = 'none';
                document.getElementById('fade-in').classList.add('gone');
                setTimeout(() => { if (window.__demoActivate) window.__demoActivate(); }, 400);
                return;
            }"""
DEMO_NEW = """            if (DEMO || window.__shareView) {
                document.getElementById('system-loader').style.display = 'none';
                document.getElementById('setup-screen').style.display = 'none';
                document.getElementById('fade-in').classList.add('gone');
                if (window.__shareView) window.__applyShareView();
                setTimeout(() => { if (window.__demoActivate) window.__demoActivate(); }, 400);
                return;
            }"""

SIMPLE_ANCHOR = """        window.onload = () => {
            // Start 3D Engine IMMEDIATELY in background
            if (window.startThreeEngine) window.startThreeEngine();"""
SIMPLE_NEW = """        window.onload = () => {
            // Start 3D Engine IMMEDIATELY in background
            if (window.startThreeEngine) window.startThreeEngine();
            if (window.__shareView) {
                document.getElementById('system-loader').style.display = 'none';
                document.getElementById('setup-screen').style.display = 'none';
                window.__applyShareView();
                /* 3D 引擎是模块脚本，onload 时可能还没挂到 window，轮询等它就绪 */
                var shareBoot = setInterval(function () {
                    if (!window.startThreeEngine) return;
                    clearInterval(shareBoot);
                    window.startThreeEngine();
                }, 60);
                setTimeout(function () { clearInterval(shareBoot); }, 8000);
                if (window.activateInteraction) window.activateInteraction();
                return;
            }"""

START_BTN = '<button class="action-btn" onclick="finishSetupAndReveal()">'
SETUP_UI = """            <!-- SHARE-LINK-INJECTED 专属链接 -->
            <div class="setup-group">
                <label class="setup-label">收件人（可选）</label>
                <input type="text" id="recipient-input" class="setup-input" placeholder="留给谁" maxlength="20">
                <label style="display:flex;align-items:center;gap:6px;margin-top:8px;font-size:12px;color:#cfa6c0;cursor:pointer">
                    <input type="checkbox" id="hide-name"> 链接里隐藏名字
                </label>
            </div>
            <button type="button" class="link-btn" onclick="generateShareLink()">生成专属链接</button>
"""

CSS = """<style id="share-link-style">
/* SHARE-LINK-INJECTED */
.link-btn{display:block;width:100%;margin:10px 0 4px;padding:10px;cursor:pointer;
  border:1px solid rgba(255,159,208,.55);border-radius:6px;background:rgba(255,159,208,.08);
  color:#ffc8e4;font:14px/1.3 'Microsoft YaHei',sans-serif;letter-spacing:2px;transition:background .2s}
.link-btn:hover{background:rgba(255,159,208,.18)}
#share-to{position:fixed;left:0;right:0;top:calc(min(7.4vw,52px) + 28px);z-index:20;
  text-align:center;font:400 22px/1.4 Georgia,'Times New Roman',serif;letter-spacing:3px;
  color:#ffc8e4;text-shadow:0 0 24px rgba(255,105,163,.55);pointer-events:none}
#share-to:empty{display:none}
#share-link-btn{position:fixed;right:16px;bottom:14px;z-index:210;cursor:pointer;
  font:12px/1 'Microsoft YaHei',sans-serif;letter-spacing:1px;color:rgba(255,200,228,.72);
  padding:7px 13px;border-radius:999px;border:1px solid rgba(255,159,208,.28);
  background:rgba(0,0,0,.34);-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px)}
#share-link-btn:hover{color:#fff;border-color:rgba(255,159,208,.6);background:rgba(0,0,0,.62)}
body.clean-view #share-link-btn{display:none}
</style>
"""

JS = """<script>
/* SHARE-LINK-INJECTED 生成链接 / 分享视图 */
(function () {
  var params = new URLSearchParams(location.search);
  var wish = params.get('wish');
  var to = params.get('to');
  window.__shareView = wish !== null || to !== null;

  window.__applyShareView = function () {
    var title = document.getElementById('main-title');
    var nameLine = document.getElementById('share-to');
    var text = wish || 'Merry Christmas';
    if (title) title.innerText = text;
    if (nameLine) nameLine.textContent = (to && params.get('hideName') !== '1') ? ('For ' + to) : '';
    var greeting = document.getElementById('greeting-input');
    if (greeting) greeting.value = text;
    var recipient = document.getElementById('recipient-input');
    if (recipient) recipient.value = to || '';
    document.body.classList.add('clean-view');
  };

  function feedback(ok) {
    var labels = ['share-link-btn', 'setup-link-btn'];
    labels.forEach(function (id) {
      var el = document.getElementById(id);
      if (!el) return;
      el.textContent = ok ? '链接已复制' : '链接已生成，请手动复制';
      setTimeout(function () {
        el.textContent = id === 'share-link-btn' ? '生成链接' : '生成专属链接';
      }, 2200);
    });
    if (!ok) window.prompt('复制这条链接发给朋友：', window.__lastShareLink || '');
  }

  function copyFallback(link) {
    var ta = document.createElement('textarea');
    ta.value = link;
    ta.style.cssText = 'position:fixed;left:-9999px;top:0';
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    feedback(ok);
  }

  window.generateShareLink = function () {
    var greeting = document.getElementById('greeting-input');
    var recipient = document.getElementById('recipient-input');
    var text = (greeting && greeting.value.trim()) || 'Merry Christmas';
    var name = (recipient && recipient.value.trim()) || '';
    var hide = document.getElementById('hide-name');
    var url = new URL(location.href);
    url.search = '';
    url.hash = '';
    if (name) url.searchParams.set('to', name);
    if (text && text !== 'Merry Christmas') url.searchParams.set('wish', text);
    if (name && hide && hide.checked) url.searchParams.set('hideName', '1');
    var link = url.toString();
    window.__lastShareLink = link;
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(link).then(function () { feedback(true); },
        function () { copyFallback(link); });
    } else copyFallback(link);
    return link;
  };
})();
</script>
<button type="button" id="share-link-btn" onclick="generateShareLink()">生成链接</button>
"""


def patch(path):
    html = path.read_text(encoding="utf-8")
    if MARKER in html:
        print("跳过（已注入）", path.name)
        return

    # 1. 启动流程：带参时直接进入成品视图
    if html.count(DEMO_ANCHOR) == 1:
        html = html.replace(DEMO_ANCHOR, DEMO_NEW, 1)
    elif html.count(SIMPLE_ANCHOR) == 1:
        html = html.replace(SIMPLE_ANCHOR, SIMPLE_NEW, 1)
    else:
        raise SystemExit("找不到 onload 锚点：" + path.name)

    # 2. 标题下的收件人行
    h1 = '<h1 id="main-title">Merry Christmas</h1>'
    assert html.count(h1) == 1, path.name
    html = html.replace(h1, h1 + '\n    <div id="share-to"></div>', 1)

    # 3. 设置页：收件人输入 + 生成按钮
    assert html.count(START_BTN) == 1, path.name
    html = html.replace(START_BTN, SETUP_UI + '            ' + START_BTN, 1)
    # 给设置页按钮一个 id，便于复制反馈
    html = html.replace('<button type="button" class="link-btn" onclick="generateShareLink()">生成专属链接</button>',
                        '<button type="button" class="link-btn" id="setup-link-btn" onclick="generateShareLink()">生成专属链接</button>', 1)

    # 4. 样式 + 角落按钮 + 逻辑
    html = html.replace('</body>', CSS + JS + '\n</body>', 1)
    path.write_text(html, encoding="utf-8")
    print("注入分享能力 %-20s" % path.name)


def main():
    for name in ["dream-gold.html", "dream.html", "cosmic.html",
                 "classic.html", "ice.html", "pink.html"]:
        patch(SITE / name)


if __name__ == "__main__":
    main()
