# -*- coding: utf-8 -*-
"""祝福语支持换行：输入框改 textarea，渲染时按宽度折行而不是横向压扁。

星绘系列：drawCustomLine 改为多行绘制（支持 \\n 与自动折行），输入框改 textarea，
         移动端 DOM 与导出图片同步折行。
经典系列：祝福语输入框改 textarea，标题按字数自动缩小字号并保留手动换行。
脚本可重复执行：已注入时用正则原地替换，便于调参。
"""
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"

AURORA = ["aurora-gold.html", "aurora-dream.html", "aurora-cosmic.html",
          "aurora-classic.html", "aurora-ice.html", "aurora-pink.html"]
CLASSIC = ["dream-gold.html", "dream.html", "cosmic.html",
           "classic.html", "ice.html", "pink.html"]

# ---------------------------------------------------------------- 星绘系列

AURORA_INPUT_OLD = ('<input id="greeting-text" type="text" maxlength="60" '
                    'value="Merry Christmas" disabled="" aria-label="祝福语">')
AURORA_INPUT_NEW = ('<textarea id="greeting-text" rows="3" maxlength="120" disabled="" '
                    'aria-label="祝福语">Merry Christmas</textarea>')

AURORA_HINT_OLD = "<p>不勾选时保留原版 Merry Christmas。</p>"
AURORA_HINT_NEW = ("<p>不勾选时保留原版 Merry Christmas。支持回车换行，最多 120 字。</p>")

AURORA_CSS_OLD = (".text-settings input[type=text]{box-sizing:border-box;width:100%;"
                  "padding:8px;border-radius:6px;font:inherit}")
AURORA_CSS_NEW = (AURORA_CSS_OLD +
                  "\n.text-settings textarea{box-sizing:border-box;width:100%;padding:8px;"
                  "border-radius:6px;font:inherit;line-height:1.5;resize:vertical;min-height:64px}")

AURORA_MOBILE_OLD = "  overflow-wrap:anywhere; }"
AURORA_MOBILE_NEW = "  overflow-wrap:anywhere; white-space:pre-line; }"

WRAP_FN = r"""/* 中文避头尾：这些标点不能落在行首，遇到时把它们留在上一行 */
const LINE_START_FORBIDDEN = /^[，。！？、；：,.!?;:）」』】》”’%]/;

function wrapCustomLines(context, value, maxWidth) {
  const out = [];
  for (const para of String(value).split(/\r?\n/)) {
    if (!para) { out.push(''); continue; }
    /* 中文逐字、英文按词切分，避免把单词从中间断开 */
    const tokens = para.match(/[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]|[^\s\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]+|\s+/g) || [para];
    let line = '';
    for (const token of tokens) {
      const test = line + token;
      const overflow = line && context.measureText(test).width > maxWidth;
      if (overflow && !LINE_START_FORBIDDEN.test(token)) {
        out.push(line.replace(/\s+$/, ''));
        line = token.replace(/^\s+/, '');
      } else {
        line = test;
      }
    }
    out.push(line.replace(/\s+$/, ''));
  }
  return out.length ? out : [''];
}

"""

DRAW_OLD = """function drawCustomLine(context, value, center, baseline, maxWidth, size, opacity) {
  if (!value || opacity <= 0) return;
  context.save();
  context.globalAlpha = opacity;
  context.textAlign = 'center';
  context.font = size + 'px "Great Vibes", "KaiTi", cursive';
  const measured = context.measureText(value).width;
  if (measured > maxWidth) {
    context.translate(center, 0);
    context.scale(maxWidth / measured, 1);
    center = 0;
  }
  context.shadowColor = 'rgba(152,202,245,.65)';
  context.shadowBlur = 18;
  context.lineWidth = 1;
  context.strokeStyle = 'rgba(14,34,54,.7)';
  context.strokeText(value, center, baseline);
  const silver = context.createLinearGradient(0, baseline - size, 0, baseline + 8);
  silver.addColorStop(0, '#fff');
  silver.addColorStop(.6, '#ecf5ff');
  silver.addColorStop(1, '#bdd5e8');
  context.fillStyle = silver;
  context.fillText(value, center, baseline);
  context.restore();
}
"""

DRAW_NEW = """function drawCustomLine(context, value, center, baseline, maxWidth, size, opacity) {
  if (!value || opacity <= 0) return;
  context.save();
  context.globalAlpha = opacity;
  context.textAlign = 'center';
  /* WISH-WRAP 超出宽度时折行并逐级缩小字号，不再横向压扁 */
  const maxLines = 3;
  let fontSize = size;
  let lines = [];
  for (let pass = 0; pass < 8; pass++) {
    context.font = fontSize + 'px "Great Vibes", "KaiTi", cursive';
    lines = wrapCustomLines(context, value, maxWidth);
    if (lines.length <= maxLines || fontSize <= size * 0.5) break;
    fontSize = Math.max(size * 0.5, fontSize - size * 0.08);
  }
  const lineHeight = fontSize * 1.32;
  context.shadowColor = 'rgba(152,202,245,.65)';
  context.shadowBlur = 18;
  context.lineWidth = 1;
  context.strokeStyle = 'rgba(14,34,54,.7)';
  for (let i = 0; i < lines.length; i++) {
    const y = baseline + i * lineHeight;
    if (!lines[i]) continue;
    context.strokeText(lines[i], center, y);
    const silver = context.createLinearGradient(0, y - fontSize, 0, y + 8);
    silver.addColorStop(0, '#fff');
    silver.addColorStop(.6, '#ecf5ff');
    silver.addColorStop(1, '#bdd5e8');
    context.fillStyle = silver;
    context.fillText(lines[i], center, y);
  }
  context.restore();
}
"""

EXPORT_OLD = """      ctx.font = 'italic ' + Math.round(40 * scale) + 'px Georgia,"Times New Roman",serif';
      ctx.fillStyle = '#eaf4ff';
      ctx.fillText(wish, out.width / 2, out.height * 0.91);
"""

EXPORT_NEW = """      ctx.fillStyle = '#eaf4ff';
      /* WISH-WRAP 导出图同样折行，避免长祝福语被截断或压扁 */
      var wishSize = Math.round(40 * scale);
      var wishLines = [];
      for (var pass = 0; pass < 8; pass++) {
        ctx.font = 'italic ' + wishSize + 'px Georgia,"Times New Roman",serif';
        wishLines = wrapCustomLines(ctx, wish, out.width * 0.86);
        if (wishLines.length <= 4 || wishSize <= 16) break;
        wishSize = Math.max(16, Math.round(wishSize * 0.88));
      }
      for (var li = 0; li < wishLines.length; li++) {
        ctx.fillText(wishLines[li], out.width / 2, out.height * 0.88 + li * wishSize * 1.3);
      }
"""

AURORA_MARK = "/* WISH-WRAP 超出宽度时折行并逐级缩小字号，不再横向压扁 */"


def patch_aurora(path):
    html = path.read_text(encoding="utf-8")

    if AURORA_MARK in html:
        # 已注入：原地替换，便于调参重跑
        html, n1 = re.subn(
            r"(?:/\* 中文避头尾[^\n]*\nconst LINE_START_FORBIDDEN = [^\n]*\n\n)?"
            r"function wrapCustomLines\(context, value, maxWidth\) \{.*?\n\}\n",
            lambda m: WRAP_FN.rstrip("\n") + "\n", html, count=1, flags=re.S)
        html, n2 = re.subn(
            r"function drawCustomLine\(context, value, center, baseline, maxWidth, size, opacity\) \{.*?\n\}\n",
            lambda m: DRAW_NEW, html, count=1, flags=re.S)
        html, n3 = re.subn(
            r"      ctx\.font = 'italic ' \+ Math\.round\(40 \* scale\).*?\n      \}\n",
            lambda m: EXPORT_NEW, html, count=1, flags=re.S)
        # 导出块若已是新版（首次注入时已替换），允许 0 次匹配
        if (n1, n2) != (1, 1) or n3 not in (0, 1):
            raise SystemExit("重跑替换失败 %s：wrap=%d draw=%d export=%d"
                             % (path.name, n1, n2, n3))
        path.write_text(html, encoding="utf-8")
        print("更新换行参数 %-22s" % path.name)
        return

    for label, old in (("输入框", AURORA_INPUT_OLD), ("提示", AURORA_HINT_OLD),
                       ("面板样式", AURORA_CSS_OLD), ("移动端样式", AURORA_MOBILE_OLD),
                       ("drawCustomLine", DRAW_OLD), ("导出绘制", EXPORT_OLD)):
        if html.count(old) != 1:
            raise SystemExit("锚点异常 %s [%s]：%d 处" % (path.name, label, html.count(old)))

    html = html.replace(AURORA_INPUT_OLD, AURORA_INPUT_NEW, 1)
    html = html.replace(AURORA_HINT_OLD, AURORA_HINT_NEW, 1)
    html = html.replace(AURORA_CSS_OLD, AURORA_CSS_NEW, 1)
    html = html.replace(AURORA_MOBILE_OLD, AURORA_MOBILE_NEW, 1)
    html = html.replace(DRAW_OLD, WRAP_FN + DRAW_NEW, 1)
    html = html.replace(EXPORT_OLD, EXPORT_NEW, 1)
    path.write_text(html, encoding="utf-8")
    print("已注入换行   %-22s" % path.name)


# ---------------------------------------------------------------- 经典系列

CLASSIC_INPUT_OLD = ('<input type="text" id="greeting-input" class="setup-input" '
                     'placeholder="Merry Christmas" value="Merry Christmas" maxlength="25">')
CLASSIC_INPUT_NEW = ('<textarea id="greeting-input" class="setup-input" rows="3" '
                     'placeholder="Merry Christmas" maxlength="120">Merry Christmas</textarea>')

CLASSIC_REVEAL_OLD = "            document.getElementById('main-title').innerText = greeting;"
CLASSIC_REVEAL_NEW = ("            document.getElementById('main-title').innerText = greeting;\n"
                      "            if (window.__fitTitle) window.__fitTitle(greeting);")

CLASSIC_SHARE_OLD = "    if (title) title.innerText = text;"
CLASSIC_SHARE_NEW = ("    if (title) title.innerText = text;\n"
                     "    if (window.__fitTitle) window.__fitTitle(text);")

CLASSIC_STYLE_ANCHOR = '<style id="share-link-style">'
CLASSIC_STYLE_NEW = """<style id="share-link-style">
/* WISH-WRAP 祝福语支持换行：输入框改 textarea，标题按字数自动缩小字号 */
textarea.setup-input{resize:vertical;min-height:64px;line-height:1.5;font-size:14px}
#main-title{white-space:pre-line;text-wrap:balance;max-width:92vw}
#main-title[data-len="long"]{font-size:min(5vw,34px)!important;letter-spacing:3px!important;line-height:1.4}
#main-title[data-len="xlong"]{font-size:min(3.6vw,24px)!important;letter-spacing:2px!important;line-height:1.45}
#share-to{white-space:pre-line;max-width:92vw}
"""

CLASSIC_FIT_ANCHOR = "  window.__applyShareView = function () {"
CLASSIC_FIT_NEW = """  window.__fitTitle = function (text) {
    var el = document.getElementById('main-title');
    if (!el) return;
    var len = String(text || '').replace(/\\s/g, '').length;
    el.setAttribute('data-len', len > 60 ? 'xlong' : (len > 26 ? 'long' : 'normal'));
  };

  window.__applyShareView = function () {"""

# 重跑时用于定位已注入的 __fitTitle 块（不含 __applyShareView 那一行，避免重复）
FIT_BLOCK_RE = re.compile(
    r"  window\.__fitTitle = function \(text\) \{.*?\n  \};\n\n",
    re.S)
# 首次注入时若锚点被写坏（历史遗留），用这个修复
FIT_BROKEN = ("    var el = document.getElementById('main-title');\n"
              "    if (!el) return;\n"
              "    var len = String(text || '').replace(/\\s/g, '').length;\n"
              "    el.setAttribute('data-len', len > 60 ? 'xlong' : (len > 26 ? 'long' : 'normal'));\n"
              "  };\n\n"
              "  window.__applyShareView = function () {  window.__applyShareView = function () {")
FIT_FIXED = ("  window.__fitTitle = function (text) {\n"
             "    var el = document.getElementById('main-title');\n"
             "    if (!el) return;\n"
             "    var len = String(text || '').replace(/\\s/g, '').length;\n"
             "    el.setAttribute('data-len', len > 60 ? 'xlong' : (len > 26 ? 'long' : 'normal'));\n"
             "  };\n\n"
             "  window.__applyShareView = function () {")

CLASSIC_MARK = "/* WISH-WRAP 祝福语支持换行：输入框改 textarea，标题按字数自动缩小字号 */"


def patch_classic(path):
    html = path.read_text(encoding="utf-8")

    # 修复历史遗留：早期重跑把 __fitTitle 函数头吃掉、__applyShareView 重复
    if FIT_BROKEN in html:
        html = html.replace(FIT_BROKEN, FIT_FIXED, 1)
        path.write_text(html, encoding="utf-8")
        print("修复损坏     %-22s" % path.name)
        return

    if CLASSIC_MARK in html:
        html, n1 = re.subn(
            r"textarea\.setup-input\{[^}]*\}\n"
            r"#main-title\{[^}]*\}\n"
            r"#main-title\[data-len=\"long\"\]\{[^}]*\}\n"
            r"#main-title\[data-len=\"xlong\"\]\{[^}]*\}\n"
            r"#share-to\{[^}]*\}\n",
            lambda m: CLASSIC_STYLE_NEW.split("\n", 1)[1].lstrip("\n"),
            html, count=1)
        html, n2 = FIT_BLOCK_RE.subn(
            lambda m: CLASSIC_FIT_NEW.split("\n", 1)[1], html, count=1)
        if (n1, n2) != (1, 1):
            raise SystemExit("重跑替换失败 %s：style=%d fit=%d" % (path.name, n1, n2))
        path.write_text(html, encoding="utf-8")
        print("更新换行参数 %-22s" % path.name)
        return

    for label, old in (("输入框", CLASSIC_INPUT_OLD), ("标题赋值", CLASSIC_REVEAL_OLD),
                       ("分享视图", CLASSIC_SHARE_OLD), ("样式锚点", CLASSIC_STYLE_ANCHOR),
                       ("fit 锚点", CLASSIC_FIT_ANCHOR)):
        if html.count(old) != 1:
            raise SystemExit("锚点异常 %s [%s]：%d 处" % (path.name, label, html.count(old)))

    html = html.replace(CLASSIC_INPUT_OLD, CLASSIC_INPUT_NEW, 1)
    html = html.replace(CLASSIC_REVEAL_OLD, CLASSIC_REVEAL_NEW, 1)
    html = html.replace(CLASSIC_SHARE_OLD, CLASSIC_SHARE_NEW, 1)
    html = html.replace(CLASSIC_STYLE_ANCHOR, CLASSIC_STYLE_NEW, 1)
    html = html.replace(CLASSIC_FIT_ANCHOR, CLASSIC_FIT_NEW, 1)
    path.write_text(html, encoding="utf-8")
    print("已注入换行   %-22s" % path.name)


if __name__ == "__main__":
    for name in AURORA:
        patch_aurora(SITE / name)
    for name in CLASSIC:
        patch_classic(SITE / name)
    print("完成：%d 页" % (len(AURORA) + len(CLASSIC)))
