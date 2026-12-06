# -*- coding: utf-8 -*-
"""
把树顶「爱心」从实心图形改成与树体一致的光点粒子。

背景：实心爱心（经典系列 ExtrudeGeometry Mesh / 星绘系列金属渐变贴图）边缘锐利、
整体不透明，和由几万颗光点堆出来的树体放在一起像贴上去的假图。

做法：
  经典系列：心形改用 THREE.Points —— 在心形轮廓内做拒绝采样（1/3 的点贴轮廓，
            让外形清晰），用与树体同款的着色器（柔核 + 十字星芒 + 闪烁），
            并在顶点着色器里做「始终正对镜头」的公告板，避免随树旋转时变成一条线。
  星绘系列：不再 drawImage 实心贴图，改为每帧在 overlay 上逐点绘制带闪烁的光点，
            中心白色亮核按形状降权，避免把点阵糊成一团。

幂等：已注入 HEART-DOTS / HEART-DOTS-CLASSIC 的页面跳过。
重跑 build_classic.py / build_aurora.py 后需再跑一次本脚本。

用法：python tools/fix_heart_dots.py
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"

CLASSIC = ["dream-gold.html", "dream.html", "cosmic.html",
           "classic.html", "ice.html", "pink.html"]
AURORA = ["aurora-gold.html", "aurora-dream.html", "aurora-cosmic.html",
          "aurora-classic.html", "aurora-ice.html", "aurora-pink.html"]

# ---------------------------------------------------------------- 经典系列
CLASSIC_MARK = "HEART-DOTS-CLASSIC"

CLASSIC_NEW = """        // HEART-DOTS-CLASSIC 树顶形状：爱心 / 五角星（互斥二选一）
        // 爱心由光点组成，与树体同一套着色器（柔核 + 十字星芒 + 闪烁）
        (function () {
            const HEART_COLOR = %s;
            const hs = new THREE.Shape();
            hs.moveTo(0, -0.85);
            hs.bezierCurveTo(-1.5, 0.20, -0.70, 1.20, 0, 0.52);
            hs.bezierCurveTo(0.70, 1.20, 1.5, 0.20, 0, -0.85);
            hs.closePath();

            // 轮廓多边形 + 射线法判断点是否在心形内
            const outline = hs.getPoints(72);
            let minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
            outline.forEach(function (p) {
                minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x);
                minY = Math.min(minY, p.y); maxY = Math.max(maxY, p.y);
            });
            const cx = (minX + maxX) / 2, cy = (minY + maxY) / 2;
            const inside = function (x, y) {
                let hit = false;
                for (let i = 0, j = outline.length - 1; i < outline.length; j = i++) {
                    const a = outline[i], b = outline[j];
                    if (((a.y > y) !== (b.y > y)) &&
                        (x < (b.x - a.x) * (y - a.y) / (b.y - a.y) + a.x)) hit = !hit;
                }
                return hit;
            };

            const MOBILE = (typeof IS_MOBILE !== 'undefined' && IS_MOBILE);
            const N = MOBILE ? 1300 : 2600;
            const SCALE = 1.5;
            const pos = new Float32Array(N * 3);
            const col = new Float32Array(N * 3);
            const siz = new Float32Array(N);
            const pha = new Float32Array(N);

            const cBase = new THREE.Color(HEART_COLOR);
            const cLight = cBase.clone().lerp(new THREE.Color(0xffffff), 0.55);
            const cWhite = new THREE.Color(0xfff6e6);

            let n = 0, guard = 0;
            while (n < N && guard < 400000) {
                guard++;
                let x, y;
                if (n %% 3 === 0) {
                    // 贴轮廓取点：让心形外形清晰可辨
                    const k = Math.floor(Math.random() * outline.length);
                    const a = outline[k], b = outline[(k + 1) %% outline.length];
                    const t = Math.random();
                    const px = a.x + (b.x - a.x) * t, py = a.y + (b.y - a.y) * t;
                    const pull = 0.02 + Math.random() * 0.17;
                    x = px + (cx - px) * pull;
                    y = py + (cy - py) * pull;
                    if (!inside(x, y)) continue;
                } else {
                    x = minX + Math.random() * (maxX - minX);
                    y = minY + Math.random() * (maxY - minY);
                    if (!inside(x, y)) continue;
                }
                pos[n * 3] = (x - cx) * SCALE;
                pos[n * 3 + 1] = (y - cy) * SCALE;
                pos[n * 3 + 2] = (Math.random() - 0.5) * 0.45;

                const r = Math.random();
                const c = r < 0.54 ? cBase : (r < 0.86 ? cLight : cWhite);
                col[n * 3] = c.r; col[n * 3 + 1] = c.g; col[n * 3 + 2] = c.b;

                let s = 1.05 + Math.random() * 0.95;
                if (Math.random() < 0.035) s = 2.6 + Math.random() * 1.3;
                siz[n] = s;
                pha[n] = Math.random();
                n++;
            }

            const geo = new THREE.BufferGeometry();
            geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
            geo.setAttribute('aColor', new THREE.BufferAttribute(col, 3));
            geo.setAttribute('aSize', new THREE.BufferAttribute(siz, 1));
            geo.setAttribute('aPhase', new THREE.BufferAttribute(pha, 1));
            geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0, 0), 8);

            const mat = new THREE.ShaderMaterial({
                uniforms: {
                    uTime: { value: 0 },
                    uAlpha: { value: 1 },
                    uPixelRatio: { value: 1 }
                },
                vertexShader: `
                    uniform float uTime;
                    uniform float uPixelRatio;
                    attribute vec3 aColor;
                    attribute float aSize;
                    attribute float aPhase;
                    varying vec3 vColor;
                    varying float vTw;
                    void main() {
                        // 公告板：只取模型平移，点阵始终正对镜头，树旋转时心形不会变成一条线
                        vec4 center = modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0);
                        vec3 p = position;
                        p.x += sin(uTime * 0.9 + aPhase * 6.283) * 0.022;
                        p.y += cos(uTime * 0.8 + aPhase * 5.113) * 0.022;
                        vec4 mv = center + vec4(p.xy, p.z, 0.0);

                        float tw = 0.5 + 0.5 * sin(uTime * 2.4 + aPhase * 12.566);
                        tw = pow(tw, 1.9);
                        vTw = 0.24 + tw * 0.76;

                        gl_PointSize = aSize * uPixelRatio * (74.0 / max(-mv.z, 0.001)) * (0.82 + 0.34 * tw);
                        gl_PointSize = min(gl_PointSize, 40.0);
                        gl_Position = projectionMatrix * mv;
                        vColor = aColor;
                    }
                `,
                fragmentShader: `
                    uniform float uAlpha;
                    varying vec3 vColor;
                    varying float vTw;
                    void main() {
                        vec2 uv = gl_PointCoord - vec2(0.5);
                        float r = length(uv) * 2.0;
                        if (r > 1.0) discard;

                        float core = pow(1.0 - r, 2.6);
                        float rayX = max(0.0, 1.0 - abs(uv.y) * 26.0) * max(0.0, 1.0 - abs(uv.x) * 2.3);
                        float rayY = max(0.0, 1.0 - abs(uv.x) * 26.0) * max(0.0, 1.0 - abs(uv.y) * 2.3);
                        float rays = (rayX + rayY) * 0.42;

                        float a = clamp((core + rays * 0.55) * vTw, 0.0, 1.0);
                        if (a < 0.004) discard;

                        vec3 c = mix(vColor, vec3(1.0), pow(core, 4.0) * 0.55);
                        gl_FragColor = vec4(c * (0.55 + core * 0.9), a * 0.34 * uAlpha);
                    }
                `,
                transparent: true,
                blending: THREE.AdditiveBlending,
                depthWrite: false,
                depthTest: false,
                fog: false
            });
            // 兼容旧动画代码里的 material.opacity 写法：直接映射到 uAlpha
            Object.defineProperty(mat, 'opacity', {
                get: function () { return mat.uniforms.uAlpha.value; },
                set: function (v) { mat.uniforms.uAlpha.value = v; }
            });

            const heartPoints = new THREE.Points(geo, mat);
            heartPoints.position.copy(star.position);
            heartPoints.frustumCulled = false;
            heartPoints.renderOrder = 10;
            heartPoints.onBeforeRender = function (renderer) {
                mat.uniforms.uTime.value = performance.now() * 0.001;
                if (renderer && renderer.getPixelRatio) {
                    mat.uniforms.uPixelRatio.value = renderer.getPixelRatio();
                }
                mat.uniformsNeedUpdate = true;
            };
            mainGroup.add(heartPoints);
            window.__topHeart = heartPoints;
            window.__topStar = star;
            window.__applyTopShape = function () {
                var isHeart = window.__topShape === 'heart';
                heartPoints.visible = isHeart;
                star.visible = !isHeart;
            };
            window.__applyTopShape();
        })();
"""

# ---------------------------------------------------------------- 星绘系列
AURORA_MARK = "HEART-DOTS"

AURORA_DOTS = """  // HEART-DOTS 爱心由光点组成：轮廓点 + 内部点，逐帧绘制并闪烁
  const heartProbe = document.createElement('canvas').getContext('2d');
  const heartDots = (function () {
    const dotRandom = seededRandom(90211);
    const curves = [
      [[0, 15], [-27, -3], [-17, -20], [0, -9.5]],
      [[0, -9.5], [17, -20], [27, -3], [0, 15]]
    ];
    const bezier = function (c, t) {
      const u = 1 - t;
      const a = u * u * u, b = 3 * u * u * t, d = 3 * u * t * t, e = t * t * t;
      return [
        a * c[0][0] + b * c[1][0] + d * c[2][0] + e * c[3][0],
        a * c[0][1] + b * c[1][1] + d * c[2][1] + e * c[3][1]
      ];
    };
    const css = (v) => `rgb(${v.map((x) => Math.round(x * 255)).join(',')})`;
    const tones = [css(SETTINGS.whiteColor), css(SETTINGS.champagneColor), css(SETTINGS.festiveRed)];
    const dots = [];
    // 轮廓点：沿两条贝塞尔曲线取样，再向心形中心收一点，让外形清晰
    for (const curve of curves) {
      for (let i = 0; i < 150; i++) {
        const [px, py] = bezier(curve, dotRandom());
        const pull = 0.015 + dotRandom() * 0.12;
        dots.push({
          x: px + (0 - px) * pull, y: py + (-2.5 - py) * pull,
          r: 0.26 + dotRandom() * 0.24, phase: dotRandom() * TAU,
          speed: 1.5 + dotRandom() * 2.4, bright: 0.62 + dotRandom() * 0.38,
          color: dotRandom() < 0.68 ? tones[2] : tones[1]
        });
      }
    }
    // 内部点：包围盒内拒绝采样（数量克制，留出点与点之间的缝隙）
    let guard = 0;
    while (dots.length < 820 && guard < 60000) {
      guard++;
      const x = -27 + dotRandom() * 54;
      const y = -21 + dotRandom() * 37;
      if (!heartProbe.isPointInPath(heartOutline, x, y)) continue;
      const tone = dotRandom();
      dots.push({
        x: x, y: y,
        r: 0.30 + dotRandom() ** 1.6 * 0.72, phase: dotRandom() * TAU,
        speed: 1.3 + dotRandom() * 2.6, bright: 0.42 + dotRandom() * 0.58,
        color: tone < 0.10 ? tones[0] : (tone < 0.46 ? tones[1] : tones[2])
      });
    }
    return dots;
  })();

"""

AURORA_DRAW_OLD = """  } else {
    context.drawImage(metalHeart, -74, -70, 148, 148);
  }
"""
AURORA_DRAW_NEW = """  } else {
    // HEART-DOTS 逐点绘制带闪烁的光点（心形贴图坐标 -> 绘制坐标）
    // 用 source-over 而非 lighter：点重叠处不再叠加成一片白
    context.save();
    for (const dot of heartDots) {
      const tw = .5 + .5 * Math.sin(dot.phase + time * dot.speed);
      context.globalAlpha = dot.bright * (.30 + .70 * tw);
      context.fillStyle = dot.color;
      context.beginPath();
      context.arc(dot.x * 1.156, 4 + dot.y * 1.156, dot.r * (.78 + .42 * tw), 0, TAU);
      context.fill();
    }
    context.restore();
  }
"""

AURORA_CENTER_OLD = "    context.globalAlpha = .60 + .24 * settle + .13 * impact;"
AURORA_CENTER_NEW = ("    context.globalAlpha = (window.__topShape === 'star' ? 1 : .08) *\n"
                     "      (.60 + .24 * settle + .13 * impact);")

# 旧的爱心径向光晕：白色核心会把点阵糊成一团灰雾，点阵模式下整体压暗
AURORA_GLOW_OLD = """  heartGlow.addColorStop(0, cssRGBA(SETTINGS.whiteColor, .50));
  heartGlow.addColorStop(.14, cssRGBA(SETTINGS.champagneColor, .30));
  heartGlow.addColorStop(.34, cssRGBA(SETTINGS.festiveRed, .14));
  heartGlow.addColorStop(.62, cssRGBA(SETTINGS.festiveRed, .05));
  heartGlow.addColorStop(1, cssRGBA(SETTINGS.festiveRed, 0));"""
AURORA_GLOW_NEW = """  heartGlow.addColorStop(0, cssRGBA(SETTINGS.festiveRed, .16));
  heartGlow.addColorStop(.20, cssRGBA(SETTINGS.festiveRed, .13));
  heartGlow.addColorStop(.46, cssRGBA(SETTINGS.festiveRed, .07));
  heartGlow.addColorStop(.72, cssRGBA(SETTINGS.festiveRed, .03));
  heartGlow.addColorStop(1, cssRGBA(SETTINGS.festiveRed, 0));"""

AURORA_ANCHOR = "  // HEART-GLOW-FIX 爱心专用光晕"

# 已注入过时用于原地替换的旧块（调参重跑）
AURORA_DOTS_OLD_RE = re.compile(
    r"  // HEART-DOTS 爱心由光点组成[\s\S]*?\n  \}\)\(\);\n\n")
AURORA_DRAW_OLD_RE = re.compile(
    r"  \} else \{\n    // HEART-DOTS 逐点绘制[\s\S]*?\n  \}\n")


def patch_classic(path):
    html = path.read_text(encoding="utf-8")
    if CLASSIC_MARK in html:
        # 已注入：原地替换整块，便于调参重跑
        start = html.find("        // HEART-DOTS-CLASSIC 树顶形状")
        tail = "            window.__applyTopShape();\n        })();\n"
        end = html.find(tail, start) if start >= 0 else -1
        if start < 0 or end < 0:
            raise SystemExit("重跑定位失败 %s" % path.name)
        end += len(tail)
        color = html[start:end].split("const HEART_COLOR = ")[1].split(";")[0].strip()
        html = html[:start] + (CLASSIC_NEW % color) + html[end:]
        path.write_text(html, encoding="utf-8")
        print("更新点阵参数 %-18s color=%s" % (path.name, color))
        return
    start = html.find("        // TOP-SHAPE-SWITCH 树顶形状：爱心 / 五角星（互斥二选一）")
    if start < 0:
        raise SystemExit("找不到心形块起点 %s" % path.name)
    tail = "            window.__applyTopShape();\n        })();\n"
    end = html.find(tail, start)
    if end < 0:
        raise SystemExit("找不到心形块终点 %s" % path.name)
    end += len(tail)

    old_block = html[start:end]
    # 取出各页主题色
    color = old_block.split("const HEART_COLOR = ")[1].split(";")[0].strip()
    new_block = CLASSIC_NEW % color
    html = html[:start] + new_block + html[end:]
    path.write_text(html, encoding="utf-8")
    print("爱心改点阵 %-18s color=%s" % (path.name, color))


def patch_aurora(path):
    html = path.read_text(encoding="utf-8")
    if AURORA_MARK in html:
        # 已注入：原地替换点阵参数与绘制块，便于调参重跑
        html, n1 = AURORA_DOTS_OLD_RE.subn(AURORA_DOTS, html, count=1)
        html, n2 = AURORA_DRAW_OLD_RE.subn(AURORA_DRAW_NEW, html, count=1)
        if n1 != 1 or n2 != 1:
            raise SystemExit("重跑替换失败 %s：dots=%d draw=%d" % (path.name, n1, n2))
        # 光晕白色核心压暗（同样可重复执行）
        if AURORA_GLOW_OLD in html:
            html = html.replace(AURORA_GLOW_OLD, AURORA_GLOW_NEW, 1)
        if AURORA_CENTER_OLD in html:
            html = html.replace(AURORA_CENTER_OLD, AURORA_CENTER_NEW, 1)
        path.write_text(html, encoding="utf-8")
        print("更新点阵参数 %-22s" % path.name)
        return
    for label, old in (("绘制", AURORA_DRAW_OLD), ("中心亮核", AURORA_CENTER_OLD),
                       ("光晕锚点", AURORA_ANCHOR)):
        if html.count(old) != 1:
            raise SystemExit("锚点异常 %s [%s]：%d 处" % (path.name, label, html.count(old)))
    html = html.replace(AURORA_ANCHOR, AURORA_DOTS + AURORA_ANCHOR, 1)
    html = html.replace(AURORA_DRAW_OLD, AURORA_DRAW_NEW, 1)
    html = html.replace(AURORA_CENTER_OLD, AURORA_CENTER_NEW, 1)
    html = html.replace(AURORA_GLOW_OLD, AURORA_GLOW_NEW, 1)
    path.write_text(html, encoding="utf-8")
    print("爱心改点阵 %-22s" % path.name)


def main():
    for name in CLASSIC:
        patch_classic(SITE / name)
    for name in AURORA:
        patch_aurora(SITE / name)


if __name__ == "__main__":
    main()
