# -*- coding: utf-8 -*-
"""
修正「爱心」形态的光晕：不再复用五角星的放射星芒。

背景：星绘系列 12 条射线是画死在 corona 贴图里的，drawRadiantStar 无论
window.__topShape 是什么都会 drawImage(corona)，于是爱心顶着五角星的光芒，
看起来很假。

做法：在 createRadiantStar 里另建一张 coronaHeart 画布（柔和径向辉光 +
心形描边光晕，无射线），绘制时按形状二选一。

幂等：已注入 HEART-GLOW-FIX 的页面跳过。
重跑 build_aurora.py 后需再跑一次本脚本（add_heart.py 也已同步更新）。

用法：python tools/fix_heart_glow.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
MARKER = "HEART-GLOW-FIX"

AURORA = ["aurora-gold.html", "aurora-dream.html", "aurora-cosmic.html",
          "aurora-classic.html", "aurora-ice.html", "aurora-pink.html"]

# 插在 metalHeart 之后、corona 之前，复用同作用域的 heartOutline
HEART_CORONA = """  // HEART-GLOW-FIX 爱心专用光晕：柔和辉光 + 心形光晕，不使用五角星射线
  const coronaHeart = document.createElement('canvas');
  coronaHeart.width = coronaHeart.height = 768;
  const heartOptics = coronaHeart.getContext('2d');
  heartOptics.translate(384, 384);
  heartOptics.scale(2, 2);
  const cssRGBA = (v, a) => `rgba(${v.map((x) => Math.round(x * 255)).join(',')},${a})`;
  const heartGlow = heartOptics.createRadialGradient(0, 0, 2, 0, 0, 124);
  heartGlow.addColorStop(0, cssRGBA(SETTINGS.whiteColor, .50));
  heartGlow.addColorStop(.14, cssRGBA(SETTINGS.champagneColor, .30));
  heartGlow.addColorStop(.34, cssRGBA(SETTINGS.festiveRed, .14));
  heartGlow.addColorStop(.62, cssRGBA(SETTINGS.festiveRed, .05));
  heartGlow.addColorStop(1, cssRGBA(SETTINGS.festiveRed, 0));
  heartOptics.fillStyle = heartGlow;
  heartOptics.fillRect(-124, -124, 248, 248);
  /* 心形柔光：单层大模糊，只靠 shadow 出光、填充近乎透明，避免出现硬边与分层色带 */
  heartOptics.save();
  heartOptics.scale(2.5, 2.5);
  heartOptics.translate(0, -1.2);
  heartOptics.shadowColor = cssRGBA(SETTINGS.festiveRed, .62);
  heartOptics.shadowBlur = 58;
  heartOptics.fillStyle = cssRGBA(SETTINGS.festiveRed, .015);
  heartOptics.fill(heartOutline);
  heartOptics.restore();

"""

ANCHOR = "  const corona = document.createElement('canvas');"
DRAW_OLD = "  context.drawImage(corona, -radius, -radius, radius * 2, radius * 2);"
DRAW_NEW = ("  context.drawImage(window.__topShape === 'star' ? corona : coronaHeart,\n"
            "    -radius, -radius, radius * 2, radius * 2);")

# 爱心本体比五角星略小，放大一点让两者视觉分量接近
HEART_SIZE_OLD = "  context.drawImage(window.__topShape === 'star' ? metal : metalHeart, -64, -64, 128, 128);"
HEART_SIZE_NEW = ("  if (window.__topShape === 'star') {\n"
                  "    context.drawImage(metal, -64, -64, 128, 128);\n"
                  "  } else {\n"
                  "    context.drawImage(metalHeart, -74, -70, 148, 148);\n"
                  "  }")


def patch(path):
    html = path.read_text(encoding="utf-8")
    if MARKER in html:
        print("跳过（已修正）", path.name)
        return
    if html.count(ANCHOR) != 1:
        raise SystemExit("锚点异常 %s：%d 处" % (path.name, html.count(ANCHOR)))
    if html.count(DRAW_OLD) != 1:
        raise SystemExit("绘制锚点异常 %s：%d 处" % (path.name, html.count(DRAW_OLD)))
    if html.count(HEART_SIZE_OLD) != 1:
        raise SystemExit("心形锚点异常 %s：%d 处" % (path.name, html.count(HEART_SIZE_OLD)))
    html = html.replace(ANCHOR, HEART_CORONA + ANCHOR, 1)
    html = html.replace(DRAW_OLD, DRAW_NEW, 1)
    html = html.replace(HEART_SIZE_OLD, HEART_SIZE_NEW, 1)
    path.write_text(html, encoding="utf-8")
    print("修正爱心光晕 %-22s" % path.name)


def main():
    for name in AURORA:
        patch(SITE / name)


if __name__ == "__main__":
    main()
