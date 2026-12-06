# -*- coding: utf-8 -*-
"""
从 site/dream-gold.html 派生经典系列第六套「粉色」主题。

配色：樱粉为主，薄荷青绿为配套色
  - 树体骨架深莓紫 → 主体樱粉 → 薄荷青绿点缀
  - 挂饰：玫瑰红 + 薄荷绿
  - 彩带：粉金渐变 + 薄荷尾迹
  - 烟花：粉 / 香槟 / 薄荷 / 玫红
  - UI：深莓底 + 樱粉强调色

用法：python tools/build_classic.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
SRC = SITE / "dream-gold.html"
OUT = SITE / "pink.html"

# 精确颜色替换：(旧, 新)。同一颜色出现多次时全部替换。
MAP = [
    # ---- 页面底色 ----
    ("#0d0703", "#120610"),
    ("#0b0805", "#100610"),
    ("#0b0603", "#140612"), ("#150c05", "#1e0a1a"),
    ("#1d1107", "#2a0e24"), ("#120a04", "#1c0818"), ("#070402", "#0b040b"),
    ("rgba(13, 7, 3, 0.94)", "rgba(18, 6, 16, 0.94)"),
    ("rgba(26, 15, 6, 0.74)", "rgba(38, 12, 30, 0.74)"),
    ("rgba(22, 13, 6, .58)", "rgba(32, 10, 26, .58)"),
    ("rgba(22,16,10,.92)", "rgba(32,10,26,.92)"),
    ("rgba(24,17,10,.95)", "rgba(38,12,32,.95)"),
    ("rgba(24,17,10,.94)", "rgba(38,12,32,.94)"),

    # ---- 标题 / 文字 ----
    ("#fff6e2", "#fff0f7"),
    ("#fffdf4", "#fff8fc"), ("#ffe3a2", "#ffc8e4"),
    ("#f7bd5c", "#ff8fc4"), ("#e09a35", "#d95396"),
    ("rgba(255, 226, 160, 0.62)", "rgba(255, 174, 214, 0.62)"),
    ("rgba(255, 176, 70, 0.40)", "rgba(124, 224, 200, 0.40)"),
    ("#f0dcae", "#f5c8e0"),
    ("#f0dcb4", "#f5cade"),
    ("#c0a988", "#cfa6c0"),
    ("#b09a7a", "#c0a0b8"),
    ("#f3e6cd", "#fbe0f0"),
    ("#a99f8d", "#b8a5b4"),
    ("#e8d9bd", "#f5dcec"),
    ("#c8bda8", "#d6c2d2"),
    ("#7d7466", "#9c8b98"),
    ("#8b93a5", "#a898b4"),
    ("0xf3dfa8", "0xffe0ee"),

    # ---- 表单 / 按钮 ----
    ("rgba(240, 200, 130, 0.34)", "rgba(255, 160, 210, 0.34)"),
    ("rgba(240, 200, 130, 0.50)", "rgba(255, 160, 210, 0.50)"),
    ("rgba(240, 200, 130, 0.18)", "rgba(255, 160, 210, 0.18)"),
    ("rgba(240,200,130,.28)", "rgba(255,160,210,.28)"),
    ("rgba(240,200,130,.3)", "rgba(255,160,210,.3)"),
    ("rgba(240, 190, 120, .22)", "rgba(255, 160, 210, .22)"),
    ("rgba(240,180,90,.10)", "rgba(255,150,205,.10)"),
    ("rgba(240,192,99,.10)", "rgba(255,159,208,.10)"),
    ("rgba(240, 210, 150, 0.10)", "rgba(255, 180, 220, 0.10)"),
    ("rgba(255, 190, 110, 0.14)", "rgba(255, 150, 200, 0.14)"),
    ("rgba(255, 214, 150, 0.05)", "rgba(150, 235, 215, 0.05)"),
    ("#5c4a35", "#6b3c5c"),
    ("#f5d9a4", "#ffd0e8"),
    ("rgba(245, 200, 120, 0.88)", "rgba(255, 150, 205, 0.88)"),
    ("#1c1105", "#2a0a20"),
    ("#fff6dc", "#fff2fa"), ("#f2c76f", "#ff9fd0"),
    ("#dfa040", "#e268a8"), ("#241505", "#330d27"),
    ("rgba(255, 200, 110, 0.42)", "rgba(255, 150, 205, 0.42)"),
    ("rgba(255, 200, 110, 0.72)", "rgba(255, 150, 205, 0.72)"),
    ("#f5c966", "#ff9fd0"),
    ("#f0c063", "#ff9fd0"),
    ("#e0b571", "#f0a8d0"), ("rgba(224,181,113,.4)", "rgba(240,168,208,.4)"),

    # ---- 烟花 ----
    ("{ name: 'gold', r: 255, g: 214, b: 150 }", "{ name: 'rose', r: 255, g: 160, b: 210 }"),
    ("{ name: 'champagne', r: 255, g: 240, b: 205 }", "{ name: 'champagne', r: 255, g: 240, b: 250 }"),
    ("{ name: 'rose', r: 255, g: 170, b: 205 }", "{ name: 'mint', r: 140, g: 235, b: 210 }"),
    ("{ name: 'crimson', r: 232, g: 74, b: 62 }", "{ name: 'crimson', r: 232, g: 74, b: 130 }"),
    ("rgba(255, 246, 224, ${finalAlpha})", "rgba(255, 240, 250, ${finalAlpha})"),
    ("rgba(255, 214, 160, 0.12)", "rgba(255, 170, 220, 0.12)"),
    ("rgba(255, 240, 200, 0.22)", "rgba(200, 245, 235, 0.22)"),
    ("rgba(190, 180, 220, 0.7)", "rgba(160, 235, 220, 0.7)"),
    ("rgba(140, 130, 175, 0.26)", "rgba(110, 190, 180, 0.26)"),
    ("rgba(90, 85, 130, 0)", "rgba(60, 140, 135, 0)"),

    # ---- 光晕 / 背景贴图 ----
    ("rgba(255,248,232,0.62)", "rgba(255,225,245,0.62)"),
    ("rgba(255,226,180,0.16)", "rgba(255,160,215,0.16)"),
    ("rgba(255,210,150,0)", "rgba(255,150,205,0)"),
    ("rgba(140, 84, 28, 0.28)", "rgba(150, 50, 110, 0.28)"),
    ("rgba(96, 48, 20, 0.12)", "rgba(100, 30, 75, 0.12)"),
    ("0xfffaf0", "0xfff6fb"), ("0xffd9a0", "0xffc8e4"),
    ("0xffc4a8", "0xa8f0dd"), ("0xffe8b8", "0xffe0f0"),
    ("0x8a4a1e", "0x8a2a60"), ("0x6a2418", "0x6a1840"),
    ("0x9a6a2a", "0x2a9a86"),

    # ---- 粒子主色板 ----
    ("deep: 0x3d2a10", "deep: 0x3d1230"),
    ("pine: 0x8f6218", "pine: 0x8f2e5c"),
    ("mid:  0xc98f2c", "mid:  0xc9568f"),
    ("glow: 0xffdf9c", "glow: 0xffc8e4"),
    ("warm: 0xfffdf2", "warm: 0xfff2f8"),
    ("gold: 0xffc247", "gold: 0xff8fc4"),
    ("violet: 0xd8352c", "violet: 0x6ed9c0"),   # 配套色：薄荷青绿
    ("rose: 0xff9a6e", "rose: 0xa8f0dd"),       # 配套色：浅薄荷

    # ---- 树顶星 / 挂饰 ----
    ("color: 0xffb84a, transparent: true, opacity: 0.09", "color: 0xff8fc4, transparent: true, opacity: 0.09"),
    ("color: 0xfff0c8, transparent: true, opacity: 0.11", "color: 0xa8f0dd, transparent: true, opacity: 0.11"),
    ("new THREE.PointLight(0xffc070, 110, 70, 2)", "new THREE.PointLight(0xff9fd0, 110, 70, 2)"),
    ("color: 0xc4182a, metalness: 0.92, roughness: 0.12,", "color: 0xe8477e, metalness: 0.92, roughness: 0.12,"),
    ("emissive: 0x2a0204, emissiveIntensity: 0.35,", "emissive: 0x300816, emissiveIntensity: 0.35,"),
    ("color: 0xffc247, metalness: 1.0, roughness: 0.10,", "color: 0x7fe0c8, metalness: 1.0, roughness: 0.10,"),
    ("emissive: 0x241600, emissiveIntensity: 0.35,", "emissive: 0x0a2820, emissiveIntensity: 0.35,"),

    # ---- 彩带 / 地面光池 ----
    ("color: 0xffb251, transparent: true, opacity: 0.27", "color: 0xff8fc4, transparent: true, opacity: 0.27"),
    ("color: 0xffe6a8,", "color: 0xffd0e8,"),
    ("rgba(255,208,132,0.92)", "rgba(255,159,208,0.92)"),
    ("rgba(255,160,64,0.38)", "rgba(255,110,180,0.38)"),
    ("rgba(200,90,40,0.12)", "rgba(110,200,180,0.12)"),
    ("color: 0xffeec2,", "color: 0xffd8ec,"),

    # ---- 灯光 / 雾 / 相框 ----
    ("new THREE.FogExp2(0x05070f, 0.0045)", "new THREE.FogExp2(0x0d0612, 0.0045)"),
    ("new THREE.SpotLight(0xffd0a0, 900)", "new THREE.SpotLight(0xffb8dc, 900)"),
    ("new THREE.SpotLight(0x88a8ff, 420)", "new THREE.SpotLight(0x88ffe4, 420)"),
    ("map: GLOW_TEX, color: 0xff9f45, transparent: true, opacity: 0.09", "map: GLOW_TEX, color: 0xff8fc4, transparent: true, opacity: 0.09"),
    ("map: GLOW_TEX, color: 0xffcf7a, transparent: true, opacity: 0.07", "map: GLOW_TEX, color: 0x9ff0dc, transparent: true, opacity: 0.07"),
    ("color: 0x5a4a30, metalness: 0.25", "color: 0x5a3a52, metalness: 0.25"),
]

# 文案替换：让页面自称粉色主题
TEXT = [
    ("<title>", "<title>"),  # 占位，下面单独处理
]


def main():
    html = SRC.read_text(encoding="utf-8")
    missing = []
    for old, new in MAP:
        if old not in html:
            missing.append(old)
            continue
        html = html.replace(old, new)
    if missing:
        print("警告：以下颜色未找到，可能模板已更新：")
        for m in missing:
            print("  ", m)

    # 标题 / 无障碍描述 / 主题标识
    html, n = html.replace("<title>", "<title>粉色 · ", 1), 1
    html = html.replace("<h1 id=\"main-title\">Merry Christmas</h1>",
                        "<h1 id=\"main-title\">Merry Christmas</h1>\n"
                        "    <div id=\"theme-tag\">粉色 · 樱粉与薄荷</div>", 1)
    # 主题标识样式
    css = ("<style>#theme-tag{position:fixed;right:18px;top:16px;z-index:40;"
           "font:12px/1 'Microsoft YaHei',sans-serif;letter-spacing:3px;"
           "color:#ff9fd0;opacity:.8;text-shadow:0 0 16px rgba(0,0,0,.9)}"
           "body.clean-view #theme-tag{display:none}</style>\n")
    html = html.replace("<div id=\"fade-in\"></div>", css + "    <div id=\"fade-in\"></div>", 1)

    OUT.write_text(html, encoding="utf-8")
    print("生成 %-14s %7d bytes" % (OUT.name, len(html.encode("utf-8"))))


if __name__ == "__main__":
    main()
