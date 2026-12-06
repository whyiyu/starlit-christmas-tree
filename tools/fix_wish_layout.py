# -*- coding: utf-8 -*-
"""竖屏祝福语与收件人重叠 + 桌面端字号偏大 的修正。

竖屏：祝福语改为「向上生长」——以固定的底部基线为准，多行往上排，
      不再向下延伸压到 DOM 层的「For 名字」。
桌面：祝福语与 For 行字号下调，并加宽可用宽度，减少行数。
脚本可重复执行：已注入时用正则原地替换。
"""
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"

AURORA = ["aurora-gold.html", "aurora-dream.html", "aurora-cosmic.html",
          "aurora-classic.html", "aurora-ice.html", "aurora-pink.html"]

MARK = "/* WISH-LAYOUT 竖屏向上生长，避免压到 For 行；桌面端字号下调 */"

# ---- drawCustomLine 增加 anchor 参数（bottom = 末行落在 baseline，多行向上排）
DRAW_OLD = """function drawCustomLine(context, value, center, baseline, maxWidth, size, opacity) {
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

DRAW_NEW = """function drawCustomLine(context, value, center, baseline, maxWidth, size, opacity, anchor) {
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
  /* WISH-LAYOUT 竖屏向上生长，避免压到 For 行；桌面端字号下调 */
  const firstBaseline = anchor === 'bottom'
    ? baseline - (lines.length - 1) * lineHeight
    : baseline;
  context.shadowColor = 'rgba(152,202,245,.65)';
  context.shadowBlur = 18;
  context.lineWidth = 1;
  context.strokeStyle = 'rgba(14,34,54,.7)';
  for (let i = 0; i < lines.length; i++) {
    const y = firstBaseline + i * lineHeight;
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

# ---- draw() 里的布局参数
CALL_OLD = """    const portrait = canvas.height > canvas.width;
    const center = portrait ? 800 : 1300;
    const greetingY = portrait ? 710 : titleY;
    if (!portrait && !hideRecipientInput.checked) drawCustomLine(context, 'For  ' + (recipientInput.value.trim() || 'XXX'), center, titleY - 100, 470, 60, opacity);
    if (customGreetingInput.checked) {
      drawCustomLine(context, greetingInput.value.trim() || 'Merry Christmas', center, greetingY, portrait ? 350 : 480, portrait ? 38 : 58, opacity);
    } else {
      drawGreeting(context, time, scaleY, { start: titleAt, duration: 1.50, center, baseline: greetingY, width: portrait ? 350 : 430 });
    }
"""

CALL_NEW = """    const portrait = canvas.height > canvas.width;
    const center = portrait ? 800 : 1300;
    /* WISH-LAYOUT 竖屏向上生长，避免压到 For 行；桌面端字号下调 */
    const greetingY = portrait ? 668 : titleY;
    if (!portrait && !hideRecipientInput.checked) drawCustomLine(context, 'For  ' + (recipientInput.value.trim() || 'XXX'), center, titleY - 78, 520, 44, opacity);
    if (customGreetingInput.checked) {
      drawCustomLine(context, greetingInput.value.trim() || 'Merry Christmas', center, greetingY, portrait ? 280 : 520, portrait ? 30 : 42, opacity, portrait ? 'bottom' : 'top');
    } else {
      drawGreeting(context, time, scaleY, { start: titleAt, duration: 1.50, center, baseline: greetingY, width: portrait ? 350 : 430 });
    }
"""

# ---- 竖屏 DOM 层：For 行往下挪，与画布祝福语拉开距离
CSS_OLD = ".mobile-greeting { display:none; position:absolute; z-index:5; top:88%; left:4%; width:92%; opacity:0;"
CSS_NEW = ".mobile-greeting { display:none; position:absolute; z-index:5; top:90%; left:4%; width:92%; opacity:0;"


def patch(path):
    html = path.read_text(encoding="utf-8")

    if MARK in html:
        html, n1 = re.subn(
            r"function drawCustomLine\(context, value, center, baseline, maxWidth, size, opacity, anchor\) \{.*?\n\}\n",
            lambda m: DRAW_NEW, html, count=1, flags=re.S)
        html, n2 = re.subn(
            r"    const portrait = canvas\.height > canvas\.width;.*?\n    \}\n",
            lambda m: CALL_NEW, html, count=1, flags=re.S)
        html, n3 = re.subn(
            r"\.mobile-greeting \{ display:none; position:absolute; z-index:5; top:\d+%;",
            lambda m: CSS_NEW.rstrip(";"), html, count=1)
        if (n1, n2, n3) != (1, 1, 1):
            raise SystemExit("重跑替换失败 %s：draw=%d call=%d css=%d"
                             % (path.name, n1, n2, n3))
        path.write_text(html, encoding="utf-8")
        print("更新布局参数 %-22s" % path.name)
        return

    for label, old in (("drawCustomLine", DRAW_OLD), ("draw 调用", CALL_OLD),
                       ("移动端定位", CSS_OLD)):
        if html.count(old) != 1:
            raise SystemExit("锚点异常 %s [%s]：%d 处" % (path.name, label, html.count(old)))

    html = html.replace(DRAW_OLD, DRAW_NEW, 1)
    html = html.replace(CALL_OLD, CALL_NEW, 1)
    html = html.replace(CSS_OLD, CSS_NEW, 1)
    path.write_text(html, encoding="utf-8")
    print("已注入布局   %-22s" % path.name)


if __name__ == "__main__":
    for name in AURORA:
        patch(SITE / name)
    print("完成：%d 页" % len(AURORA))
