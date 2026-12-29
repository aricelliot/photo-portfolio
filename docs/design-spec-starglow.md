# 视觉设计规范 · 惊蛰 × Starglow 改版

> 产出：`ui-designer`（颜一屏）｜任务：T-P2-STARGLOW｜依据：用户 4 项已拍板决策、`E:/tmp/ref_starglow/` 参考源码（`assets_css_style.css` 1085 行、`index.html`、`about.html`、`assets_js_main.js`、`README.md`）与现有站 `docs/site-spec.md`、`data/series.json`（7 系列）、`data/photos.json`（103 张）、`js/config.js`。
> 本文件是接下来前端改造的**唯一视觉依据**。只改视觉与交互，不改 7 系列 / 103 详情页信息架构、不改 JSON 字段契约、不新增外部字体或 CDN 请求。
> 文案归属内容侧；线框中的区域文字用于标注信息层级与既有文案落点，不代拟新上线文案。

---

## 1. 设计方向与 5 项风格冲突裁定

**大字号衬线、留黑沉浸、柔和随色 —— 参照 Ruud Luijten / 满载一缕星辉 Starglow。**

一句话理由：把「惊蛰」从 1px 细线的克制画廊升级为全屏衬线展陈，靠 100svh 画面、巨型描边编号与五套可随机切换的柔和相近色建立记忆点，同时守住 103 张真实照片的原始画幅与 114 页的既有信息资产。

### 1.1 主理人已裁定的 5 项冲突（本规范的最终结论）

| 冲突 | 裁定结论 | 适用范围 | 不可越界处 |
|---|---|---|---|
| `object-fit: cover` 与文字压图 scrim vs 原画幅不裁切 | **分层处理**：首页 hero + 7 个分类封面（展示性大图）允许 `cover` + 固定深色 scrim + 压字；**系列页作品网格与 photo 详情页主图仍必须自然比例、不裁切** | §5、§4.3 | 网格与详情主图严禁 `object-fit: cover`、严禁 `aspect-ratio`/固定 `height`；网格图下右侧显示光圈/快门/焦距，不遮挡图片 |
| 巨型描边编号 / 竖排英文 / SCROLL 指示 | **全量引入**，仅作展示层，`aria-hidden="true"` 不进入读屏 | §5 | 编号与竖排英文不承担唯一信息；标题与导航仍是可读文本 |
| 默认深墨蓝 + 4 套随机柔和色 vs AA 对比度 | **保留 5 套原始色相与明暗关系**，对不达标的 `--ink-faint` 与浅米白全套做数值校正（§2.3），确保 5 套 × 全组合 ≥4.5:1 | §2 | 校正值给出精确 HEX 与逐对验算，不牺牲柔和调性 |
| 12 栏错落网格 vs 不裁切原画幅 | **保留 12 栏跨列与上下错位，去掉 `.g-media` 的 `aspect-ratio` 与 `overflow:hidden`**，图片 `width:100%; height:auto`；hover 微缩放 1.035 不裁切 | §4.4 | 横幅 16:9、3:2、竖幅 2:3 与 7.45:1 全景均完整呈现 |
| 双入口导航 + 彻底删除 contact.html vs 现有 3 项导航与联系页 | 顶栏仅 `Photographs`（7 系列子菜单）+ `About Me` + 配色圆点按钮；全站 0 个 `contact.html` 链接；联系入口统一为页脚大号邮箱 + 复制按钮 | §6.1、§6.2 | `index/about/404` + 7 系列 + 103 详情的 `contact.html` 内链、TDK/结构化数据中相关措辞需同步清理 |

> 页面数对账：现有 114 个 HTML 含 `contact.html`（index / about / 404 / contact + 7 系列 + 103 详情）。删除 `contact.html` 后静态页为 **113 个**，`sitemap.xml` 的 **110 条内容页（7 系列 + 103 详情）不变**。

---

## 2. 五套配色 token 与 WCAG 2.1 AA 逐对验算

### 2.1 五套原始参考 token（`html[data-palette="0..4"]`）

| Token | P0 深墨蓝（默认） | P1 暖棕 | P2 浅米白 | P3 墨绿 | P4 墨紫 |
|---|---|---|---|---|---|
| `--bg` | `#101216` | `#171310` | `#f7f5f0` | `#121713` | `#161220` |
| `--bg-soft` | `#161a20` | `#201a15` | `#efede6` | `#181f1a` | `#1d1728` |
| `--surface` | `#1d232b` | `#2b2119` | `#e5e2d9` | `#222b24` | `#282038` |
| `--ink` | `#e9e5da` | `#efe3d2` | `#3f3d38` | `#e3e4d5` | `#eae3ef` |
| `--ink-dim` | `#a9a49a` | `#c0ab95` | `#7c776e` | `#a7ae99` | `#b4a8c2` |
| `--ink-faint` | `#63676f` | `#7d6f60` | `#b0aca2` | `#67705f` | `#736a82` |
| `--accent` | `#f75253` | `#d98b52` | `#c97d4d` | `#8fae7a` | `#a98ac4` |
| `--muted` | `#b3a8b3` | `#b3977f` | `#8b7f8b` | `#9ba98d` | `#b3a8b3` |
| `--img-bg` | `#1e2734` | `#2b2119` | `#e9e6dd` | `#253024` | `#2b2340` |
| `--line` | `rgba(232,228,218,.13)` | `rgba(239,227,210,.14)` | `rgba(63,61,56,.14)` | `rgba(227,228,213,.13)` | `rgba(234,227,239,.14)` |
| `--glass` | `rgba(15,17,19,.66)` | `rgba(23,19,16,.68)` | `rgba(247,245,240,.72)` | `rgba(18,23,19,.68)` | `rgba(22,18,32,.68)` |

### 2.2 原始值逐套对比度验算（WCAG 2.1 相对亮度公式，阈值：正文 ≥4.5:1 / 大字与 UI ≥3:1）

表中 **加粗** 为不达标项；`--line` 合成后约 1.31–1.32:1，仅作装饰分隔，不单独承载信息，也不充当控件边界。

| 前景 / 背景 | 用途 | 阈值 | P0 | P1 | P2 | P3 | P4 |
|---|---|---|---|---|---|---|---|
| `--ink` / `--bg` | 正文、标题、网格图注 | 4.5 | 14.90 | 14.59 | 9.96 | 14.10 | 14.66 |
| `--ink` / `--bg-soft` | 页脚、分类子菜单底 | 4.5 | 13.87 | 13.60 | 9.26 | 13.06 | 13.88 |
| `--ink` / `--surface` | 子菜单 hover、抬升面 | 4.5 | 12.57 | 12.43 | 8.37 | 11.34 | 12.36 |
| `--ink-dim` / `--bg` | 主导航、about 正文、灯箱副行 | 4.5 | 7.56 | 8.36 | **4.08** | 7.91 | 8.17 |
| `--ink-dim` / `--bg-soft` | 页脚次级 | 4.5 | 7.04 | 7.79 | **3.80** | 7.33 | 7.73 |
| `--ink-dim` / `--surface` | 子菜单项 hover 前 | 4.5 | 6.38 | 7.12 | **3.43** | 6.36 | 6.88 |
| `--ink-faint` / `--bg` | 区块小标签、图下 EXIF、页脚元信息 | 4.5 | **3.30** | **3.79** | **2.08** | **3.51** | **3.60** |
| `--ink-faint` / `--bg-soft` | 页脚版权行 | 4.5 | **3.08** | **3.54** | **1.93** | **3.25** | **3.41** |
| `--ink-faint` / `--surface` | 抬升面上的小标签 | 4.5 | **2.79** | 3.23 | **1.75** | **2.82** | 3.04 |
| `--accent` / `--bg` | 页脚邮箱、下划线、子菜单序号 | 4.5 | 5.61 | 6.83 | **2.95** | 7.35 | 6.24 |
| `--accent` / `--bg-soft` | 关于页地点行 | 4.5 | 5.23 | 6.36 | **2.75** | 6.80 | 5.91 |
| `--accent` / `--surface` | 抬升面上的强调 | 4.5 | 4.74 | 5.82 | **2.48** | 5.91 | 5.26 |
| `--muted` / `--bg` | 引言斜体、关于身份行 | 4.5 | 8.19 | 6.73 | **3.50** | 7.30 | 8.03 |
| `--muted` / `--bg-soft` | 关于页身份行（浅底区块） | 4.5 | 7.62 | 6.27 | **3.26** | 6.76 | 7.61 |
| `--ink` / `--img-bg` | 无图占位文字所在容器 | 4.5 | 11.96 | 12.43 | 8.69 | 10.69 | 11.81 |

**结论**：P0/P1/P3/P4 的 `--ink`/`--ink-dim`/`--accent`/`--muted` 全部达标（≥4.5:1）；**`--ink-faint` 在 5 套中全部不达标**（2.08–3.79:1），而它承担区块英文小标签、图下光圈/快门/焦距、页脚版权等真实小字；**P2 浅米白另有 4 个 token 不达标**（`--ink-dim`、`--ink-faint`、`--accent`、`--muted`），其中 `--accent` 2.95:1 连大字号 3:1 门槛都差 0.05。原参考脚本 `randomPalette()` 的校验阈值仅要求 `ink/bg ≥4.5`、`inkDim/bg ≥3.2`、`inkFaint/bg ≥2.2`、`accent/bg ≥3`（见 `main.js` 143–152 行），**不满足 WCAG AA 正文要求，必须按 §2.3 校正后落地**。

### 2.3 AA 校正版 token（本规范强制采用）

保持各套色相、饱和度与明暗层级不变，仅把承担小字的 `--ink-faint` 提亮/压深，并校正 P2 的 `--ink-dim`/`--accent`/`--muted`：

| 校正项 | P0 | P1 | P2 | P3 | P4 |
|---|---|---|---|---|---|
| `--ink-faint` 原值 → **采用值** | `#63676f` → **`#8d9199`** | `#7d6f60` → **`#a08f7c`** | `#b0aca2` → **`#66615a`** | `#67705f` → **`#8b9482`** | `#736a82` → **`#948aa3`** |
| `--ink-dim` 原值 → **采用值** | 不变 | 不变 | `#7c776e` → **`#66615a`** | 不变 | 不变 |
| `--accent` 原值 → **采用值** | 不变 | 不变 | `#c97d4d` → **`#8f4d26`** | 不变 | 不变 |
| `--muted` 原值 → **采用值** | 不变 | 不变 | `#8b7f8b` → **`#6b606e`** | 不变 | 不变 |

**校正后 5 套 × 全组合验算（全部 ≥4.63:1，满足 AA 正文）**

| 前景 / 背景 | P0 | P1 | P2 | P3 | P4 |
|---|---|---|---|---|---|
| `--ink` / `--bg` | 14.90 | 14.59 | 9.96 | 14.10 | 14.66 |
| `--ink` / `--bg-soft` | 13.87 | 13.60 | 9.26 | 13.06 | 13.88 |
| `--ink` / `--surface` | 12.57 | 12.43 | 8.37 | 11.34 | 12.36 |
| `--ink-dim` / `--bg` | 7.56 | 8.36 | 5.63 | 7.91 | 8.17 |
| `--ink-dim` / `--bg-soft` | 7.04 | 7.79 | 5.24 | 7.33 | 7.73 |
| `--ink-dim` / `--surface` | 6.38 | 7.12 | 4.74 | 6.36 | 6.88 |
| `--ink-faint` / `--bg` | **5.93** | **5.91** | **5.63** | **5.75** | **5.63** |
| `--ink-faint` / `--bg-soft` | **5.52** | **5.50** | **5.24** | **5.33** | **5.33** |
| `--ink-faint` / `--surface` | **5.00** | **5.03** | **4.74** | **4.63** | **4.74** |
| `--accent` / `--bg` | 5.61 | 6.83 | **5.92** | 7.35 | 6.24 |
| `--accent` / `--bg-soft` | 5.23 | 6.36 | **5.50** | 6.80 | 5.91 |
| `--accent` / `--surface` | 4.74 | 5.82 | **4.98** | 5.91 | 5.26 |
| `--muted` / `--bg` | 8.19 | 6.73 | **5.47** | 7.30 | 8.03 |
| `--muted` / `--bg-soft` | 7.62 | 6.27 | **5.09** | 6.76 | 7.61 |

若后续恢复参考项目的 `randomPalette()` 生成式随机，必须把其中 9 条阈值统一升级为 `ink/bg|soft|surface ≥ 4.5`、`inkDim/bg|soft|surface ≥ 4.5`、`inkFaint/bg|soft|surface ≥ 4.5`、`accent/bg|soft|surface ≥ 4.5`、`muted/bg|soft ≥ 4.5`，否则禁止启用。

### 2.4 底色叠加层（与照片无关，5 套通用）

- **全屏封面 scrim（固定深色，不随配色变）**：`linear-gradient(180deg, rgba(10,11,14,.45) 0%, rgba(10,11,14,.08) 38%, rgba(10,11,14,.85) 100%)`；底部文字 `#f4f1e8`，在最亮纯白照片上合成底 `#2f3032`，对比度 **11.70:1**。因此 hero 小字 kicker 必须落在底部 38% 暗区，顶部只放装饰性描边编号与 `aria-hidden` 竖排英文（不承载正文信息）。
- **滚动后顶栏玻璃底 `--glass`**：改为 `rgba(<bg rgb>, .92)`（P0 `rgba(16,18,22,.92)`、P2 `rgba(247,245,240,.92)`，其余同理）+ `backdrop-filter: blur(14px)`，不支持 blur 时退化纯 `var(--bg)`。在最坏情况（纯白/纯黑照片透过）下 `--ink-dim` 对比度：P0 **6.19:1**、P2 **4.70:1**，其余深色套 ≥6:1。参考值的 `.66/.72` 透明度不达标，禁止沿用。
- **灯箱底**：深色 4 套 `rgba(10,11,14,.94)` + `var(--ink)`（P0 15.46:1）；P2 浅米白 `rgba(247,245,240,.96)` + `var(--ink)` `#3f3d38`（9.96:1）。

### 2.5 随机配色切换与记忆规则

| 项 | 规定 |
|---|---|
| 挂载点 | `<html lang="zh-CN" data-palette="0" data-root=".">`；`0` 为默认深墨蓝，`:root, html[data-palette="0"]` 为同一组变量 |
| 触发 | ① 右上角圆形配色按钮 `<button class="nav-palette" type="button" aria-label="随机切换配色" title="随机切换配色（空格键）">`；② 空格键 `e.code === "Space"`（无 ctrl/meta/alt） |
| 随机算法 | 从 `["0","1","2","3","4"]` 中排除当前值后等概率随机取 1 个（**保证每次按键必换色**，避免参考项目连续随机抽到同色）；仅更新 `data-palette`，由 CSS 变量切换 11 个 token |
| 记忆 | `localStorage.setItem("jz-palette", next)` 仅存索引字符串；`<head>` 中在 `<link rel="stylesheet">` **之前**执行同步内联脚本读取并校验 `/^[0-4]$/`，非法或无记录保持 `"0"`；避免首帧闪色与 CLS |
| 空格键守卫 | 若 `e.target.closest("input, textarea, select, button, a, [role='button'], [contenteditable='true']")` 或灯箱处于打开态，则不拦截空格；其余情形 `preventDefault()` 防止页面滚动 |
| 反馈与动效 | `body` 仅 `background-color`/`color` 过渡 `.56s ease`（不触发重排，CLS 0）；新增 `.sr-only` `aria-live="polite"` 播报当前配色名；`prefers-reduced-motion` 时过渡降为 `.01ms`，配色切换功能保留 |
| 语义 | 配色按钮是**功能按钮**，置于 `<nav>` 末尾但与两个导航 `<a>` 视觉分离（圆形图标），不设 `aria-current`，不计入导航入口数 |

---

## 3. 衬线字体阶梯与英文大间距

### 3.1 字体栈（零 `@font-face`、零外部字体请求）

- **`--serif`（展示与正文主字族）**：
  `"Freight Neo Pro", "Cormorant Garamond", "Iowan Old Style", "Palatino Linotype", Georgia, "Songti SC", "STSong", "Noto Serif CJK SC", "Source Han Serif SC", "SimSun", serif`
  - 前两项为参考项目中的本地可选增强字体，未安装时自动跳过，**不产生网络请求**。
  - **macOS / iOS**：拉丁字母落到 `Iowan Old Style`/`Georgia`，中文落到 `Songti SC` / `STSong`。
  - **Windows**：拉丁落到 `Georgia` / `Palatino Linotype`，中文优先本地已装的 `Noto Serif CJK SC` / `Source Han Serif SC`，否则落到 `SimSun`（宋体）；因 SimSun 大字笔画偏细，所有展示字号字重固定 `400`（禁止 `300`），不使用细体变体。
  - **Android / 无中文字衬线环境**：落到系统 `serif`（中文字形可能为黑体），这是零外部字体前提下的既定回退，不加载 Web Font。
- **`--sans`（小字 UI 与导航辅助）**：`-apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", Arial, sans-serif`
- **`--mono`（仅用于 EXIF 数值、编号与计数器）**：`ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`（工具字族，不做展示标题）

### 3.2 逐层级数值

`1rem = 16px`；下表给出 CSS `clamp()` 原值与实际 px 范围，全部为具体数值。

| 层级 | 桌面 ≥900px | ≤900px / ≤560px | 行高 | 字重 | 字距 | 色值 | 用途 |
|---|---|---|---|---|---|---|---|
| Hero H1 | `clamp(3.2rem, 10vw, 8rem)` = 51.2–128px | ≤900: 51.2–90px；≤560: 51.2–67px | `0.92` | `400` | `0.06em` | `#f4f1e8`（scrim 上固定浅色） | 首页首屏唯一 `<h1>`，`data-split` |
| 分类封面标题 H2 | `clamp(3.4rem, 10vw, 9rem)` = 54.4–144px | ≤900: 54.4–90px；≤560: 54.4–67px | `0.95` | `400` | `0.06em` | `#f4f1e8` | 首页 7 分类封面 + 系列页 H1（页面内唯一 H1） |
| 巨型描边编号 | `clamp(7rem, 20vw, 19rem)` = 112–304px | ≤900: 112–180px；≤560: 112px | `1` | `400` | `0` | `color: transparent; -webkit-text-stroke: 1px rgba(244,241,232,.34)` | `01`–`07`，装饰层 `aria-hidden="true"` |
| 关于页 H1 | `clamp(3.4rem, 12vw, 11rem)` = 54.4–176px | ≤900: 54.4–108px；≤560: 54.4–67px | `0.95` | `400` | `0.08em` | `var(--ink)` | `about.html` 唯一 `<h1>` |
| 引言 / 理念大字 | `clamp(1.7rem, 4.4vw, 3.6rem)` = 27.2–57.6px | ≤900: 27.2–39.6px；≤560: 27.2–27px→下限 27.2px | `1.42` | `400` | `0.04em` | `var(--ink)`，斜体强调 `var(--muted)` | 首页 intro、关于页 quote |
| 页脚大标题 | `clamp(3rem, 9.5vw, 9rem)` = 48–144px | ≤900: 48–85.5px；≤560: 48–53px | `1` | `400` | `0.05em` | `var(--ink)` | 页脚标题（沿用站点既有文案） |
| 页脚大号邮箱 | `clamp(1.2rem, 2.6vw, 2.2rem)` = 19.2–35.2px | ≤900: 19.2–23.4px；≤560: 19.2–21px | `1.4` | `400` | `0.06em` | `var(--accent)`（AA 校正后 ≥4.98:1） | `2410199152@qq.com` + 下划线动画 |
| 分类说明 | `clamp(1rem, 1.6vw, 1.3rem)` = 16–20.8px | 16–18px | `1.65` | `400` | `0.06em` | `#f4f1e8`（scrim 上） | 封面描述行 |
| 关于页正文 | `clamp(1.15rem, 2vw, 1.55rem)` = 18.4–24.8px | 18.4–20px | `1.85` | `400` | `0.05em` | `var(--ink-dim)`，首段 `var(--ink)` | 关于页段落（阅读栏约 34em） |
| 英文大间距小标签 | `.72rem` = `11.52px` | 同左 | `1.4` | `400` | `0.32em` | `var(--ink-faint)`（AA 校正后 ≥4.63） | `section-label`、`foot-kicker` |
| 英文超大间距标签 | `.66–.74rem` = `10.56–11.84px` | ≤560 时字距降至 `0.28em` | `1.4` | `400` | `0.38em`（hero-kicker）/ `0.44em`（cat-en）/ `0.5em`（hero-side） | `rgba(244,241,232,.78)`（scrim 上）或 `var(--ink-faint)` | 竖排英文、SCROLL、封面英文小标签 |
| 导航入口 | `1.05rem` = `16.8px` | ≤900: `.95rem` = 15.2px | `1.5` | `400` | `0.2em`（≤900 `0.08em`） | `var(--ink-dim)`，悬停/激活 `var(--ink)` | `Photographs` / `About Me` |
| 分类子菜单项 | `.98rem` = `15.68px` | 同左 | `1.5` | `400` | `0.08em` | `var(--ink-dim)`，悬停/当前 `var(--ink)` | 7 系列名称 |
| 图下拍摄参数 | **`.75rem` = `12px`**（参考 `.68rem` 调高） | 同左 | `1.5` | `400` | `0.18em` | `var(--ink-faint)`（AA 校正后 ≥4.63） | 光圈 / 快门 / 焦距，右对齐 |
| 图注编号 / 计数器 | `.74rem` = `11.84px` | 同左 | `1.4` | `400` | `0.12–0.3em` | `var(--ink-faint)` 或 `rgba(244,241,232,.6)`（灯箱） | `01 / 07`、`3 / 14`、`SCROLL` |
| 页脚元信息 | `.72rem` = `11.52px` | 同左 | `1.5` | `400` | `0.18em` | `var(--ink-faint)` | `© 2026 惊蛰`、`All Rights Reserved` |

**字号规则**：展示类（Hero H1 / 分类 H2 / 关于 H1 / 巨型编号 / 页脚标题）用 `clamp()` 缩放；所有承担信息的正文、导航、子菜单、图下 EXIF、详情页 `<dl>` **不随窄屏缩到 12px 以下**，不用 `vw` 定义正文字号。英文小标签统一全大写 + `letter-spacing: 0.28–0.5em`，≤560px 时仅把 `0.44em` 以上的字距收紧到 `0.28em` 防止折行。

---

## 4. 间距、容器与 12 栏错落网格

### 4.1 间距刻度与容器

- 基础档：`4 / 8 / 12 / 16 / 24 / 32 / 48 / 64 / 96 / 128px`（4 基数）。
- `--pad: clamp(20px, 4vw, 76px)`（20–76px），`.container { width: min(100% - (var(--pad) * 2), 1560px); margin-inline: auto; }`；`--header-h: 78px`（≤900px 为 `64px`）。
- 区块纵向留白：首页 intro `clamp(100px, 18vh, 220px)`；works 标题 `clamp(60px,10vh,140px)` 上 / `clamp(30px,5vh,60px)` 下；gallery `clamp(70px,11vh,150px)` 上 / `clamp(90px,14vh,190px)` 下；页脚 `clamp(80px,13vh,170px)` 上 / `34px` 下；详情页 EXIF 区与版权条之间 `48px`。
- 阅读栏 `about-copy` 约 `34em`（约 680–760px），不铺满 1560px 容器。

### 4.2 12 栏错落网格（不裁切共存方案）

```css
.gallery{ display:grid; grid-template-columns:repeat(12,1fr);
          gap:clamp(18px,2.4vw,36px); align-items:start;
          padding-block:clamp(70px,11vh,150px) clamp(90px,14vh,190px); }
.g-item:nth-child(4n+1){ grid-column: 2 / 8; }
.g-item:nth-child(4n+2){ grid-column: 7 / 13; margin-top: clamp(-30px, -6vw, 0px); }
.g-item:nth-child(4n+3){ grid-column: 3 / 9; margin-top: clamp(20px, 5vw, 80px); }
.g-item:nth-child(4n+4){ grid-column: 8 / 13; margin-top: clamp(-20px, -4vw, 0px); }
```

| 项 | 规定 |
|---|---|
| 错落与不裁切如何共存 | 保留上述 `grid-column` 跨列与 `margin-top` 错位（第 1、2 项共享第 7 列从而自然分行，形成画册错落）；**删除参考版 `.g-media { aspect-ratio: var(--ar) }`、`.g-media { overflow:hidden }` 与 `.g-media img { height:100%; object-fit:cover }`**，改为 `.g-media { background: var(--img-bg); }` + `.g-media img { display:block; width:100%; height:auto; transition: transform 1.1s var(--ease); }` |
| hover 微缩放不裁切 | 网格 `.g-media` 设 `overflow: visible`，hover 时 `transform: scale(1.035)`（1.1s `--ease`）；`reveal-img` 的 `clip-path` 揭幕**仅用于 hero / 分类封面**，不套在网格图上，避免 clip 裁掉 hover 放大的边缘。若必须给网格加揭幕，用 `.reveal` 的 `opacity + translateY` 而非 `clip-path` |
| 图片属性 | 每张 `<img>` 必须有 `width`/`height`、`srcset`、`sizes`、`alt`；`height: auto` 保证 CLS 0。103 张真实照片含 77 张 16:9、16 张 3:2、1 张竖幅 0.67:1、1 张 7.45:1 全景，全部自然高度呈现，不强制统一比例 |
| 图下拍摄参数 | `.g-meta { display:block; margin-top:12px; text-align:right; font: 400 .75rem/1.5 var(--mono); letter-spacing:.18em; color: var(--ink-faint); white-space:nowrap; }`，格式 `f/8 · 1/250s · 35mm`，只显示光圈/快门/焦距三项，用中点分隔；三项均为「未记录」时（当前 103 张中有 5 张）不渲染该行，但详情页 `<dl>` 仍保留 6 项且显示「未记录」 |
| `＋` 悬停提示 | 参考版 `.g-item::after` 的 `＋` 改为常显低对比提示或移除；**关键交互（进入灯箱/详情页）不依赖 hover**，`aria-label` 与图注链接常显 |
| 点击语义 | 点图片 → 打开全屏灯箱（同系列 `order` 序列）；图注保留「查看这张的拍摄参数」文字链接 → `photo/<slug>.html`，两条路径常显 |

### 4.3 首页与系列页的内容组织（适配 114 页信息架构）

- **首页 `index.html`**：Hero（100svh，H1「摄影作品集」）→ **7 个分类区块**（每块 = 100svh 全屏分类封面 + 该系列前 4–6 张自然比例错落预览 + 「查看该系列全部 N 张 →」链接至 `series/<slug>.html`）→ 页脚大号邮箱。7 个分类封面按 `series[].order` 升序，编号 `01`–`07`。（2026-12-29 用户要求：删除原 intro 大字引言与「作品 Works」标题，hero 下滑直接进入 01 组内容。）
- **系列页 `series/<slug>.html`**：该系列 100svh 全屏分类封面（巨型描边编号 + 中文系列名 + 英文小标签 + 系列导语）→ 该系列**全部** N 张作品的 12 栏错落自然比例网格 → 上一/下一系列切换条 → 页脚。
- 展示性封面可用 `cover` + 压字；预览与网格与详情主图只用自然比例。

---

## 5. 全屏 Hero / 分类封面 / 巨型描边编号 / 竖排英文 / SCROLL 指示

| 元素 | 具体数值与视觉 |
|---|---|
| `.hero` / `.cat-cover` | `position:relative; height:100svh; min-height:620px`（封面 `600px`）`overflow:hidden; background: var(--bg)` |
| 图像层 | `.hero-media { top:-15%; bottom:-15%; left:0; right:0; }` + `data-parallax="0.26"`；`.cat-cover-media { position:absolute; inset:-12% 0; }` + `data-parallax="0.18"`；`img { width:100%; height:100%; object-fit:cover; }`，`transform: scale(1.1)`，首屏图 `loading="eager" fetchpriority="high"`，其余 `loading="lazy"` |
| 渐变 scrim | 固定深色 `linear-gradient(180deg, rgba(10,11,14,.45) 0%, rgba(10,11,14,.08) 38%, rgba(10,11,14,.85) 100%)`；底部白字 `#f4f1e8` 最坏对比 **11.70:1**（§2.4） |
| 巨型描边编号 `.cat-num` | `top:12vh; left:var(--pad); font: 400 clamp(7rem,20vw,19rem)/1 var(--serif); color:transparent; -webkit-text-stroke:1px rgba(244,241,232,.34); opacity:0; transform:translateY(30px)`，`.cat-cover.in` 时 `opacity:1; transform:none`；内容 `01`–`07`，`aria-hidden="true"` |
| 底部文字块 | `.hero-content { left/right: var(--pad); bottom: clamp(64px,12vh,140px); z-index:2 }`；`.cat-content { bottom: clamp(56px,11vh,130px); z-index:2; color:#f4f1e8 }`；标题 `data-split` 逐词上浮，副行与英文标签在底部暗区内 |
| 竖排英文 `.hero-side` | `position:absolute; top:50%; right:28px; transform:translateY(-50%); writing-mode:vertical-rl; font-size:.66rem; letter-spacing:.5em; color:rgba(244,241,232,.55); text-shadow:0 2px 12px rgba(0,0,0,.6)`；`aria-hidden="true"`；`≤900px display:none` |
| SCROLL 指示 `.hero-scroll` | `bottom:30px; left:50%; transform:translateX(-50%); display:flex; flex-direction:column; gap:12px; aria-hidden="true"`；文字 `SCROLL` `.6rem/0.44em`，下方 `1px × 46px` 竖线，`::after` 用 `var(--accent)` 以 `scroll-line 2s var(--ease) infinite` 下滑；`reduced-motion` 时静止不循环 |
| 封面入口语义 | 系列封面整块为 `<a href="series/<slug>.html">` 或在底部暗区放常显文字链接「查看该系列全部 N 张 →」；**不靠 hover 显现**；封面图 `alt` 写客观画面事实 |

---

## 6. 组件样式（全态）

### 6.1 顶栏双入口 + 悬停分类子菜单 + 滚动高亮 + 配色圆点

- `.site-head`：`position:fixed; inset:0 0 auto; z-index:100; height:var(--header-h)`（`78px` / ≤900px `64px`），`padding:0 var(--pad)`，flex 两端对齐；初始 `border-bottom:1px solid transparent`；滚动 `scrollY > 40` 时 `.scrolled`：`background:rgba(<bg>,.92); backdrop-filter:blur(14px); border-bottom-color:var(--line)`（§2.4）。
- 站名 `.brand`：`惊蛰` `1.35rem/1 var(--serif) letter-spacing:.14em` + 下行 `JINGZHE` `.6rem/0.42em var(--sans) var(--ink-faint)`；回 `index.html`，点击区 ≥44×44px。
- 导航仅两项：`Photographs`（首页 `#works` 或 `index.html`；悬停/聚焦/点击展开 7 系列子菜单）与 `About Me`（`about.html`）；`aria-label="主导航"`；链接 `1.05rem/0.2em var(--ink-dim)`，`padding:12px 8px` 保证 ≥44px 点击高；hover/active `var(--ink)`；`::after` 1px `var(--accent)` 下划线 `scaleX(0→1)` `.45s var(--ease)`；当前页 `.is-active` + `aria-current="page"`（`about.html` 为 About Me，其余为 Photographs）。**全站不出现「联系」导航项，不出现 `contact.html` 链接。**
- 分类子菜单 `.nav-sub`：`top:calc(100% + 14px); min-width:210px; padding:8px 0; background:var(--bg-soft); border:1px solid var(--line); border-radius:6px; box-shadow:0 22px 60px rgba(0,0,0,.3)`（Starglow 风格允许 6px 圆角与浮层阴影，仅限子菜单，不扩展到卡片）；展开由 `:hover`、`:focus-within`、`.open` 共同触发，`opacity .35s + transform .45s var(--ease)`；每行 `min-height:44px; padding:12px 22px; display:flex; justify-content:space-between`，中文系列名 `var(--ink-dim)` → hover `var(--ink)` + `background:var(--surface)`，右侧序号 `01`–`07` 用 `var(--accent)` `.74rem/0.12em`。
- 滚动高亮：首页用 `IntersectionObserver({ rootMargin:"-35% 0px -55% 0px" })` 观察 7 个 `.cat-cover` 区域，命中项在子菜单加 `.is-active` + `aria-current="location"`；系列页/详情页高亮所属系列对应子菜单项。
- 移动端/无 hover（≤900px）：点击 `Photographs` 切换 `.open` 并同步 `aria-expanded`；子菜单右对齐（`right:0; min-width:190px`）；`Esc` 关闭并把焦点还给 `Photographs`；点击外部自动收起；点击子菜单项后收起并跳转/滚动。
- 配色圆点按钮 `.nav-palette`：`44×44px` 点击区（视觉圆形 38px，≤900px 视觉 34px 但点击区仍 44×44px），`border:1px solid var(--line)`，`color:var(--ink-dim)`，hover `color/border` 变 `var(--accent)` + `rotate(24deg)` `.35s var(--ease)`；focus `outline:2px solid var(--accent); outline-offset:2px`。交互规则见 §2.5。

### 6.2 页脚大号邮箱（唯一联系入口）

- `.site-foot`：`border-top:1px solid var(--line); background:var(--bg-soft); padding-block:clamp(80px,13vh,170px) 34px`，`.container` 内左对齐。
- 大标题：沿用站点既有页脚文案，`clamp(3rem,9.5vw,9rem)/1 var(--serif) letter-spacing:.05em var(--ink)`，`data-split`。
- 主邮箱：`2410199152@qq.com`，`<a href="mailto:2410199152@qq.com?subject=%E6%91%84%E5%BD%B1%E4%BD%9C%E5%93%81%E5%90%88%E4%BD%9C%E5%92%A8%E8%AF%A2">`，`clamp(1.2rem,2.6vw,2.2rem) var(--serif) var(--accent)`，点击区 ≥44px；下划线动画 `background-image:linear-gradient(currentColor,currentColor); background-size:0 1px → 100% 1px` `.5s var(--ease)`（hover 与 `:focus-visible` 都触发）；AA 校正后最低 4.98:1。
- 复制按钮：「复制邮箱」次按钮，无圆角填充，1px `var(--line-ui)` 等价边框（`rgba(ink,.32)`），`min-height:44px`，点击后文字变「已复制」并由 `aria-live="polite"` 播报。
- `.foot-meta`：上边距 `clamp(60px,10vh,120px)`、`padding-top:24px`、`border-top:1px solid var(--line)`，`.72rem/0.18em var(--ink-faint)`，包含 `© 2026 惊蛰`、`All Rights Reserved`、「回到顶部 ↑」与 `about.html` 链接；hover `var(--ink)`。**不出现 contact.html。**

### 6.3 全屏灯箱改造（Starglow 外观 + 现有无障碍契约不回归）

| 项 | 规定 |
|---|---|
| 外观 | 背景深色 4 套 `rgba(10,11,14,.94)` / P2 `rgba(247,245,240,.96)`；淡入 `.45s ease`；居中 `<figure>`，图片 `max-width:min(88vw,1300px); max-height:76vh; width:auto; height:auto; object-fit:contain`（**自然比例不裁切**）；标题 `1.1rem var(--serif) letter-spacing:.1em var(--ink)`，副行 `.75rem/0.22em var(--ink-dim)`，底部计数器 `.74rem/0.3em var(--ink-faint)` |
| 按钮 | `.lb-close / .lb-prev / .lb-next`：`52×52px` 圆形（`border-radius:50%`，仅灯箱控件允许），`border:1px solid rgba(233,229,218,.25)`（P2 改 `rgba(63,61,56,.28)`），`color:var(--ink)`，hover 背景 `rgba(ink,.12)` + 边框 `rgba(ink,.6)`；关闭 `top:22px; right:24px`，左右 `left/right:24px; top:50%`；≤900px 左右贴边 `10px`；常显，≥44×44px |
| 必须保留的 DOM/契约 | `role="dialog" aria-modal="true" aria-label="照片查看器"`；打开时存 `document.activeElement`，焦点移入对话框，`Tab`/`Shift+Tab` 锁定，关闭后 `returnFocus.focus()` 精确回到触发缩略图；`body` 锁滚动、其余 `inert`（或 `aria-hidden="true"`）；`aria-live="polite"` 播报「第 n 张，共 N 张：标题」；先更新 `alt`/标题/EXIF 文本再换图 |
| 键盘与触屏 | `←` 上一张、`→` 下一张、`Esc` 关闭、`Home` 首张、`End` 末张；**到达边界保持当前张（不循环，与 Starglow 参考的取模回绕不同）**；触屏仅 `|dx| > 48 && |dx| > |dy|` 时左滑下一/右滑上一；**无自动轮播、无缩放动画** |
| 信息侧栏 | 保留现有 6 项 EXIF `<dl>` 与「查看详情页」链接至 `photo/<slug>.html`；桌面右侧 `280px` 窄栏（或参考底部居中信息块，但 6 项 EXIF 与详情入口不得删减）；灯箱不出现 `contact.html` 链接 |

### 6.4 照片详情页（103 页共用模板）

1. 顶栏（双入口 + 配色按钮）；2. 面包屑「全部系列 / 系列名 / 照片标题」（`13px var(--ink-dim)`）；3. **主图自然比例**（`width:100%; height:auto; display:block`，不 `cover`、不固定高，居中留黑，`srcset`/`sizes="100vw"`/`width`/`height`/`alt` 齐全，首图 `eager fetchpriority="high"`）；4. 图下右侧 `光圈 / 快门 / 焦距`（§4.2，不遮挡图片）；5. 编号 `01 / 14` + H1 照片标题（`.serif`，`clamp(2.4rem,6vw,4.5rem)`）+ `地点 / 年份 · 拍摄日期`；6. **完整 EXIF `<dl>` 8 行**（相机/镜头/焦距/光圈/快门/感光度/拍摄日期/拍摄地点，缺失显示「未记录」，每行 `padding:12px 0`，1px `var(--line)`）；7. **版权条**：`版权许可：All Rights Reserved` + 使用限制 +「邮件咨询授权」`mailto:2410199152@qq.com?subject=...`（**替代原 `contact.html` 链接**）；8. 同系列上一张 / 回到系列 / 下一张；9. 页脚大号邮箱。

### 6.5 关于页 / 404 页 / 返回顶部 / 无图占位

- **关于页 `about.html`**：居中 100svh `.about-hero`（英文小标签 + H1 `惊蛰` + 身份行 `var(--muted)` + 年份/地点行 `var(--accent)`，竖排英文装饰）→ `.about-body` 12 栏（左侧 `1/4` 放 `01 — STORY` 标签，右侧 `5/12` 为衬线正文 `18.4–24.8px/1.85 var(--ink-dim)`）→ `.about-quote` 大字引言 → `.about-contact` 区放 `mailto:2410199152@qq.com` + 复制按钮 → 页脚。**注意**：现有 `about.html` 正文中「通过联系页发邮件」与「聊聊用图与约拍」指向 `contact.html`，前端改造时必须改为邮件/页脚锚点措辞（文案由内容侧确认，本规范不代拟）。
- **404 页**：居中 100svh，巨型描边 `404`（`clamp(7rem,20vw,19rem)`，`aria-hidden="true"`）+ H1「页面未找到」+ 说明 + 「返回首页」「浏览系列」两枚文字链接（≥44px）+ 页脚大号邮箱。
- **返回顶部**：滚动超过 2 屏出现在右下 `24px`，`44×44px` 圆形，`border:1px solid rgba(ink,.28)`，`aria-label="返回顶部"`；hover 反色；`reduced-motion` 瞬时跳转。
- **无图占位块**：`aspect-ratio:3/2; background:var(--img-bg); border:1px solid var(--line); border-radius:0; box-shadow:none;`，居中 `NO IMAGE` + `<slug>` 用 AA 校正后 `var(--ink-faint)`（最低 4.63:1）；`role="img" aria-label="照片待补充"`；不进灯箱、不重试。

---

## 7. 全套动效参数与 CLS / 无障碍保障

缓动：`--ease: cubic-bezier(.19, 1, .22, 1)`；`--ease-soft: cubic-bezier(.165, .84, .44, 1)`。

| 动效 | 触发 | 参数 | CLS / 无障碍保障 |
|---|---|---|---|
| Preloader | 冷加载一次性 | 内层 `.preloader-name` (`clamp(3rem,9vw,6rem)`) 与 `.preloader-en` `pre-rise .9s var(--ease)` 上浮 28px；`.preloader-bar i` `pre-load 1.4s .2s` 横向 `--accent` 1px 线；退场 `transform:translateY(-100%) .9s var(--ease)` + `visibility:hidden`，移除节点 | **默认 `display:none`，仅内联头脚本加 `html.js` 后启用**（无 JS 不挡内容）；`aria-hidden="true"` + `pointer-events:none` on `.done`；不阻塞首屏 LCP：hero 100svh 与图片 `width/height` 预留、`loading="eager" fetchpriority="high"`，首图解码或 `DOMContentLoaded` 后 ≤1200ms 退场，硬上限 1800ms（参考版 700+3200ms 过长，需收紧）；`prefers-reduced-motion` 或 `navigator.connection?.saveData` 时完全禁用 |
| 文字拆行 `data-split` | 元素进入视口 `IntersectionObserver({threshold:.12, rootMargin:"0px 0px -7% 0px"})` | 按空格/中文标点切块，包 `.w > .wi`；`.wi` `translateY(112%) → 0`，`1.05s var(--ease)`，`transition-delay: calc(var(--i,0) * 55ms)` | 源文本仍在 DOM，读屏读原句；`reduced-motion` 时 `transform:none; opacity:1`，不做拆分位移；不触发重排（仅 transform） |
| `.reveal` / `.reveal-img` | 进入视口加 `.in`（只观察一次并 `unobserve`） | `.reveal`：`opacity 0→1 .9s var(--ease-soft)` + `translateY(56px)→0 1s var(--ease)`；`.reveal-img`：`clip-path inset(0 100% 0 0)→inset(0 0 0 0) 1.15s var(--ease)`，内层 `.img` `scale(1.16)→1 1.5s var(--ease)` | `reveal-img` **只用于 hero / 分类封面**；网格图用 `.reveal` 保证不裁切；`reduced-motion` 强制 `opacity:1; transform:none; clip-path:none`；不设初始 `height:0` 或 `display:none`，CLS 0 |
| `data-parallax` | `scroll`/`resize`（passive + `requestAnimationFrame` 节流） | `translate3d(0, (rect.top + rect.height/2 - vh/2) * -speed, 0)`；hero `speed=0.26`、分类封面 `0.18`；视口外 ±100px 跳过 | 仅 `transform`，不影响文档流与 CLS；容器 `inset:-15%/-12%` 预留位移空间不露边；`reduced-motion` 时 `transform:none` 且不注册监听 |
| hover 图片微缩放 | `pointer: fine` hover | 封面图静态 `scale(1.1)`；网格图 `scale(1)→scale(1.035) 1.1s var(--ease)` | 网格 `.g-media { overflow:visible }` 不裁切；触屏无 hover 不触发；`reduced-motion` 关闭 |
| 自定义光标（点 + 环） | `@media (pointer: fine) and (hover: hover)` 且非 `reduced-motion` | `.cursor-dot` 7px `var(--accent)` 直随鼠标；`.cursor-ring` 38px `1px solid var(--ink-dim)` 以 `lerp 0.16` 缓随；悬停 `a, button, .g-item, .lightbox` 时 `body.cursor-grow` 环放大至 72px、边框 `var(--accent)` `.35s var(--ease-soft)`；离开窗口 `cursor-hide` | `pointer-events:none; aria-hidden="true"`；**不隐藏系统光标**（键盘/低视力不受影响）；触屏与粗指针完全不初始化；焦点态仍用 `:focus-visible` 2px 实线，不依赖光标；`reduced-motion` 时 `display:none` |
| 配色切换 | 空格 / 圆形按钮 | `body` `background-color/color .56s ease`；按钮 `rotate(24deg) .35s var(--ease)` | 只改颜色不改盒模型，CLS 0；`aria-live` 播报 |
| 灯箱淡入 | 打开/关闭 | `opacity .45s ease`；切换照片无过渡 | 焦点锁定与归还不依赖动画时长；按钮常显 |

### 7.1 `prefers-reduced-motion: reduce` 全量降级（硬项）

```css
@media (prefers-reduced-motion: reduce){
  html{ scroll-behavior:auto; }
  *,*::before,*::after{ animation-duration:.01ms !important; animation-iteration-count:1 !important; transition-duration:.01ms !important; }
  [data-split] .wi,.reveal,.reveal-img,.reveal-img .img{ opacity:1 !important; transform:none !important; clip-path:none !important; }
  .cursor-dot,.cursor-ring{ display:none !important; }
  .preloader{ display:none !important; }
  [data-parallax]{ transform:none !important; }
}
```

同时 JS 侧：`prefersReduced` 为真时不注册 parallax 与 cursor、不拆行位移、滚动跳转用 `behavior:"auto"`、跳过 preloader；灯箱依旧保持完整焦点与键盘功能（只是无淡入）。

### 7.2 无障碍硬项

- 对比度：§2.3 校正后 5 套 × 全组合 ≥4.63:1；封面压字按 §2.4 固定暗 scrim（≥11.70:1）；顶栏玻璃按 §2.4 `rgba(bg,.92)`。
- 触控目标：导航、子菜单项、配色圆点、灯箱三键、复制按钮、返回顶部、页脚邮箱全部 `≥44×44 CSS px`（灯箱圆形 52px、配色视觉 38px 但点击区 44px）。
- 焦点态：`:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }`，P0/P1/P2/P3/P4 下 `accent/bg` 分别为 5.61/6.83/5.92/7.35/6.24:1，均 ≥3:1；skip link 为首个可聚焦元素（沿用现有 `.skip-link`）。
- ARIA：主导航 `<nav aria-label="主导航">`、子菜单按钮 `aria-expanded`、面包屑 `<nav aria-label="面包屑">`、灯箱 `role="dialog" aria-modal="true" aria-label="照片查看器"` + `aria-live="polite"`、配色按钮 `aria-label` + `aria-live` 播报、占位块 `role="img"`；巨型编号/竖排英文/SCROLL/光标/preloader 均 `aria-hidden="true"`。
- 语义：每页唯一 H1/TDK/canonical/og/JSON-LD 原样保留；EXIF 用 `<dl>`；标题层级 H1→H2→H3 连续；全部 `<img>` 有描述性 `alt` 与 `width`/`height`。

---

## 8. 响应式断点（900 / 560 为主，兼容 720 / 1280）

| 断点 | 视口 | 布局变化 |
|---|---|---|
| 宽屏 | ≥1280px | `.container` 封顶 `1560px`，`--pad` 达 `76px`，`--header-h:78px`；12 栏错落全开，gap `36px`；巨型编号达 `304px`；灯箱左图 + 右侧 EXIF 侧栏 |
| 桌面 | 900–1279px | `--pad: clamp(20px,4vw,51px)`，12 栏错落全开，gap `18–30px`，顶栏 `78px`；导航悬停展开子菜单 |
| **主断点** | **≤900px** | 顶栏 `64px`；`Photographs` 由悬停改为**点击展开**子菜单（右对齐 `190px`，`aria-expanded`），竖排英文隐藏，SCROLL 靠底 `20px`；配色按钮视觉直径 `34px`（点击区仍 44×44）；**12 栏错落网格折叠为单列**（`grid-column: 1/-1; margin-top:0`），gap `46px`，左右 `--pad`，`＋` 提示隐藏；关于页 12 栏折叠单列；灯箱左右键贴边 `10px` |
| **兼容检查点** | **720px** | 现有 `720px` 媒体查询**不再定义第二套导航或 2 列网格**，只用于兼容旧规则的清理检查：不得复活 3 项导航、不得出现 `contact.html` 链接、不得引入裁切画幅 |
| 窄屏 | 560–719px | 单列布局、页脚标题缩小、`foot-meta` 仍横向排布 |
| **主断点** | **≤560px** | 导航项间距 `18px`；`.brand span`（`JINGZHE`）隐藏；英文大间距标签字距降到 `0.28em`；`.foot-meta` 纵向堆叠；Hero/分类标题下限 `51.2/54.4px` 不折行溢出；`--pad:20px` |

> ≤900px 折叠为单列是 Starglow 参考的规则，覆盖旧规范 720–899px 两列；这是用户裁定「完全改成 Starglow 视觉」后的显式变更。

---

## 9. 关键页面线框与视觉说明（覆盖全站全部页面类型）

### 9.1 首页 `index.html`

```
┌─ 固定顶栏 78px（≤900:64px）：惊蛰 / JINGZHE   Photographs▾  About Me  ◯配色 ─┐
│  ── 悬停/点击 Photographs → 7 系列子菜单（01 桂林 … 07 年，滚动高亮）─────────  │
│                                                                            │
│  [HERO · 100svh，cover + data-parallax .26 + 固定暗 scrim]                  │ ← 视觉重心 A
│       巨型衬线 H1（data-split 逐词上浮）                    │ 竖排英文(装饰) │
│       底部暗区：kicker / H1 / 一句副题                       │               │
│                                    ↓ SCROLL 竖线动画                        │
├─ intro：大字衬线引言（data-split，最多 15em）──────────────────────────────────┤
├─ 作品 Works（巨型衬线 H2）────────────────────────────────────────────────────┤
│  [分类 01 · 100svh 封面：巨型描边 01 / 桂林 / GUILIN / 导语 → series/guilin.html]│ ← 视觉重心 B（×7）
│  [该系列 4–6 张自然比例 12 栏错落预览；图下右侧 f/8 · 1/250s · 35mm]           │
│  [查看该系列全部 14 张 →]                                                  │
│  [分类 02 … 分类 07，同结构，cover 与压字，导语与张数各不同]                    │
├─ 页脚：大标题 / 2410199152@qq.com（下划线动画 + 复制邮箱）──────────────────────┤ ← 视觉重心 C（唯一转化）
│  © 2026 惊蛰 ｜ All Rights Reserved ｜ 回到顶部 ↑                             │
└────────────────────────────────────────────────────────────────────────────┘
```

**视觉说明**：首屏靠 cover 大图 + 巨型衬线 + SCROLL 建立沉浸感；7 个分类封面复用 Starglow 全屏节奏，但每个封面后接「自然比例错落预览 + 进入独立系列页」把 114 页信息架构接回；页脚大号邮箱是唯一联系动作。

### 9.2 系列页 `series/<slug>.html`（7 页，如 `guilin.html` 14 张）

```
┌─ 固定顶栏：惊蛰 / JINGZHE    Photographs▾(子菜单高亮 01 桂林)  About Me  ◯ ─┐
│  面包屑：全部系列 / 桂林                                                    │
│  [本系列 100svh 分类封面：巨型描边 01 / cover + scrim / H1 桂林 / GUILIN / 导语] │ ← 视觉重心 A
│  ── 全部 N 张作品 · 12 栏错落自然比例网格（gap 18–36px，align-items:start）──  │ ← 视觉重心 B
│   [01 自然比例，跨列 2/8]        [02 自然比例，跨列 7/13，上移]              │
│     桂林 01                        桂林 02                                │
│                    f/8 · 1/250s · 35mm（图下右对齐）                       │
│   [03 跨列 3/9，下移]           [04 跨列 8/13，上移]                        │
│   … 按 01–N 顺序；点图开灯箱，图注链接进 photo/<slug>.html                   │
│  ── 上一系列 / 回到全部系列 / 下一系列 ──                                    │
├─ 页脚：大标题 / 2410199152@qq.com / 复制邮箱 / © 2026 惊蛰 ──────────────────┤
└────────────────────────────────────────────────────────────────────────────┘
```

**视觉说明**：封面展示性 `cover` 压字，进入作品区立刻切换为自然比例、不裁切、图下右对齐三项 EXIF；横幅、竖幅与 7.45:1 全景按真实高度错落，无统一裁切框；≤900px 全部折叠单列。

### 9.3 灯箱打开态（系列页 overlay）

```
┌─ rgba(10,11,14,.94)（P2 为 rgba(247,245,240,.96)）───────────────────────────┐
│                                                       ┌── 52×52 圆形 × ──┐  │
│  ┌ 52×52 ← ┐     [主图 contain，max-height 76vh，自然比例不裁切]            │  │
│  └─────────┘                                           ┌ 52×52 → ┐        │  │
│                      桂林 01 · 桂林 / 2026                                  │  │
│                      ─── 6 项 EXIF + 「查看详情页」 ───                    │  │
│                      3 / 14（aria-live="polite"）                         │  │
└────────────────────────────────────────────────────────────────────────────┘
```

**视觉说明**：Starglow 圆形描边按钮替代旧方形按钮，其余键盘、触屏、焦点锁定与精确归还、EXIF 与详情入口契约完全保留；边界不回绕、无自动播放与缩放动画。

### 9.4 照片详情页 `photo/p-<YYYY>-<NNN>.html`（103 页）

```
┌─ 固定顶栏：惊蛰 / JINGZHE    Photographs▾(高亮所属系列)  About Me  ◯ ────────┐
│  面包屑：全部系列 / 桂林 / 桂林 01                                          │
│  [主图：自然比例 width:100%; height:auto，居中留黑，不裁切]                   │ ← 视觉重心 A
│                              f/8 · 1/250s · 35mm（右下常显）                │
│  01 / 14 → H1 桂林 01（衬线）→ 桂林 / 2026 · 2026-11-11                      │
│  ── EXIF <dl> 8 行（缺失显示「未记录」）─────────────────────────────────────  │ ← 视觉重心 B
│  相机 / 镜头 / 焦距 / 光圈 / 快门 / 感光度 / 拍摄日期 / 拍摄地点              │
│  ── 版权条：版权许可：All Rights Reserved ｜ 邮件咨询授权(mailto，非 contact) ─│
│  上一张 ｜ 回到桂林 ｜ 下一张                                                │
├─ 页脚：大号邮箱 2410199152@qq.com / 复制邮箱 / © 2026 惊蛰 ──────────────────┤
└────────────────────────────────────────────────────────────────────────────┘
```

**视觉说明**：从极简细线表切换为衬线展陈，但主图不裁切、EXIF `<dl>` 与版权条完整保留（仅把「联系合作」目标从 `contact.html` 改为 `mailto:`）。

### 9.5 关于页 `about.html` 与 `404.html`

```
┌─ 关于页 ──────────────────────────────┬─ 404 ─────────────────────────────┐
│ 固定顶栏（About Me 高亮）             │ 固定顶栏（Photographs）            │
│ [100svh 居中：ABOUT ME / 惊蛰(巨型)    │ [100svh 居中：巨型描边 404        │
│   身份行 var(--muted) / 年份 var(--accent)]│  H1 页面未找到 / 说明              │
│ ── 01 — STORY ─ 12 栏左侧标签         │  返回首页 ｜ 浏览系列               │
│    右侧 5/12 衬线正文 18.4–24.8px     │ ]                                 │
│ ── 大字引言 blockquote ──             │ 页脚大号邮箱                       │
│ ── 联系区：2410199152@qq.com + 复制 ──│                                   │
│ 页脚大号邮箱 ────────────────────────  └────────────────────────────────────┘
```

**视觉说明**：关于页沿用 Starglow 的居中巨字 + 12 栏正文网格，原「联系页」措辞与链接改为页脚邮箱/本页联系方式；404 用巨型描边编号维持风格统一，不新增搜索框或插画。

---

## 10. 与用户 4 项决策对照检查表

| 用户决策 | 本规范如何落实 | 前端验收点 |
|---|---|---|
| ① 保留 114 页 IA 与 103 张真实照片，sitemap 110 内容页不变 | 首页 Hero + 7 分类封面/预览，7 个 `series/<slug>.html` 与 103 个 `photo/<slug>.html` 全部保留，`data/series.json`、`data/photos.json` 字段与 206 张派生图路径不改；仅删除 `contact.html`（静态 HTML 114→113，sitemap 仍 110） | 逐页比对 URL 与 JSON；sitemap `<loc>` 数 110；图片 100% 指向既有 `assets/photos/{thumb,full}/<slug>/`；无新增或丢失照片 |
| ② 完整引入 5 套随机柔和配色并记住上次选择，对比舒适 | §2.1 五套原色 + §2.3 AA 校正值；空格/圆点按钮从 4 套非当前色随机切换并写 `localStorage("jz-palette")`；`<head>` 同步恢复防闪色；5 套 × 全组合 ≥4.63:1 | 逐套切换检查正文/小字/邮箱/子菜单；刷新后配色保持；空格在按钮/链接聚焦与灯箱打开时不误触 |
| ③ 全套 Starglow 动效且 reduced-motion 全量降级 | §7 preloader / `data-split` / `.reveal` / `.reveal-img` / `data-parallax` / hover 微缩放 / 自定义光标（仅 fine pointer），逐项给时长与缓动；§7.1 全量降级；CLS 0 措施逐项列明 | 开启系统「减少动态效果」后无 preloader、无拆行位移、无视差、无光标、无平滑滚动；冷加载 CLS ≤0.1 |
| ④ 顶部双入口、彻底删除 contact.html、页脚大号邮箱 | 顶栏仅 `Photographs` + `About Me` + 配色圆点按钮；7 系列子菜单悬停/点击展开 + 滚动高亮；页脚 `2410199152@qq.com` 下划线动画 + 复制邮箱；全部 `contact.html` 链接与文案改指邮件/页脚 | 全站搜 `contact.html` 结果 0（含 HTML/JSON-LD/robots/sitemap/JS）；导航 `<nav>` 内仅 2 个 `<a>`；页脚邮箱为唯一联系动作 |

### 10.1 现有硬约束不回归清单

`署名 惊蛰 / JINGZHE`、`© 2026 惊蛰`、`All Rights Reserved`、正式域名 `https://aricelliot.github.io/photo-portfolio`、全站 `data-root` 相对路径（根级 `"."`、`series/` 与 `photo/` 内 `".."`、禁止前导 `/`）、详情页 6 项 EXIF + 日期 + 地点 + 版权条 + 上下张链接、灯箱键盘/触屏/焦点锁定/精确返回/ARIA/aria-live、触控目标 ≥44×44、skip link、每页唯一 H1/TDK/canonical/og/JSON-LD、冷加载 CLS ≤0.1 —— 全部维持现状，不因换肤回归。

---

## 这套规范的关键取舍

1. **展示层放开 `cover`、作品层守住原画幅**：首页 hero 与 7 分类封面按用户裁定采用 Starglow 全屏沉浸（cover + 固定暗 scrim + 压字），但 103 张作品网格与详情页主图坚决不裁切，并用「12 栏错落 + 图下右对齐 EXIF」承接 Starglow 的版式气质；这样既有沉浸感，又不毁掉 7.45:1 全景与竖幅作品。
2. **五套配色全部做 AA 数值校正**：不照搬参考的 `--ink-faint` 与 P2 浅米白原值（7 处不达标），只微调小字与强调色的明度，保留色相与柔和感，换来任意配色下任意文字组合 ≥4.63:1。

## 前端最容易做走样的 2 个点

1. **把 `.g-media` 的 `aspect-ratio` / `overflow:hidden` / `object-fit:cover` 一起搬进作品网格，或把 `reveal-img` 的 `clip-path` 套在网格图上**：会让 103 张照片被裁切或 hover 微缩放被切边；网格必须 `width:100%; height:auto; overflow:visible`，`reveal-img` 只给 hero / 分类封面。
2. **照抄参考 `main.js` 的随机配色与灯箱逻辑**：参考的 `randomPalette()` 对比度阈值仅 2.2–3.2（不达 AA）、且保存整组 HSL 字符串并有首帧闪色；参考灯箱 `lbStep` 用取模回绕且焦点锁定/精确返回缺失。本规范要求改为 5 套固定校正色 + 索引记忆 + 边界不回绕 + 完整 `dialog` 焦点契约。

## 需要用户拍板的 1–2 个决策

1. **首页 7 个分类封面后的预览张数**：本规范暂定每系列 4–6 张自然比例预览 + 独立系列页承载全部作品；若希望首页更像参考的单页全画廊（7 组封面后直接铺完全部 103 张），会增加首页体积并弱化 7 个系列页的存在感，需确认。
2. **P2 浅米白配色的打卡页观感**：校正后 `#8f4d26` 强调色与 `#66615a` 小字比参考原值略深（对比度从 2.95 → 5.92），浅色模式会更「沉稳」而非「粉彩」；如需完全保留原浅色调，只能接受局部文字不满足 AA，需二选一。
