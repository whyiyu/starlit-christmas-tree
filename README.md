# 一树星光 · 手势交互圣诞树

对着摄像头握拳，一棵圣诞树在掌心里聚拢；张开手，它散成漫天星尘。

纯前端 · 零构建 · 断网可跑 · 手机电脑自适应

**在线体验** <https://whyiyu.github.io/starlit-christmas-tree/>  <https://ai520.app.workbuddy.host/?sharecode=RHZWH4GW3O>



![版本选择页](预览-选择页.png)

## 五套配色

| 版本 | 文件 | 特点 |
| --- | --- | --- |
| 鎏金 | `site/dream-gold.html` | 暖金富贵。42000 颗金色光点 + 72 颗会反光的立体挂饰 |
| 星夜 | `site/dream.html` | 冷绿星光。深蓝夜空、星云与蓝紫微光 |
| 星空 | `site/cosmic.html` | 银白星轨。纯黑星空、银白星点、淡金高光，青蓝与绯红细线点缀 |
| 经典 | `site/classic.html` | 抽象珠宝感。立方体与球体粒子聚成的锥形 |
| 冰雪 | `site/ice.html` | 冰晶材质与冷调布光 |

![鎏金版](预览-暖金版.png)

五套共用同一套树形几何与粒子算法，只在色板、光效和材质上做区分。
选择页上按数字键 `1`~`5` 可直接进入对应版本。

### 最近更新（2026-12）

1. 新增第五套配色「星空」：银白星点为主，淡金高光，青蓝与绯红细线点缀；树形不变，只换粒子。
2. 照片底框弱化：金色实心厚框改成深色薄框，照片背面也能正常显示。
3. 树顶五角星过曝收敛，星形清晰可辨。
4. 烟花去掉硬白芯，尾迹改成柔光线条。
5. 照片光晕调低，浅色截图里的文字也看得清。
6. 移除 importmap，改用相对路径加载模块，修复 iOS 16.4 以下及微信内置浏览器黑屏。

## 快速开始

**Windows**：双击 `site/start.bat`，浏览器会自动打开版本选择页。
也可以双击 `start-gold.bat` / `start-dream.bat` / `start-classic.bat` / `start-ice.bat`
直接进入对应版本（星空版可在选择页按 `3` 进入）。

**其他系统 / 手动启动**：

```bash
cd site
python -m http.server 8777
```

然后访问 <http://127.0.0.1:8777>。

> 不能直接双击 HTML 打开。页面使用 ES Module 与 WASM，`file://` 协议下会被浏览器
> 拦截，摄像头也只在 `localhost` 或 `https` 下可用。误开的话页面会给出提示。
> 微信等内置浏览器若提示系统版本过旧，改用系统浏览器打开即可。

首次进入需要授权摄像头。你也可以在设置页填写祝福语、上传照片和背景音乐（都可跳过）。

## 手势操作

| 手势 | 效果 |
| --- | --- |
| ✊ 握拳 | 粒子聚合成圣诞树 |
| 🖐 张开五指 | 散开成星尘 |
| 👋 移动手掌 | 散开状态下旋转 / 俯仰视角 |
| 👌 拇指食指捏合 | 抓取一张照片放大，张手退出 |
| `H` | 隐藏 / 显示全部界面 |
| `D` | 显示 / 隐藏手势诊断面板 |

没有摄像头、或拒绝授权时自动降级为鼠标 / 触屏：点树散开、点照片放大、再点还原。

如果手势不灵敏，多半是取景问题：手抬到胸口高度、距镜头 40~70cm、掌心正对摄像头，
光线别太暗。按 `D` 可以看到实时识别状态。

## 加一套自己的配色

`site/index.html` 里有一个 `THEMES` 数组，首页卡片由它渲染。加一套新配色只要两步：

1. 复制一个现有页面（例如 `dream-gold.html`），改动里面的粒子色板、夜空色与光晕参数；
2. 在 `THEMES` 数组里加一条：

```js
{
    id: 'red',
    name: '中国红',
    sub: '朱红 · 金边',
    file: 'dream-red.html',
    accent: '#ff6b6b',
    glow: 'rgba(255, 107, 107, 0.2)',
    pal: ['#2a0a0a', '#8a1f1f', '#d84a3a', '#ffb08a', '#fff8f0', '#ffd966']
}
```

刷新首页就能看到新卡片，编号自动顺延。`pal` 是卡片上那棵小树图标的配色，
跟主题走，不需要另外画图。

## 目录结构

```
starlit-christmas-tree/
├── site/                       可直接运行的成品
│   ├── index.html              首页 / 版本选择页
│   ├── dream-gold.html         鎏金
│   ├── dream.html              星夜
│   ├── cosmic.html             星空
│   ├── classic.html            经典
│   ├── ice.html                冰雪
│   ├── start.bat               一键启动（Windows）
│   ├── start-gold.bat
│   ├── start-dream.bat
│   ├── start-classic.bat
│   ├── start-ice.bat
│   ├── serve.ps1               本地静态服务，只用 Windows 自带 PowerShell
│   └── vendor/                 全部运行时资源（three.js、MediaPipe、模型、字体）
├── docs/DEVELOPMENT.md         开发日志：调参依据与踩坑记录
├── 使用说明.txt                 给收包人的简版说明
├── LICENSE                     Apache-2.0
└── NOTICE                      上游归属与二次开发说明
```

## 技术实现

- **渲染**：three.js r160，42000 个点精灵合并为单个 `THREE.Points`。
  聚拢 / 散开的形态插值放在顶点着色器里完成（`mix` + 逐点 `smoothstep` 错峰），
  每帧 CPU 不做任何粒子运算。
- **手势**：MediaPipe Tasks Vision 手部关键点。判定以掌宽为尺度基准做归一化，
  手离镜头远近不影响识别；GPU delegate 失败时自动回退到 CPU。
- **无构建**：没有打包器、不需要 npm install。three.js 与 MediaPipe 的原文件直接放进
  `vendor/`，页面以相对路径通过 ES Module 加载，断网也能运行。已移除 importmap，
  以兼容 iOS 16.4 以下与微信内置浏览器。
- **移动端**：按屏幕宽高比自动调整相机距离，粒子数 42000 → 20000，像素比降到 1.6。

## 浏览器要求

需要支持 ES Module 与 WebGL 的现代浏览器。WebGL2 不可用时会自动回退到 WebGL1，
自定义着色器也按 GLSL ES 1.00 风格编写，因此旧一些的系统同样能渲染。
手机可用，但多数手机浏览器不允许网页直接调摄像头，会自动降级为触屏操作。

## 许可与致谢

[Apache License 2.0](LICENSE)。

形状语言与交互逻辑源自
[christmas-tree-generated-by-gemini-3](https://github.com/echoezy9527/christmas-tree-generated-by-gemini-3)，
原作者用 Gemini 3 生成。本仓库在此基础上做了依赖本地化、视觉重写与交互修复，
具体改动见 [NOTICE](NOTICE)。

第三方组件：three.js（MIT）、@mediapipe/tasks-vision（Apache-2.0）、
Cinzel 字体（SIL Open Font License 1.1）。
