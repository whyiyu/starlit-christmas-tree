# -*- coding: utf-8 -*-
"""
从 tools/aurora-template.html 生成五套「星绘画树」主题页。

模板来源：https://mesa-clay-cardinal.pagey.site/
视觉语言（星星弹跳画树 + 冰湖星空 + 76500 粒子）保持不变，
配色替换为本项目已有的五套色板，并注入：
  - 一键导出成品图
  - 生成专属祝福链接
  - 返回版本选择页

用法：python tools/build_aurora.py
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "tools" / "aurora-template.html"
SITE = ROOT / "site"


def rgb(hexstr):
    h = hexstr.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def unit(hexstr):
    return [round(c / 255, 4) for c in rgb(hexstr)]


def arr(rgb_tuple):
    return "[%d, %d, %d]" % tuple(rgb_tuple)


THEMES = [
    {
        "id": "gold", "name": "星绘·鎏金", "file": "aurora-gold.html",
        "accent": "#f0c063",
        "palette": {
            "dust": "#e0a83c", "silver": "#ffd070", "white": "#fffdf2",
            "champagne": "#ffdf9c", "red": "#d8352c", "festive": "#f0b429",
        },
        "aurora": [
            ("#ffbe5a", "#be6e1e"), ("#e65a3c", "#aa3228"),
            ("#ffd78c", "#c88232"), ("#ffaa3c", "#b45a1e"),
            ("#dc505a", "#96283c"), ("#ffc878", "#b46e3c"),
        ],
        "primary": {
            "halo": "#e8a258", "line": "#ffe6ad", "shadow": "#2b1a10",
            "grains": ["#e7a261", "#ffce86", "#ffe7ad", "#fff6d9"],
        },
        "secondary": {
            "halo": "#d8352c", "line": "#ff9e8a", "shadow": "#2a0e0c",
            "grains": ["#a82920", "#d8352c", "#ff7a5c", "#ffd0b0"],
        },
        "bg_filter": "hue-rotate(-168deg) saturate(1.15)",
    },
    {
        "id": "dream", "name": "星绘·星夜", "file": "aurora-dream.html",
        "accent": "#7fe0a6",
        "palette": {
            "dust": "#4fbf7e", "silver": "#a8f0c4", "white": "#f4fff7",
            "champagne": "#c9b0ff", "red": "#3fbf7a", "festive": "#a8f0c4",
        },
        "aurora": [
            ("#5ae6a0", "#1e7864"), ("#966ee6", "#643cb4"),
            ("#78dcbe", "#28826e"), ("#a0f5b4", "#3c9678"),
            ("#b48cf0", "#7846be"), ("#c8a0fa", "#8250c8"),
        ],
        "primary": {
            "halo": "#4fbf7e", "line": "#c8ffe0", "shadow": "#0a1c14",
            "grains": ["#1f7a4a", "#4fbf7e", "#a8f0c4", "#f0fff6"],
        },
        "secondary": {
            "halo": "#c9b0ff", "line": "#e8dcff", "shadow": "#15102b",
            "grains": ["#6a4fa8", "#9b7ae0", "#c9b0ff", "#f0e8ff"],
        },
        "bg_filter": "hue-rotate(-62deg) saturate(1.05)",
    },
    {
        "id": "cosmic", "name": "星绘·星空", "file": "aurora-cosmic.html",
        "accent": "#cfe4ff",
        "palette": {
            "dust": "#b8c8d8", "silver": "#e8f0fa", "white": "#ffffff",
            "champagne": "#ffe6b0", "red": "#4fc8e8", "festive": "#ffd08a",
        },
        "aurora": [
            ("#bedcff", "#6496c8"), ("#78b4f0", "#3c64b4"),
            ("#dcebff", "#82a0c8"), ("#96d2ff", "#5082be"),
            ("#e67896", "#a03c5a"), ("#c8b4ff", "#7864be"),
        ],
        "primary": {
            "halo": "#cfe4ff", "line": "#ffffff", "shadow": "#0a1018",
            "grains": ["#6a7c90", "#b8c8d8", "#e8f2ff", "#ffffff"],
        },
        "secondary": {
            "halo": "#4fc8e8", "line": "#d0f8ff", "shadow": "#081a20",
            "grains": ["#2a7898", "#4fc8e8", "#a8ecff", "#f0ffff"],
        },
        "bg_filter": "hue-rotate(4deg) saturate(0.85)",
    },
    {
        "id": "classic", "name": "星绘·经典", "file": "aurora-classic.html",
        "accent": "#e0bb52",
        "palette": {
            "dust": "#3f8a4a", "silver": "#ffd966", "white": "#fffbe8",
            "champagne": "#ffd966", "red": "#b01818", "festive": "#ffcc4d",
        },
        "aurora": [
            ("#dcb43c", "#8c6419"), ("#3c8c46", "#195028"),
            ("#c83232", "#8c1919"), ("#64b450", "#286e32"),
            ("#e6463c", "#a01e1e"), ("#f0c850", "#a07823"),
        ],
        "primary": {
            "halo": "#e0bb52", "line": "#fff3c0", "shadow": "#1a1206",
            "grains": ["#8a6a1e", "#e0bb52", "#ffd966", "#fffbe8"],
        },
        "secondary": {
            "halo": "#b01818", "line": "#ff8a7a", "shadow": "#260808",
            "grains": ["#6e1010", "#b01818", "#e84535", "#ffc0a0"],
        },
        "bg_filter": "hue-rotate(-138deg) saturate(1.1)",
    },
    {
        "id": "ice", "name": "星绘·冰雪", "file": "aurora-ice.html",
        "accent": "#8fd8ff",
        "palette": {
            "dust": "#5fb0d8", "silver": "#c8ecff", "white": "#ffffff",
            "champagne": "#6f8fd8", "red": "#8fd8ff", "festive": "#d0f0ff",
        },
        "aurora": [
            ("#a0dcff", "#4682be"), ("#bed2ff", "#6e8cd2"),
            ("#c8ebff", "#78aadc"), ("#8ce6ff", "#3c8cc8"),
            ("#b4c8ff", "#6478c8"), ("#d2f0ff", "#82b4e6"),
        ],
        "primary": {
            "halo": "#7ebceb", "line": "#e8faff", "shadow": "#0c1a2a",
            "grains": ["#1a5378", "#5fb0d8", "#c8ecff", "#ffffff"],
        },
        "secondary": {
            "halo": "#8fd8ff", "line": "#f0fcff", "shadow": "#0a1420",
            "grains": ["#3c7aa8", "#8fd8ff", "#d8f4ff", "#ffffff"],
        },
        "bg_filter": "hue-rotate(0deg) saturate(1.0)",
    },
    {
        "id": "pink", "name": "星绘·粉色", "file": "aurora-pink.html",
        "accent": "#ff9ac8",
        "palette": {
            "dust": "#ff9ecb", "silver": "#a8f0dd", "white": "#fff7fb",
            "champagne": "#ffd6ea", "red": "#e8477e", "festive": "#7fe0c8",
        },
        "aurora": [
            ("#ff9ecb", "#c44f8e"), ("#a8f0dd", "#4fae99"),
            ("#ffc2dd", "#c97ba7"), ("#ff85bd", "#b84f86"),
            ("#7fe0c8", "#3f9a86"), ("#ffb3d4", "#c5739f"),
        ],
        "primary": {
            "halo": "#ff8fc4", "line": "#ffe3f1", "shadow": "#2b101e",
            "grains": ["#a83c70", "#e8477e", "#ff9ecb", "#fff2f8"],
        },
        "secondary": {
            "halo": "#7fe0c8", "line": "#d8fff4", "shadow": "#0c241e",
            "grains": ["#2f8a76", "#5fc9ac", "#a8f0dd", "#f0fff9"],
        },
        "bg_filter": "hue-rotate(112deg) saturate(1.15)",
    },
]

SOURCE_CURTAINS = [
    ("#29d2a0", "#2268ad"), ("#684cde", "#933cd6"),
    ("#1c9ae2", "#1f5fbb"), ("#2ff69d", "#1d9196"),
    ("#775df7", "#e3398d"), ("#e84a96", "#7a2c9c"),
]


def replace_once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit("替换失败 [%s]：期望 1 处，实际 %d 处" % (label, n))
    return text.replace(old, new, 1)


def strip_sky_and_mountains(html):
    """按需求移除背景上方的极光流光与下方远处的冰山剪影。

    保留星空、冰湖、倒影、雪花与树本体；只清掉两块抢视线的背景装饰。
    三处均为注释锚定的整块删除，模板变动时会立刻报错而不会静默漏改。
    """
    blocks = [
        # 上方 6 条极光帘幕（GLSL 与 CPU 回退都依赖这个数组，置空即可整体关闭）
        (r"  const curtains = \[\n.*?\n  \];\n", "  const curtains = [];\n", "aurora curtains"),
        # 远处第一层冰架
        (r"    // Low ice shelves retain the wide horizon of a treeless polar plain\.\n.*?"
         r"      '#102335', 643\);\n\n", "", "distant shelf"),
        # 远处第二层冰脊与冰面棱面
        (r"    // Faceted faces in the pressure ridges catch a sliver of atmospheric light\.\n.*?"
         r"    haze\(surface, 781, 601, 820, 13, '39, 66, 87', 0\.24\);\n", "", "pressure ridge"),
    ]
    for pattern, replacement, label in blocks:
        html, n = re.subn(pattern, lambda _m: replacement, html, count=1, flags=re.S)
        if n != 1:
            raise SystemExit("背景清理失败 [%s]：匹配 %d 处" % (label, n))
    return html


UI_CSS = """
<style>
/* ===== 本项目注入：返回入口 / 导出按钮 / 主题强调色 ===== */
.back-home{position:fixed;left:18px;top:16px;z-index:40;display:inline-flex;align-items:center;
  gap:6px;padding:7px 13px;border-radius:999px;text-decoration:none;
  font:13px/1 var(--font-sans,"Microsoft YaHei",system-ui,sans-serif);letter-spacing:.5px;
  color:var(--theme-accent);background:rgba(6,10,16,.62);border:1px solid rgba(255,255,255,.14);
  backdrop-filter:blur(8px);transition:background .25s,border-color .25s}
.back-home:hover{background:rgba(12,18,28,.88);border-color:var(--theme-accent)}
body.clean-view .back-home{display:none}
.text-settings{--theme-accent:ACCENT;z-index:60}
.text-settings summary{color:var(--theme-accent);letter-spacing:1px}
.text-settings button{border:1px solid var(--theme-accent)!important;
  background:rgba(255,255,255,.06)!important;color:var(--theme-accent)!important;
  border-radius:6px;padding:7px 11px;cursor:pointer;font:inherit;transition:background .2s}
.text-settings button:hover{background:rgba(255,255,255,.14)!important}
.text-settings button:disabled{opacity:.45;cursor:default}
.theme-tag{position:fixed;right:18px;top:16px;z-index:40;font:12px/1 var(--font-sans,"Microsoft YaHei",sans-serif);
  letter-spacing:3px;color:var(--theme-accent);opacity:.75;text-shadow:0 0 16px rgba(0,0,0,.9)}
body.clean-view .theme-tag{display:none}
</style>
"""

EXTRA_JS = """
<script>
/* ===== 本项目注入：导出成品图 ===== */
(function () {
  var saveBtn = document.querySelector('#save-image');
  if (!saveBtn) return;
  saveBtn.addEventListener('click', function () {
    var scene = document.querySelector('#scene');
    var out = document.createElement('canvas');
    out.width = scene.width;
    out.height = scene.height;
    var ctx = out.getContext('2d');
    ctx.fillStyle = '#03060c';
    ctx.fillRect(0, 0, out.width, out.height);
    ['arctic', 'scene', 'accents'].forEach(function (id, index) {
      var layer = document.getElementById(id);
      if (!layer) return;
      /* CSS filter 不会随 drawImage 带过来，导出时手工补上背景色偏 */
      if ('filter' in ctx) ctx.filter = index === 0 ? 'BG_FILTER' : 'none';
      if (index === 1) ctx.globalCompositeOperation = 'screen';
      ctx.drawImage(layer, 0, 0, out.width, out.height);
      ctx.globalCompositeOperation = 'source-over';
      if ('filter' in ctx) ctx.filter = 'none';
    });
    /* 竖屏布局下祝福文字是 DOM，需要手工补画到导出图上 */
    if (out.height > out.width) {
      var wish = document.querySelector('#mobile-wish').textContent.trim();
      var nameLine = document.querySelector('#mobile-name-line');
      var name = document.querySelector('#mobile-name').textContent.trim();
      var scale = out.width / 800;
      ctx.textAlign = 'center';
      ctx.shadowColor = 'rgba(10,20,34,.9)';
      ctx.shadowBlur = 18 * scale;
      ctx.fillStyle = '#ffffff';
      if (nameLine && nameLine.style.display !== 'none') {
        ctx.font = Math.round(28 * scale) + 'px "Microsoft YaHei",sans-serif';
        ctx.fillText('For  ' + name, out.width / 2, out.height * 0.855);
      }
      ctx.font = 'italic ' + Math.round(40 * scale) + 'px Georgia,"Times New Roman",serif';
      ctx.fillStyle = '#eaf4ff';
      ctx.fillText(wish, out.width / 2, out.height * 0.91);
    }
    out.toBlob(function (blob) {
      if (!blob) { saveBtn.textContent = '导出失败'; return; }
      /* 供录屏 / 自测定帧：在网址后加 ?t=12 可停在指定秒数 */
      var url = URL.createObjectURL(blob);
      var link = document.createElement('a');
      var stamp = new Date().toISOString().slice(0, 19).replace(/[:T]/g, '-');
      link.href = url;
      link.download = 'aurora-THEME-' + stamp + '.png';
      link.click();
      setTimeout(function () { URL.revokeObjectURL(url); }, 10000);
      saveBtn.textContent = '已保存图片';
      setTimeout(function () { saveBtn.textContent = '导出图片'; }, 1600);
    }, 'image/png');
  });

  /* 定帧参数 ?t=秒：录屏、截图、自动化验证用 */
  var frameParam = new URLSearchParams(location.search).get('t');
  if (frameParam !== null && window.__christmasFrame) {
    var seconds = Math.max(0, parseFloat(frameParam) || 0);
    requestAnimationFrame(function () {
      requestAnimationFrame(function () { window.__christmasFrame(seconds); });
    });
  }
})();
</script>
"""


def build(theme):
    html = TEMPLATE.read_text(encoding="utf-8")

    # 0. 清掉原站的托管横幅与访问统计（外部脚本，断网会卡且泄露来源）
    html = re.sub(r'<script src="https://pagey\.site/scripts/banner\.js[^"]*"[^>]*></script>', '', html)
    html = re.sub(r'<script defer src="https://a\.jerrysniffs\.online/script\.js"[^>]*></script>', '', html)

    # 1. 标题与无障碍描述
    html = replace_once(
        html, "<title>圣诞树祝福生成器</title>",
        "<title>%s · 圣诞祝福</title>" % theme["name"], "title")

    old_label = "A glowing five-pointed star bounces on a frozen lake and draws a Christmas tree beneath the aurora. Merry Christmas."
    html = replace_once(
        html, old_label,
        "A glowing star draws a Christmas tree beneath the aurora. %s." % theme["name"],
        "aria-label")

    # 2. SETTINGS 主色
    p = theme["palette"]
    settings_pairs = [
        ("dustColor", p["dust"]), ("silverColor", p["silver"]),
        ("whiteColor", p["white"]), ("champagneColor", p["champagne"]),
        ("festiveRed", p["red"]), ("festiveGold", p["festive"]),
    ]
    for key, hexcolor in settings_pairs:
        pattern = re.compile(r"(%s:\s*)\[[0-9.,\s]+\]" % key)
        html, n = pattern.subn(
            lambda m: m.group(1) + "[" + ", ".join("%.2f" % v for v in unit(hexcolor)) + "]",
            html, count=1)
        if n != 1:
            raise SystemExit("替换失败 [SETTINGS.%s]" % key)

    # 3. 极光色带（六组 lip/high，按出现顺序替换）
    pattern = re.compile(r"lip: \[\d+, \d+, \d+\], high: \[\d+, \d+, \d+\]")
    matches = pattern.findall(html)
    if len(matches) != len(SOURCE_CURTAINS):
        raise SystemExit("极光色带数量异常：%d" % len(matches))
    it = iter(theme["aurora"])
    def aurora_sub(_m):
        lip, high = next(it)
        return "lip: %s, high: %s" % (arr(rgb(lip)), arr(rgb(high)))
    html = pattern.sub(aurora_sub, html)

    # 4. 装饰精灵两套配色
    def deco_literal(d):
        return ("{ halo: '%s', line: '%s', shadow: '%s', grains: [%s] }" %
                (d["halo"], d["line"], d["shadow"],
                 ", ".join("'%s'" % g for g in d["grains"])))

    amber_old = re.compile(r"const amber = \{ halo: '[^']+', line: '[^']+', shadow: '[^']+', grains: \[[^\]]+\] \};")
    ice_old = re.compile(r"const ice = \{ halo: '[^']+', line: '[^']+', shadow: '[^']+', grains: \[[^\]]+\] \};")
    html, n1 = amber_old.subn("const amber = " + deco_literal(theme["primary"]) + ";", html, count=1)
    html, n2 = ice_old.subn("const ice = " + deco_literal(theme["secondary"]) + ";", html, count=1)
    if n1 != 1 or n2 != 1:
        raise SystemExit("装饰配色替换失败：%d / %d" % (n1, n2))

    # 4.5 移除上方极光流光与下方远山（配色替换完成后再清，避免校验尺寸变化）
    html = strip_sky_and_mountains(html)

    # 5. 背景色偏（只作用于极地背景层，不碰粒子层）
    html = replace_once(
        html, '<canvas id="arctic" aria-hidden="true"',
        '<canvas id="arctic" style="filter:%s" aria-hidden="true"' % theme["bg_filter"],
        "background filter")
    # 运行时脚本会重写 style.transform，需要保留 filter：把 filter 挪进 CSS
    html = html.replace('style="filter:%s" aria-hidden="true"' % theme["bg_filter"],
                        'aria-hidden="true"', 1)
    css = UI_CSS.replace("ACCENT", theme["accent"])
    css = css.replace("</style>", "#arctic{filter:%s}\n</style>" % theme["bg_filter"], 1)
    html = html.replace("<title>%s · 圣诞祝福</title>" % theme["name"],
                        "<title>%s · 圣诞祝福</title>\n%s" % (theme["name"], css), 1)

    # 6. 注入返回入口与主题标识
    html = replace_once(
        html, '<details class="text-settings"><summary>✦ 修改文字</summary>',
        '<a class="back-home" href="./">← 换个版本</a>\n'
        '<div class="theme-tag">%s</div>\n'
        '<details class="text-settings"><summary>✦ 修改文字</summary>' % theme["name"],
        "back home")

    # 7. 导出按钮
    html = replace_once(
        html, '<button type="button" id="generate-link">生成专属链接</button>',
        '<button type="button" id="generate-link">生成专属链接</button>\n'
        '<button type="button" id="save-image">导出图片</button>',
        "save button")

    extra = EXTRA_JS.replace("aurora-THEME-", "aurora-%s-" % theme["id"])
    extra = extra.replace("BG_FILTER", theme["bg_filter"])
    html = html.replace("</body>", extra + "\n</body>", 1)

    out = SITE / theme["file"]
    out.write_text(html, encoding="utf-8")
    print("生成 %-22s %7d bytes" % (out.name, len(html.encode("utf-8"))))


if __name__ == "__main__":
    for t in THEMES:
        build(t)
    print("完成：%d 个主题页面" % len(THEMES))
