# -*- coding: utf-8 -*-
"""
修正经典系列「爱心」的材质：不再沿用星体的自发光参数，避免被 bloom 冲成一片白。

背景：经典系列心形材质直接取 `star.material.color` 并加 emissive，而星体本身
（尤其 classic / ice）是高 emissive + metalness 的发光体，叠上 UnrealBloomPass
后心形整体过曝、轮廓糊掉。

做法：
  - 颜色改用各页的主题强调色（比星体更饱和），不再取星体颜色
  - 关闭 emissive，降低 metalness / 提高 roughness，让心形靠自身颜色呈现
  - 材质改为 MeshBasicMaterial，不受 bloom 阈值影响的柔和观感靠 opacity 控制

幂等：已注入 HEART-MAT-FIX 的页面跳过。
重跑 build_classic.py 后需再跑一次本脚本（add_heart.py 已同步）。

用法：python tools/fix_heart_material.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
MARKER = "HEART-MAT-FIX"

# 各页心形主题色：比星体颜色更饱和，避免泛光后发白
COLORS = {
    "dream-gold.html": "0xffb347",
    "dream.html":      "0x7fe3a8",
    "cosmic.html":     "0xb8cdf5",
    "classic.html":    "0xff6a5c",
    "ice.html":        "0x6fc4f5",
    "pink.html":       "0xff7fb8",
}

OLD = """            const hm = new THREE.MeshStandardMaterial({
                color: star.material.color.getHex(), emissive: star.material.color.getHex(),
                emissiveIntensity: 0.35, metalness: 0.22, roughness: 0.28,
                fog: false, transparent: true, opacity: 0.98, side: THREE.DoubleSide
            });"""

NEW = """            // HEART-MAT-FIX 爱心用独立材质：不沿用星体的自发光，避免被 bloom 冲白；
            // 关闭深度测试，避免被树体粒子遮挡
            const hm = new THREE.MeshBasicMaterial({
                color: HEART_COLOR,
                fog: false, transparent: true, opacity: 0.98, side: THREE.DoubleSide,
                depthTest: false
            });"""


def patch(name):
    path = SITE / name
    html = path.read_text(encoding="utf-8")
    if MARKER in html:
        print("跳过（已修正）", name)
        return
    if html.count(OLD) != 1:
        raise SystemExit("锚点异常 %s：%d 处" % (name, html.count(OLD)))

    color = COLORS[name]
    # 在心形块开头声明主题色常量
    anchor = "        (function () {\n            const hs = new THREE.Shape();"
    if html.count(anchor) != 1:
        raise SystemExit("心形块锚点异常 %s：%d 处" % (name, html.count(anchor)))
    html = html.replace(
        anchor,
        "        (function () {\n"
        "            const HEART_COLOR = %s;\n"
        "            const hs = new THREE.Shape();" % color, 1)

    html = html.replace(OLD, NEW, 1)
    path.write_text(html, encoding="utf-8")
    print("修正爱心材质 %-18s color=%s" % (name, color))


def main():
    for name in COLORS:
        patch(name)


if __name__ == "__main__":
    main()
