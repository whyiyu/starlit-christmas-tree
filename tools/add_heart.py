# -*- coding: utf-8 -*-
"""
树顶形状改为「爱心 / 五角星」互斥二选一（原来两者叠在一起）。

  经典系列：把旧的叠加爱心块替换为独立心形 mesh，与原有星体按 window.__topShape 切换显隐。
  星绘系列：另建一张心形金属贴图，绘制时与五角星贴图二选一 drawImage。

  切换入口：
    - 设置页「树顶形状」两个按钮
    - 画面右下角快捷按钮
    - URL 参数 ?shape=heart|star（分享链接会带上），并记忆到 localStorage

幂等：已注入 TOP-SHAPE-SWITCH 的页面跳过；同时会清理旧的 HEART-ON-STAR 块。
重跑 build_classic.py / build_aurora.py 后需再跑一次本脚本。

用法：python tools/add_heart.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
MARKER = "TOP-SHAPE-SWITCH"

CLASSIC = ["dream-gold.html", "dream.html", "cosmic.html",
           "classic.html", "ice.html", "pink.html"]
# 各页心形主题色：比星体颜色更饱和，避免泛光后发白
HEART_COLORS = {
    "dream-gold.html": "0xffb347",
    "dream.html":      "0x7fe3a8",
    "cosmic.html":     "0xb8cdf5",
    "classic.html":    "0xff6a5c",
    "ice.html":        "0x6fc4f5",
    "pink.html":       "0xff7fb8",
}
AURORA = ["aurora-gold.html", "aurora-dream.html", "aurora-cosmic.html",
          "aurora-classic.html", "aurora-ice.html", "aurora-pink.html"]

OLD_CLASSIC = re.compile(
    r"        // HEART-ON-STAR[\s\S]*?            mainGroup\.add\(heartMesh\);\n        \}\)\(\);\n")
OLD_AURORA = re.compile(
    r"  // HEART-ON-STAR[\s\S]*?  metalContext\.stroke\(heart\);\n\n")

# ---------------------------------------------------------------- 全局状态
GLOBAL_JS = """<script>
/* TOP-SHAPE-SWITCH 树顶形状二选一：URL > localStorage > 默认爱心 */
(function () {
  var params = new URLSearchParams(location.search);
  var shape = params.get('shape');
  if (shape !== 'heart' && shape !== 'star') {
    try { shape = localStorage.getItem('xmas-top-shape'); } catch (e) { shape = null; }
  }
  window.__topShape = (shape === 'star') ? 'star' : 'heart';
  window.__setTopShape = function (next) {
    if (next !== 'heart' && next !== 'star') return;
    window.__topShape = next;
    try { localStorage.setItem('xmas-top-shape', next); } catch (e) {}
    if (window.__applyTopShape) window.__applyTopShape();
    document.querySelectorAll('[data-top-shape]').forEach(function (b) {
      b.classList.toggle('active', b.getAttribute('data-top-shape') === next);
    });
    var fab = document.getElementById('shape-fab');
    if (fab) fab.textContent = next === 'heart' ? '♥ 爱心' : '★ 五角星';
  };
  document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('[data-top-shape]').forEach(function (b) {
      b.classList.toggle('active', b.getAttribute('data-top-shape') === window.__topShape);
    });
    var fab = document.getElementById('shape-fab');
    if (fab) fab.textContent = window.__topShape === 'heart' ? '♥ 爱心' : '★ 五角星';
  });
})();
</script>
"""

# ---------------------------------------------------------------- 经典系列
CLASSIC_HEART = """        // TOP-SHAPE-SWITCH 树顶形状：爱心 / 五角星（互斥二选一）
        (function () {
            const HEART_COLOR = %s;
            const hs = new THREE.Shape();
            hs.moveTo(0, -0.85);
            hs.bezierCurveTo(-1.5, 0.20, -0.70, 1.20, 0, 0.52);
            hs.bezierCurveTo(0.70, 1.20, 1.5, 0.20, 0, -0.85);
            hs.closePath();
            const hg = new THREE.ExtrudeGeometry(hs, {
                depth: 0.14, bevelEnabled: true, bevelSize: 0.05,
                bevelThickness: 0.04, bevelSegments: 2
            });
            hg.center();
            // HEART-MAT-FIX 爱心用独立材质：不沿用星体的自发光，避免被 bloom 冲白；
            // 关闭深度测试，避免被树体粒子遮挡
            const hm = new THREE.MeshBasicMaterial({
                color: HEART_COLOR,
                fog: false, transparent: true, opacity: 0.98, side: THREE.DoubleSide,
                depthTest: false
            });
            const heartMesh = new THREE.Mesh(hg, hm);
            heartMesh.position.copy(star.position);
            heartMesh.scale.setScalar(1.05);
            heartMesh.renderOrder = 10;
            mainGroup.add(heartMesh);
            window.__topHeart = heartMesh;
            window.__topStar = star;
            window.__applyTopShape = function () {
                var isHeart = window.__topShape === 'heart';
                heartMesh.visible = isHeart;
                star.visible = !isHeart;
            };
            window.__applyTopShape();
        })();
"""

CLASSIC_ANIM_OLD = "                starSprite.star.visible = solid > 0.03;"
CLASSIC_ANIM_NEW = """                starSprite.star.visible = solid > 0.03 && window.__topShape !== 'heart';
                if (window.__topHeart) {
                    window.__topHeart.material.opacity = Math.min(0.98, solid * 1.5);
                    window.__topHeart.visible = solid > 0.03 && window.__topShape === 'heart';
                }"""

# ---------------------------------------------------------------- 星绘系列
AURORA_HEART = """  // TOP-SHAPE-SWITCH 另建心形金属贴图，与五角星互斥
  const metalHeart = document.createElement('canvas');
  metalHeart.width = metalHeart.height = 384;
  const heartCtx = metalHeart.getContext('2d');
  heartCtx.translate(192, 192);
  heartCtx.scale(3, 3);
  const heartOutline = new Path2D();
  heartOutline.moveTo(0, 15);
  heartOutline.bezierCurveTo(-27, -3, -17, -20, 0, -9.5);
  heartOutline.bezierCurveTo(17, -20, 27, -3, 0, 15);
  heartOutline.closePath();
  const cssRGB = (v) => `rgb(${v.map((x) => Math.round(x * 255)).join(',')})`;
  const heartGrad = heartCtx.createLinearGradient(-15, -17, 15, 15);
  heartGrad.addColorStop(0, cssRGB(SETTINGS.whiteColor));
  heartGrad.addColorStop(.42, cssRGB(SETTINGS.champagneColor));
  heartGrad.addColorStop(1, cssRGB(SETTINGS.festiveRed));
  heartCtx.fillStyle = heartGrad;
  heartCtx.fill(heartOutline);
  heartCtx.strokeStyle = 'rgba(255,255,255,.85)';
  heartCtx.lineWidth = .65;
  heartCtx.stroke(heartOutline);
  heartCtx.save();
  heartCtx.clip(heartOutline);
  const sheen = heartCtx.createLinearGradient(-17, -15, -2, 10);
  sheen.addColorStop(0, 'rgba(255,255,255,.55)');
  sheen.addColorStop(1, 'rgba(255,255,255,0)');
  heartCtx.fillStyle = sheen;
  heartCtx.fillRect(-32, -32, 34, 34);
  heartCtx.restore();

  // HEART-GLOW-FIX 爱心专用光晕：柔和辉光 + 心形光晕，不使用五角星射线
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
AURORA_DRAW_OLD = "  context.drawImage(metal, -64, -64, 128, 128);"
AURORA_DRAW_NEW = ("  if (window.__topShape === 'star') {\n"
                    "    context.drawImage(metal, -64, -64, 128, 128);\n"
                    "  } else {\n"
                    "    context.drawImage(metalHeart, -74, -70, 148, 148);\n"
                    "  }")
AURORA_CORONA_OLD = "  context.drawImage(corona, -radius, -radius, radius * 2, radius * 2);"
AURORA_CORONA_NEW = ("  context.drawImage(window.__topShape === 'star' ? corona : coronaHeart,\n"
                     "    -radius, -radius, radius * 2, radius * 2);")

# ---------------------------------------------------------------- UI
CLASSIC_UI = """            <!-- TOP-SHAPE-SWITCH 树顶形状 -->
            <div class="setup-group">
                <label class="setup-label">树顶形状</label>
                <div class="shape-switch">
                    <button type="button" data-top-shape="heart" onclick="window.__setTopShape('heart')">♥ 爱心</button>
                    <button type="button" data-top-shape="star" onclick="window.__setTopShape('star')">★ 五角星</button>
                </div>
            </div>
"""
CLASSIC_GREETING = '                <input type="text" id="greeting-input" class="setup-input" placeholder="Merry Christmas" value="Merry Christmas" maxlength="25">\n            </div>\n'

AURORA_UI = """<label>树顶形状</label>
<div class="shape-switch">
  <button type="button" data-top-shape="heart" onclick="window.__setTopShape('heart')">♥ 爱心</button>
  <button type="button" data-top-shape="star" onclick="window.__setTopShape('star')">★ 五角星</button>
</div>
"""
AURORA_HIDE_BTN = '<button type="button" id="hide-settings">完成并隐藏</button>'

CSS = """<style id="top-shape-style">
/* TOP-SHAPE-SWITCH */
.shape-switch{display:flex;gap:8px;margin-top:2px}
.shape-switch button{flex:1;padding:8px 6px;cursor:pointer;border:1px solid rgba(255,255,255,.22);
  border-radius:6px;background:rgba(255,255,255,.05);color:#fff;
  font:13px/1.3 'Microsoft YaHei',sans-serif;letter-spacing:1px;transition:all .2s}
.shape-switch button:hover{background:rgba(255,255,255,.14)}
.shape-switch button.active{border-color:rgba(255,180,220,.9);background:rgba(255,160,210,.22);
  box-shadow:0 0 16px rgba(255,160,210,.25)}
#shape-fab{position:fixed;right:16px;bottom:52px;z-index:210;cursor:pointer;
  font:12px/1 'Microsoft YaHei',sans-serif;letter-spacing:1px;color:rgba(255,255,255,.80);
  padding:7px 13px;border-radius:999px;border:1px solid rgba(255,255,255,.24);
  background:rgba(0,0,0,.34);-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px)}
#shape-fab:hover{color:#fff;border-color:rgba(255,180,220,.7);background:rgba(0,0,0,.62)}
body.clean-view #shape-fab{display:none}
</style>
"""
FAB = '<button type="button" id="shape-fab" onclick="window.__setTopShape(window.__topShape === \'heart\' ? \'star\' : \'heart\')">♥ 爱心</button>'

CLASSIC_LINK_OLD = "    if (name && hide && hide.checked) url.searchParams.set('hideName', '1');"
CLASSIC_LINK_NEW = CLASSIC_LINK_OLD + "\n    url.searchParams.set('shape', window.__topShape || 'heart');"
AURORA_LINK_OLD = "  url.searchParams.set('to', recipientInput.value.trim() || 'XXX');"
AURORA_LINK_NEW = AURORA_LINK_OLD + "\n  url.searchParams.set('shape', window.__topShape || 'heart');"


def once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit("替换失败 [%s]：期望 1 处，实际 %d 处" % (label, n))
    return text.replace(old, new, 1)


def patch(path, kind):
    html = path.read_text(encoding="utf-8")
    if MARKER in html:
        print("跳过（已注入）", path.name)
        return

    if kind == "classic":
        html = OLD_CLASSIC.sub("", html, count=1)
        heart_block = CLASSIC_HEART % HEART_COLORS[path.name]
        html = once(html, "            mainGroup.add(star);\n",
                    "            mainGroup.add(star);\n" + heart_block, "heart-inject")
        if CLASSIC_ANIM_OLD in html:
            html = once(html, CLASSIC_ANIM_OLD, CLASSIC_ANIM_NEW, "classic-anim")
        html = once(html, CLASSIC_GREETING, CLASSIC_GREETING + CLASSIC_UI, "classic-ui")
        html = once(html, CLASSIC_LINK_OLD, CLASSIC_LINK_NEW, "classic-link")
    else:
        html = OLD_AURORA.sub("", html, count=1)
        html = once(html, "  const corona = document.createElement('canvas');",
                    AURORA_HEART + "  const corona = document.createElement('canvas');", "aurora-heart")
        html = once(html, AURORA_DRAW_OLD, AURORA_DRAW_NEW, "aurora-draw")
        html = once(html, AURORA_CORONA_OLD, AURORA_CORONA_NEW, "aurora-corona")
        html = once(html, AURORA_HIDE_BTN, AURORA_UI + AURORA_HIDE_BTN, "aurora-ui")
        html = once(html, AURORA_LINK_OLD, AURORA_LINK_NEW, "aurora-link")

    html = once(html, "<head>", "<head>\n" + GLOBAL_JS, "global-js")
    html = once(html, "</body>", CSS + FAB + "\n</body>", "ui-css-fab")
    path.write_text(html, encoding="utf-8")
    print("注入形状切换 %-22s" % path.name)


def main():
    for name in CLASSIC:
        patch(SITE / name, "classic")
    for name in AURORA:
        patch(SITE / name, "aurora")


if __name__ == "__main__":
    main()
