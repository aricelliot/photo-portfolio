# 站点规格卡 · 风光摄影作品展示站

> 由 `requirement-architect` 产出，基于 G0 确认行及素材实测修订（T-P1-ARCH-REV）。**这是全队唯一的施工依据**：前端、内容、视觉、部署均照此执行。
> 七节齐全；第五节接口契约已冻结，字段名、类型、必填性、错误码一次定死，不含任何未决项。
> **本次修订事实基线**：用户真实素材 `G:\修好的` 共 7 个分类 / 103 张 JPEG（原图 971 MB）+ 1 张 `.dng` 不入库；7 个系列沿用文件夹中文原名，103 张全部收录，EXIF 自动提取且不读 GPS；站点共 114 个静态 HTML（7 系列页 + 103 照片详情页 + index/about/contact/404），`sitemap.xml` 列 110 个作品内容页。第五节字段名与错误码保持不变，仅补充规模、EXIF 映射与边界约束。

---

## 1. 站点定位

- **站点类型**：个人站（personal）· 附加模块：多页作品集 / 画册式索引 / 单张 EXIF 详情。
  - 按六类归为「个人站」，但**不套用一页式个人简历结构**：G0 已明确多页 + 作品详情页，作品排第一，自我介绍放最后。
- **目标访客**：
  1. 摄影同好：在桌面或手机上按系列浏览风光照片，关心画面本身与拍摄参数（机身/镜头/焦段/光圈/快门/ISO）。
  2. 潜在合作方（图片编辑、品牌方、展览策展、图库采购）：从单张详情页核对版权与拍摄信息，进而发邮件洽谈授权或约拍。
  3. 搜索引擎自然流量：通过「地点 + 风光摄影 + 拍摄参数」类长尾词进入单张详情页。
- **核心转化动作（唯一）**：**通过联系页发出一封合作邮件**（入口路径：浏览作品系列 → 单张详情看拍摄参数与版权 → 联系页 `mailto:` 发邮件）。
  - 页面停留、灯箱浏览、社交关注均为辅助动作，不作为第二转化目标；因此不设订阅、不设表单、不设账号。
- **视觉基调（继承 G0，供视觉/前端对齐，不替代 design-spec.md）**：深色沉浸画廊，近黑底 `#0b0b0d` / 白字 `#f2f2f2` / 中灰 `#8a8f98` / 1px 细线 `#26262c`；极简顶栏 + 首页系列门；保留照片原始画幅不裁切；不做自动轮播、彩色 CTA、圆角阴影卡片、hover 才显示的关键信息。

---

## 2. 站点地图

采用 G0 确认的 URL 约定（**本规格卡拍定并冻结**）：全部为真实静态 HTML 文件，路径不带前导 `/`，以兼容 GitHub Pages 仓库子路径部署。
**站点规模（修订后冻结）**：`1 首页 + 1 关于 + 1 联系 + 7 系列页 + 103 照片详情页 + 1 兜底页 = 114 个静态 HTML`；`sitemap.xml` 列 **110 个作品内容页**（7 系列页 + 103 照片详情页）。

```
index.html                         首页：极简顶栏 + 7 个系列门 + 文字系列索引 + 页脚联系入口
├── series/guilin.html              桂林（14 张）
├── series/xizang.html              西藏（20 张）
├── series/qinghai.html             青海（17 张）
├── series/guizhou.html             贵州（12 张；另有 1 张 DSC_0002.dng 不入库）
├── series/xiamen.html              厦门（10 张）
├── series/sunrise-sunset.html      日出日落（6 张）
├── series/nian.html                年（24 张，年度精选合集）
│   └── photo/<photo-slug>.html     103 张照片详情页：大图 + EXIF + 版权 + 联系入口
├── about.html                      关于
├── contact.html                    联系
└── 404.html                        未命中页兜底
```

**7 个系列固定映射（slug 已由用户裁定，显示名沿用文件夹中文原名）**

| `order` | 源文件夹 | 系列显示名 `title` | `slug` / `id` | JPEG 张数 | `location` 取值 |
|---|---|---|---|---|---|
| 1 | `桂林` | 桂林 | `guilin` / `s-guilin` | 14 | `桂林` |
| 2 | `西藏` | 西藏 | `xizang` / `s-xizang` | 20 | `西藏` |
| 3 | `青海` | 青海 | `qinghai` / `s-qinghai` | 17 | `青海` |
| 4 | `贵州` | 贵州 | `guizhou` / `s-guizhou` | 12 | `贵州` |
| 5 | `厦门` | 厦门 | `xiamen` / `s-xiamen` | 10 | `厦门` |
| 6 | `日出日落` | 日出日落 | `sunrise-sunset` / `s-sunrise-sunset` | 6 | `地点未详` |
| 7 | `年` | 年 | `nian` / `s-nian` | 24 | `地点未详` |

> 合计 `14+20+17+12+10+6+24 = 103` 张 JPEG；主题类系列「日出日落」「年」不按虚构地点归类，`location` 一律填 `"地点未详"`。

**跳转关系（有向）**

| 起点 | 终点 | 触发 |
|---|---|---|
| 任意页顶栏 | `index.html` / `about.html` / `contact.html` | 点击导航 |
| `index.html` 系列门 / 文字索引 | `series/<slug>.html`（7 个固定 slug） | 点击系列 |
| `series/<slug>.html` 照片网格 | 全屏灯箱（同页 overlay） | 点击照片 |
| 全屏灯箱「查看详情页」 | `photo/<photo-slug>.html` | 点击链接 |
| `series/<slug>.html` 面包屑 | `index.html` | 点击「全部系列」 |
| `photo/<photo-slug>.html` 面包屑 | `series/<slug>.html`、`index.html` | 点击系列名 / 首页 |
| `photo/<photo-slug>.html` / `about.html` / 系列页页脚 | `contact.html` | 点击「联系合作」 |
| `contact.html` | `mailto:` / 社交外链 | 点击发信或社交链接 |
| 任意页「返回顶部」 | 当前页 `#top` | 点击 |
| 任意未命中 URL | `404.html` | GitHub Pages 404 |

**URL 约束（冻结）**
- `<slug>`：小写 ASCII 字母/数字/连字符，正则 `^[a-z0-9]+(?:-[a-z0-9]+)*$`，长度 1–40，全站唯一。
- 系列页与照片详情页各占独立目录 `series/`、`photo/`，不共用文件名，避免 slug 撞名。
- **照片页 `slug` 由 `photo-id` 确定性生成：`slug = id.toLowerCase()`**（例：`p-2024-001` → `photo/p-2024-001.html`）；103 个 `photo-id` 全站唯一，因此 103 个 URL 天然唯一、无人工命名环节。
- 页面间超链接一律由 `data-root` 前缀拼接：`index.html` 等根级页用 `./`（如 `./series/guilin.html`），`series/` 与 `photo/` 内的页用 `../`（如 `../series/guilin.html`、`../contact.html`）。**禁止出现 `/assets/...`、`/css/...` 等以 `/` 开头的绝对路径**。

---

## 3. 页面清单

| 页面 | URL | 用途 | 关键区块（自上而下） | 需要后端数据 |
|---|---|---|---|---|
| 首页 | `index.html` | 第一眼建立作品调性，把访客导入 7 个系列之一 | ① 极简顶栏（站名 + 作品/关于/联系）② 首屏系列门：按 `order` 展示 7 个系列封面图（取各系列 `order=1` 照片），常显系列中文名、年份、作品数，整块可点 ③ 文字系列索引：7 行画册式目录表（系列名 / 年份 / 作品数 / 地点概览），按 `year` 倒序、`order` 升序 ④ 页脚：版权与联系入口 | 否（读 `data/series.json`、`data/photos.json`，允许降级占位） |
| 系列页 | `series/<slug>.html`（7 个固定 slug） | 按系列浏览全部作品（6–24 张），触发灯箱与详情 | ① 顶栏 ② 面包屑「全部系列 / 系列中文名」③ 系列头：标题、年份、中性事实简介、作品数 ④ 自然比例照片网格（不裁切，常显序号与中性标题，不靠 hover）⑤ 上一系列 / 下一系列切换条 ⑥ 页脚联系入口 | 否（读 `data/series.json`、`data/photos.json`） |
| 单张照片详情页 | `photo/<photo-slug>.html`（103 个，`slug = id.toLowerCase()`） | 展示单张完整信息与自动提取的拍摄参数，承接授权咨询 | ① 顶栏 ② 面包屑「全部系列 / 系列中文名 / 中性编号标题」③ 大图（保留原画幅，`srcset` 自适应）④ 标题、地点、日期、说明 caption（103 张均为空串，不渲染该段）⑤ 拍摄参数 `<dl>`：机身/镜头/焦段/光圈/快门/ISO（EXIF 缺失显示「未记录」）⑥ 版权许可与「联系合作」入口 ⑦ 同系列上一张 / 下一张链接 | 否（静态 HTML 内嵌该张数据，唯一真源为 `data/photos.json`） |
| 关于 | `about.html` | 建立摄影师身份可信度，服务合作决策 | ① 顶栏 ② 一句话身份 ③ 简介与拍摄方向 ④ 器材与拍摄方式 ⑤ 版权与授权原则 ⑥ 联系入口 | 否（纯静态文案，由 `content-plan.md` 提供） |
| 联系 | `contact.html` | 完成核心转化动作 | ① 顶栏 ② 一句合作说明 ③ `mailto:` 主链接（一键唤起邮件客户端）+ 可点击复制的邮箱文本 ④ 社交链接列表（0–4 条）⑤ 回复预期说明 | 否（邮箱/社交常量来自 `js/config.js`，无表单、无后端） |
| 兜底页 | `404.html` | 处理改 slug、删照片、直接访问缺失详情页 | ① 顶栏 ② 简短提示 ③ 返回首页 / 浏览系列入口 | 否 |

> 逐页 `<title>`、`<meta description>`、H1 文案、关键词地图与结构化数据由 `content-strategist` 在 `content-plan.md` 中定稿；本卡只规定页面结构与数据契约，不代写文案。

---

## 4. 功能清单

| 功能 | 所属页面 | 优先级 | 验收标准 |
|---|---|---|---|
| 极简顶栏与当前页标记 | 全站 | P0 | 三/四项导航，当前页 `aria-current="page"`；深色底细线分隔，无圆角无阴影；窄屏 ≤720px 折叠为菜单按钮 |
| 移动端导航 | 全站 | P0 | ≤720px 显示菜单按钮；点击展开/收起，`aria-expanded` 同步；`Esc` 关闭并把焦点还给按钮；链接点击后自动收起 |
| 首页系列门 | `index.html` | P0 | 按 `series[].order` 升序渲染；每门显示封面图（或占位）、系列名、年份、作品数；标题与计数常显，不依赖 hover；整门为可聚焦链接 |
| 文字系列索引 | `index.html` | P0 | 固定 7 行，按 `year` 倒序、`order` 升序排列；每行链接到对应 `series/<slug>.html`；纯文字 1px 细线表格，零照片态时显示空态提示且不产生死链 |
| 自然比例照片网格 | `series/<slug>.html` | P0 | CSS `columns` 多列（≥900px 为 2 列，<720px 为 1 列，720–899px 为 2 列），`column-gap: 24px`，条目 `break-inside: avoid`、`margin-bottom: 24px`；`img { width:100%; height:auto; display:block; }`，**严禁 `object-fit: cover` 或固定高裁切**；序号/标题常显 |
| 系列切换条 | `series/<slug>.html` | P0 | 按 `order` 给出上一系列 / 下一系列链接；首末系列只显示存在的一侧，不输出空链接 |
| 全屏灯箱 · 打开与关闭 | `series/<slug>.html` | P0 | 点击网格照片打开全屏 overlay（底 `#0b0b0d` 不透明度 0.98）；关闭按钮常显 ≥44×44px；不自动播放、不自动轮播 |
| 全屏灯箱 · 键盘 | `series/<slug>.html` | P0 | `←` 上一张、`→` 下一张、`Esc` 关闭、`Home`/`End` 跳首末；到达边界时不越界（保持当前张） |
| 全屏灯箱 · 触屏滑动 | `series/<slug>.html` | P0 | 水平位移 >48px 且 `|dx| > |dy|` 才触发：左滑下一张、右滑上一张；不拦截纵向滚动手势 |
| 全屏灯箱 · 焦点与 ARIA | `series/<slug>.html` | P0 | `role="dialog"` + `aria-modal="true"` + `aria-label="照片查看器"`；打开后焦点移入对话框，`Tab`/`Shift+Tab` 锁定在对话框内；关闭后焦点精确回到触发缩略图；打开时 `body` 锁定滚动，其余内容 `inert`（不支持时用 `aria-hidden="true"`）；计数器与切换结果用 `aria-live="polite"` 播报 |
| 灯箱内 EXIF 与详情入口 | `series/<slug>.html` | P0 | 灯箱内直接展示标题、地点、日期、机身/镜头/焦段/光圈/快门/ISO，并给出「查看详情页」链接到 `photo/<slug>.html`，避免为看参数而退出灯箱 |
| 单张详情 EXIF 展示 | `photo/<slug>.html` | P0 | 用语义化 `<dl>` 逐项列出 6 项拍摄参数；参数缺失时显示「未记录」而非留空或省略标签；版权许可文本常显 |
| 关于页 | `about.html` | P0 | 静态结构完整，含联系入口，无占位假数据 |
| 联系页 · mailto + 社交 | `contact.html` | P0 | 主 `mailto:` 链接带预填主题；邮箱文本可复制；社交链接按 `SITE_CONFIG.socialLinks` 渲染，0 条时不渲染空容器；**无表单、无登录、无后端** |
| 返回顶部 | 全站 | P0 | 滚动超过 2 屏出现，点击平滑回到 `#top`；`prefers-reduced-motion: reduce` 时改为瞬时跳转；≥44×44px，`aria-label="返回顶部"` |
| 无图优雅占位 | 全站 | P0 | 详见第 4.3 节「无图占位行为」；103 张 JPEG 全部有非空派生路径，占位仅作为数据/图片加载失败时的降级；降级时页面仍可打开、无控制台报错、无破图图标、无死链 |
| 响应式 `srcset` + 懒加载 + 预留宽高 | 全站图片 | P0 | 每张 `<img>` 必须有 `width`/`height` 属性、`srcset`、`sizes`、`alt`；首屏首图 `loading="eager" fetchpriority="high"`，其余 `loading="lazy" decoding="async"`；灯箱图 `loading="eager"` |
| 自定义 404 兜底 | `404.html` | P1 | 提供返回首页与系列入口；GitHub Pages 自动接管不存在的路径 |
| `robots.txt` + `sitemap.xml` | 站点根 | P1 | `sitemap.xml` 列 110 个作品内容页（7 系列 + 103 照片），全部为真实存在的静态 HTML；不含 `404.html` 与任何缺失 URL |
| WebP `<picture>` 增强 | 全站图片 | P2 | 在 JPEG 契约之外增加 `<source type="image/webp" srcset>`，不改变第五节字段契约 |
| 图片缩放 / 原图下载 / 标签筛选 / 多语言 | 系列页、详情页 | P2 | 上线后迭代，首发不实现，避免首屏功能膨胀 |

> **删减理由（反功能堆砌）**：不加搜索框（7 个系列、103 张照片，首页系列门与文字索引已够用，且照片标题为中性编号、无关键词可搜）；不加前端筛选器（7 个文件夹分类本身就是分类）；不加联系表单（无后端，mailto 转化路径更短）；不加自动轮播与灯箱缩放动画（与「安静看照片」的画廊定位冲突）；不做 GPS 地图与拍摄地点聚合（严禁读取 GPS，且地点不虚构）。

### 4.1 转化路径与摩擦点削减

**最短路径（5 步、0 次表单、0 次登录）**

```
访客进入 index.html
  → ① 首屏看到系列门（常显系列名/年份/作品数，首图 eager 不白屏）
  → ② 点击系列门进入 series/<slug>.html
  → ③ 点击任一照片打开全屏灯箱（当场看大图 + EXIF，无需跳页）
  → ④ 点「查看详情页」进入 photo/<slug>.html（读完整说明与版权许可）
  → ⑤ 点「联系合作」进入 contact.html → 点 mailto 发出合作邮件
```

| 步骤 | 摩擦点 | 削减措施 |
|---|---|---|
| ① 落地首页 | 首屏大图加载慢导致跳出；系列门不点开就不知道拍什么、有几个系列 | 首张封面 `eager` + `fetchpriority="high"` + `width/height` 预留宽高防 CLS；系列名、年份、作品数在门上常显；下方文字索引一眼看全系列 |
| ② 进入系列页 | 裁切破坏构图；缩略图按顺序找不到上下文 | 自然比例不裁切；常显序号与标题；顶部面包屑可一键回首页 |
| ③ 打开灯箱 | 找不到关闭按钮；看完参数得退出重进；键盘/触屏不可用 | 关闭按钮常显 ≥44px；EXIF 条与「查看详情页」常驻灯箱；完整键盘 + 滑动 + 焦点返回契约 |
| ④ 单张详情 | 不确定能否商用、找谁谈授权 | 版权许可与「联系合作」放在参数区紧邻位置，不折叠 |
| ⑤ 联系页 | 要注册、要填多字段表单、邮箱藏得深 | 无账号无表单；`mailto:` 一键唤起 + 可复制邮箱文本；每页页脚常驻联系入口 |

### 4.2 关键交互契约（前端实现必须照此执行）

- **灯箱序列**：仅在当前系列内切换，顺序为 `photos.json` 中该系列记录按 `order` 升序排列后的数组下标；不跨系列。
- **灯箱图片**：`src = resolve(fullSrc)`，`srcset` 由该照片 `srcset` 全部候选生成，`sizes="100vw"`，`width`/`height` 取照片 `width`/`height`；切换时先更新 `alt`、标题与 EXIF 文本再更新图片，避免读屏播报旧内容。
- **焦点锁定实现**：打开时记录 `document.activeElement` 作为返回目标；将对话框设为唯一可聚焦区域，监听 `Tab` 在对话框内可聚焦元素首尾循环；关闭时移除 `body` 滚动锁与 `inert`，调用 `returnFocus.focus()`。
- **触屏判定**：`touchstart` 记录起点，`touchend` 计算 `dx`/`dy`；仅当 `Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(dy)` 时切换；`passive: true` 注册，不调用 `preventDefault()` 于纵向手势。
- **无自动行为**：不设定时器、不设轮播、不设 hover 自动展开；所有状态变化只由用户显式操作触发。
- **返回顶部**：仅出现在滚动高度 > `2 * innerHeight` 时，固定在右下角，不遮挡照片主体区域的关键信息。

### 4.3 无图占位行为（零照片可跑通全站）

1. **数据来源**：`data/series.json` 与 `data/photos.json` 缺失、为空数组 `[]`、HTTP 非 2xx 或 JSON 解析失败时，均视为「零照片态」，前端不得抛出未捕获异常，也不得显示技术错误堆栈。
2. **显式无图记录**：契约允许 `thumbSrc`、`fullSrc` 为 `""`（空字符串），表示「该记录已建、照片未上传」；此时前端**不发起图片请求**，直接渲染占位块。
3. **占位块规格**：`<div class="photo-placeholder" role="img" aria-label="照片待补充">`，比例 `3:2`，背景 `#141418`，1px 边框 `#26262c`，无圆角无阴影，居中等宽小字 `#8a8f98` 显示 `NO IMAGE` + `<slug>`；系列门占位额外显示系列标题。
4. **破图降级**：非空路径加载失败（`onerror`）时用同一占位块替换 `<img>`，只降级一次，避免错误循环。
5. **占位不进灯箱**：占位卡片不绑定灯箱打开事件，不产生空灯箱；系列页无照片时显示空态文字与「返回首页」链接。
6. **EXIF 空态**：单张详情页无照片数据时仍保留 `<dl>` 结构，各参数值显示「未记录」，页脚联系入口正常可用。

---

## 5. 接口契约（全队唯一数据契约，已冻结）

**架构结论：无后端、无数据库、无服务端接口。** 数据层由两份静态 JSON 加一份静态配置组成；联系动作走 `mailto:` 与社交外链。前端与内容/视觉成员按下表逐字段施工，**字段名、类型、必填性、顺序、错误码不允许任何单方变更**。

### 5.1 通用路径解析规则（必读，子路径兼容的核心）

- 所有 JSON 中的路径字段（`thumbSrc`、`fullSrc`、`srcset[].src`）均为**站点根相对路径、不带前导 `/`**，例如 `assets/photos/thumb/guilin/p-2024-001-800w.jpg`。
- 每个 HTML 页面在 `<html>` 上声明 `data-root`：根级页 `data-root="."`，`series/` 与 `photo/` 内页 `data-root=".."`。
- 运行时解析函数：`resolve(path) = dataRoot === "." ? "./" + path : "../" + path`；当 `path === ""` 时直接返回 `""`（触发占位，不拼接）。
- CSS 中的 `url()` 以 CSS 文件自身位置为基准解析，写 `../assets/...` 即可，与页面层级无关；**同样禁止前导 `/`**。
- 页面间链接按第 2 节 `data-root` 规则拼接，禁止硬编码仓库名。

### 5.2 `GET data/series.json` — 系列数据

返回：JSON 数组，元素为 Series 对象，按 `order` 升序存放（前端仍须自行排序兜底）。

| 字段 | 类型 | 必填 | 示例值 | 约束与说明 |
|---|---|---|---|---|
| `id` | string | 必填 | `"s-guilin"` | 全站唯一，稳定不变；`^[a-z0-9-]+$`；固定为 `"s-" + slug`；被 `photos[].seriesId` 引用 |
| `slug` | string | 必填 | `"guilin"` | 全站唯一，7 个固定值见 5.2.1；`^[a-z0-9]+(?:-[a-z0-9]+)*$`，1–40 字符；对应 `series/<slug>.html`，并与 `assets/photos/{full,thumb}/<slug>/` 目录名一致 |
| `title` | string | 必填 | `"桂林"` | 沿用 `G:\修好的` 文件夹中文原名，不改写、不编造 |
| `subtitle` | string | 选填 | `""` | 7 条一律 `""`（不编造副标题）；空字符串时不渲染该行 |
| `description` | string | 必填 | `"桂林共 14 张作品，按相机原始文件名顺序排列。"` | 中性事实陈述，仅含系列名、张数与排序依据；不编造场景、光线或拍摄故事 |
| `coverPhotoId` | string | 必填 | `"p-2024-001"` | 外键，必须匹配 `photos[].id`；固定取该系列 `order = 1` 的照片；封面图 `src`/`srcset`/`alt` 全部从该照片派生，**不重复存储** |
| `year` | number | 必填 | `2024` | 四位整数，取该系列内全部 `photos[].year > 0` 的众数，并列取最小年份；全为 0 时填 `0`（前端显示「年份未记录」）；用于文字索引与首页排序 |
| `yearRange` | string | 选填 | `""` | 该系列有效年份（忽略 0）最小值 ≠ 最大值时写 `"<min>–<max>"`，否则 `""`；非空时替代 `year` 的展示文本，但排序仍按 `year` |
| `order` | number | 必填 | `1` | 1–7 整数，全站唯一，升序决定系列门与切换条顺序，固定映射见 5.2.1 |

**派生字段（不写入 JSON，由前端计算，禁止另存以免漂移）**：`photoCount` = `photos.json` 中 `seriesId === id` 的条数（7 个系列依次为 14 / 20 / 17 / 12 / 10 / 6 / 24）；`coverAlt` = `coverPhotoId` 对应照片的 `alt`；封面 `thumbSrc` / `srcset` / `width` / `height` = 对应照片的同名字段。

### 5.2.1 7 条系列记录固定规模（冻结）

`series.json` 恰有 7 条元素，按 `order` 1–7 排列：`s-guilin / guilin / 桂林 / 14`、`s-xizang / xizang / 西藏 / 20`、`s-qinghai / qinghai / 青海 / 17`、`s-guizhou / guizhou / 贵州 / 12`、`s-xiamen / xiamen / 厦门 / 10`、`s-sunrise-sunset / sunrise-sunset / 日出日落 / 6`、`s-nian / nian / 年 / 24`。

> 系列 `year` 与 `yearRange` 由 EXIF 统计得出，属于派生值，不靠人工填写；实测原图年份跨度 2024–2026，5.3.1 给出缺失日期的确定性兜底。

### 5.3 `GET data/photos.json` — 照片数据

返回：JSON 数组，元素为 Photo 对象。

| 字段 | 类型 | 必填 | 示例值 | 约束与说明 |
|---|---|---|---|---|
| `id` | string | 必填 | `"p-2024-001"` | 全站唯一，稳定不变，删除后不复用；`^p-\d{4}-\d{3}$`；由 7.2 确定性映射生成 |
| `slug` | string | 必填 | `"p-2024-001"` | **固定等于 `id.toLowerCase()`**，全站唯一，`^[a-z0-9]+(?:-[a-z0-9]+)*$`，1–40 字符；对应 `photo/<slug>.html` |
| `seriesId` | string | 必填 | `"s-guilin"` | 外键，必须匹配 `series[].id` |
| `title` | string | 必填 | `"桂林 01"` | 中性编号式 `"<系列中文名> <两位序号>"`，序号为该系列内 `order` 零填充两位（01–24）；**不编造场景标题** |
| `location` | string | 必填 | `"桂林"` | 仅按文件夹能明确对应地点时填 `"桂林"` / `"西藏"` / `"青海"` / `"贵州"` / `"厦门"`；主题类「日出日落」「年」填 `"地点未详"`；**不虚构省市与景区名，不得留空** |
| `date` | string | 必填 | `"2024-10-18"` | ISO 8601 日期 `YYYY-MM-DD`，来自 EXIF `DateTimeOriginal`；EXIF 缺失或无效时填哨兵 `"未记录"`（前端显示「未记录」） |
| `year` | number | 必填 | `2024` | 四位整数，**`date !== "未记录"` 时必须等于 `Number(date.slice(0, 4))`；`date === "未记录"` 时必须为 `0`**（前端显示「未记录」） |
| `caption` | string | 选填 | `""` | 103 条一律 `""`（**不编造拍摄手记**）；空字符串时不渲染该段 |
| `alt` | string | 必填 | `"桂林 01 风光摄影作品"` | 中性描述 `"<系列中文名> <两位序号> 风光摄影作品"`，≥8 字；**不虚构画面内容**，禁止填相机原名、文件名、`"照片"` 等无信息文本 |
| `width` | number | 必填 | `2400` | 整数 px，`fullSrc` 对应派生图的真实宽度；显式无图占位时填 `1200` |
| `height` | number | 必填 | `1600` | 整数 px，`fullSrc` 对应派生图的真实高度；显式无图占位时填 `800` |
| `thumbSrc` | string | 必填 | `"assets/photos/thumb/guilin/p-2024-001-800w.jpg"` | 站点根相对路径，不带 `/`；`""` 表示显式无图占位，不发起请求 |
| `fullSrc` | string | 必填 | `"assets/photos/full/guilin/p-2024-001-2400w.jpg"` | 站点根相对路径，不带 `/`；灯箱与详情页默认大图；`""` 表示显式无图占位 |
| `srcset` | array&lt;SrcsetCandidate&gt; | 必填 | 见 5.4 | 至少 1 项；无图占位时为 `[]`；候选按 `width` 升序 |
| `camera` | string | 必填 | `"NIKON D850"` | 由 EXIF `Make` + `Model` 自动拼接；无记录时写 `"未记录"` |
| `lens` | string | 必填 | `"未记录"` | 由 EXIF `LensModel` 自动提取；无记录时写 `"未记录"` |
| `focalLength` | string | 必填 | `"35mm"` | 由 EXIF `FocalLength` 自动格式化为含 `mm` 字符串；无记录时写 `"未记录"` |
| `aperture` | string | 必填 | `"f/8"` | 由 EXIF `FNumber` 自动格式化为含 `f/` 字符串；无记录时写 `"未记录"` |
| `shutter` | string | 必填 | `"1/250s"` | 由 EXIF `ExposureTime` 自动格式化为含 `s` 字符串；无记录时写 `"未记录"` |
| `iso` | number | 必填 | `100` | 正整数感光度，由 EXIF `ISOSpeedRatings` 自动提取；无记录时填 `0`，前端渲染为「未记录」 |
| `license` | string | 必填 | `"All Rights Reserved"` | 枚举，仅允许 `"All Rights Reserved"` 或 `"CC BY-NC 4.0"` 两个值；103 条统一默认值，详情页原样显示 |
| `order` | number | 必填 | `1` | 1–24 整数，**同一 `seriesId` 内唯一**，升序决定网格顺序、灯箱切换顺序与标题两位序号 |

> **规模**：`photos.json` 恰有 103 条元素（7 个系列分别 14 / 20 / 17 / 12 / 10 / 6 / 24 条），与 103 个 `photo/<slug>.html` 一一对应。`DSC_0002.dng` 不生成记录、不入库。

### 5.3.1 EXIF 自动提取映射规则（冻结，字段名不增不改）

由源 JPEG 的 EXIF IFD0 / ExifIFD 自动读取，逐字段映射如下；解析失败、标签不存在或值非法时一律走「缺失兜底」列，**禁止人工补写或推测**：

| 目标字段 | EXIF 来源 | 格式化规则 | 缺失兜底 |
|---|---|---|---|
| `camera` | `Make`(271) + `Model`(272) | 各自 `strip()` 后拼接；若 `Model` 已以 `Make` 开头（忽略大小写）或 `Make` 是 `Model` 的首个词，则只取 `Model`，避免重复 | `"未记录"` |
| `lens` | `LensModel`(42036)，可选回退 `LensMake`(42035)+`LensModel` | `strip()` 后原样保留镜头型号 | `"未记录"` |
| `focalLength` | `FocalLength`(37386) | 有理数化简为十进制，最多 1 位小数、去掉尾随 `.0`，后接 `"mm"`，如 `35/1` → `"35mm"` | `"未记录"` |
| `aperture` | `FNumber`(33437) | 有理数化简，最多 1 位小数、去掉尾随 `.0`，前加 `"f/"`，如 `28/10` → `"f/2.8"` | `"未记录"` |
| `shutter` | `ExposureTime`(33434) | 有理数 `< 1` 写 `"1/<分母>s"`（如 `1/250` → `"1/250s"`）；`≥ 1` 写整数或最多 1 位小数 + `"s"`（如 `2/1` → `"2s"`） | `"未记录"` |
| `iso` | `ISOSpeedRatings`(34855)，兼容 `PhotographicSensitivity` | 取正整数 | `0` |
| `date` / `year` | `DateTimeOriginal`(36867)，回退 `DateTime`(306) | 解析 `YYYY:MM:DD HH:MM:SS` → `"YYYY-MM-DD"`；`year = Number(date.slice(0,4))` | `date = "未记录"`、`year = 0` |

**GPS 与隐私红线（硬性）**
- **严禁读取、写入或输出 GPS**：不得访问 `GPSInfoIFD`(34853) 及任何经纬度、海拔、方位、时间戳字段；不得将 GPS 写入 `data/photos.json`、任何静态 HTML、构建日志或错误信息。
- **派生图剥离全部 EXIF**：`thumb/` 与 `full/` 导出图统一以无元数据 JPEG 保存（不复制源 EXIF，含 GPS、机身序列号、内嵌缩略图）；拍摄参数只以文本形式出现在受控的 6 个字段中。
- 实测 103 张中 8 张无 `DateTimeOriginal`（5 张 `微信图片_*.jpg` + 3 张 `1797065318xxx.jpg`），这 8 条按上表兜底为 `date = "未记录"`、`year = 0`，`id` 年份段按 7.2 取 `0000`，不臆测拍摄日期。

### 5.4 `SrcsetCandidate` 对象（嵌于 `photos[].srcset`）

| 字段 | 类型 | 必填 | 示例值 | 约束与说明 |
|---|---|---|---|---|
| `src` | string | 必填 | `"assets/photos/thumb/guilin/p-2024-001-800w.jpg"` | 站点根相对路径，不带 `/`；可指向 `thumb/` 或 `full/` |
| `width` | number | 必填 | `800` | 整数 px，必须等于该文件真实宽度，用于生成 `800w` 描述符 |
| `height` | number | 必填 | `533` | 整数 px，真实高度；`width/height` 必须与该照片 `width/height` 一致（不裁切） |

**`srcset` / `sizes` 生成规则（冻结）**
- 网格 `<img>`：`src = resolve(thumbSrc)`，`srcset` 取 `srcset` 中 `width <= 1200` 的候选项，`sizes = "(max-width: 719px) 100vw, 50vw"`。
- 系列门封面 `<img>`：`src = resolve(thumbSrc)`，`srcset` 取 `width <= 1200` 的候选项，`sizes = "(max-width: 719px) 100vw, 42vw"`。
- 灯箱 / 详情页大图：`src = resolve(fullSrc)`，`srcset` 取全部候选项，`sizes = "100vw"`。
- 所有候选保持同一宽高比；`width`、`height` 属性始终填照片 `width`、`height`，CSS 设 `height: auto`。
- 本次 103 张实图每张产出 2 档候选（`thumb` 的 `800w` + `full` 的 `2000w` 或 `2400w`），按 `width` 升序写入 `srcset`；`thumbSrc` 指向 `800w`，`fullSrc` 指向大图档。

### 5.5 `js/config.js` — 站点配置契约（无后端）

以 `<script src="<data-root>/js/config.js"></script>` 同步加载，暴露 `window.SITE_CONFIG`：

| 字段 | 类型 | 必填 | 示例值 | 约束与说明 |
|---|---|---|---|---|
| `email` | string | 必填 | `"hello@example.com"` | 联系邮箱；未填入真实邮箱前联系页显示「邮箱未填写」文本且不输出无效 `mailto:` 链接 |
| `emailSubject` | string | 必填 | `"风光摄影合作咨询"` | `mailto:` 预填主题，URL 编码 |
| `socialLinks` | array&lt;{label:string, url:string}&gt; | 必填 | `[{"label":"Instagram","url":"https://instagram.com/xxx"}]` | 0–4 项，`url` 必须为 `https://` 开头的外链；0 项时不渲染该区块 |
| `copyright` | string | 必填 | `"© 2024 摄影作品集"` | 页脚版权文本 |

> 真实邮箱、社交链接与署名文案由 `content-strategist` 提供并写入 `js/config.js`；本契约只定义字段形状与降级规则，不存在未决字段。

### 5.6 接口与错误码表

| 方法 / 动作 | 路径 | 入参（字段:类型:必填） | 出参 | 错误码与前端处理 |
|---|---|---|---|---|
| GET | `data/series.json`（经 `data-root` 解析） | 无 | `Series[]`，字段见 5.2 | `200` 正常；`E-DATA-404`（非 2xx）→ 置为 `[]` 进入零照片态；`E-DATA-PARSE`（JSON 解析失败）→ 置为 `[]`；`E-DATA-SCHEMA`（非数组或必填字段缺失）→ 丢弃非法元素，剩余合法元素照常渲染 |
| GET | `data/photos.json`（经 `data-root` 解析） | 无 | `Photo[]`，字段见 5.3 | `200` 正常；`E-DATA-404` / `E-DATA-PARSE` / `E-DATA-SCHEMA` 处理同上；`E-DATA-FK`（`seriesId` 无匹配系列或 `coverPhotoId` 无匹配照片）→ 跳过孤儿记录并把缺失封面降级为占位 |
| GET | `assets/photos/**`（由 `<img>` 发起） | 无 | 图像字节流 | `E-IMG-LOAD`（404 或 `onerror`）→ 单次降级为占位块，不重试、不弹错误提示 |
| 浏览器动作 | `mailto:<email>?subject=<encoded>` | `email:string:必填`, `emailSubject:string:必填`（来自 `SITE_CONFIG`） | 无 HTTP 响应；由本机邮件客户端接管 | `E-CONTACT-EMPTY`（`email` 为空串）→ 不生成链接，显示「邮箱未填写」文本；其余发送结果不由网站校验 |
| 浏览器动作 | 社交外链（`https://`） | `label:string:必填`, `url:string:必填`（来自 `SITE_CONFIG.socialLinks`） | 无 | `E-SOCIAL-EMPTY`（数组为空）→ 不渲染区块 |
| 无 | 联系表单 / 登录 / 支付 / 任何 POST 接口 | — | — | **不存在**。全站无后端、无数据库、无服务端错误码 |

**错误码汇总（前端需逐条实现上述降级，不得出现未捕获异常）**：`E-DATA-404`、`E-DATA-PARSE`、`E-DATA-SCHEMA`、`E-DATA-FK`、`E-IMG-LOAD`、`E-CONTACT-EMPTY`、`E-SOCIAL-EMPTY`。

---

## 6. 技术栈与托管

| 项 | 选择 | 理由 |
|---|---|---|
| 框架 | **纯静态 HTML + CSS + 原生 ES6 JS，零依赖、零构建** | 全部内容是作品与拍摄参数，无登录/下单/实时数据；静态文件直接可由 GitHub Pages 提供服务，无运行时框架故障面、无打包体积、无供应链依赖；页面 `<title>`、EXIF `<dl>` 直接写在 HTML 中，搜索引擎无需执行 JS 即可读到作品信息 |
| 样式方案 | `css/tokens.css`（颜色/字阶/间距/1px 线宽 token，全站唯一样式来源）+ `css/styles.css`（布局与组件），原生 CSS 自定义属性与 `columns`/`grid`/`flex`，无预处理器 | 深色画廊只有少量 token 与有限组件，预处理器和 CSS-in-JS 带来的构建成本大于收益；`tokens.css` 让视觉成员一次定色、全站同步 |
| 字体 | 系统字体栈（中文 `-apple-system, "PingFang SC", "Noto Sans CJK SC", sans-serif`；EXIF 与序号用 `ui-monospace, SFMono-Regular, Menlo, monospace`） | 零外部字体请求，避免首屏阻塞与第三方依赖，符合极简画廊气质 |
| 数据库 | **不需要** | 103 张照片 / 7 个系列的元数据已完全可由两份静态 JSON 表达，且无用户生成内容；引入数据库会破坏零后端与零成本目标 |
| 后端 / 接口服务 | **不需要**；联系走 `mailto:` + 社交链接 | 核心转化是发一封邮件，静态 `mailto:` 已最短路径完成；表单需云函数与反垃圾，成本与维护量远超收益 |
| 托管平台 | **GitHub 仓库 + GitHub Pages**（从 `main` 分支根目录发布） | G0 已确认；与代码托管合一，改数据即推即更新，免费、无构建配置 |
| 子路径兼容策略 | 全部资源与页面链接经 `data-root` 拼相对路径；**无任何前导 `/` 绝对路径**；仓库根放 `.nojekyll` | GitHub Pages 项目站点 URL 形如 `https://<user>.github.io/<repo>/`，根相对 `/assets` 会指向域名根而 404；`.nojekyll` 防止 Jekyll 处理影响静态目录 |
| 域名与 HTTPS | 默认 `https://<user>.github.io/<repo>/`（GitHub Pages 自动签发并强制 HTTPS）；自定义域名为可选后续项，在仓库 Settings → Pages 配置 DNS 与证书，不预设 | 无需自建证书与服务器；不承诺任何收录或排名效果 |
| 本地预览方式 | 在仓库根目录执行 `python -m http.server 8000`（或 `python3 -m http.server 8000`），浏览器打开 `http://127.0.0.1:8000/` | 与 GitHub Pages 的 HTTP 语义一致，`fetch('data/*.json')` 可正常工作；**直接双击 `index.html` 走 `file://` 会被浏览器 CORS 拦截本地 JSON 读取，不作为支持的预览方式** |

---

## 7. 目录结构约定

```
E:/github/web 0.1/
├── index.html                  # 首页（data-root="."）
├── about.html                  # 关于（data-root="."）
├── contact.html                # 联系（data-root="."）
├── 404.html                    # 兜底页（data-root="."）
├── series/
│   └── <slug>.html             # 7 个系列页（data-root=".."）：guilin / xizang / qinghai / guizhou / xiamen / sunrise-sunset / nian
├── photo/
│   └── <photo-slug>.html       # 103 个照片详情页（data-root=".."），slug = id.toLowerCase()
├── css/
│   ├── tokens.css              # 全站唯一样式 token（色值/字阶/间距/线宽/断点）
│   └── styles.css              # 布局、组件、响应式、reduced-motion
├── js/
│   ├── config.js               # window.SITE_CONFIG（邮箱/社交/版权）
│   ├── data.js                 # fetch JSON、data-root 解析、校验、占位降级
│   ├── lightbox.js             # 全屏灯箱、键盘/触屏/焦点锁定与返回
│   └── nav.js                  # 移动端导航、返回顶部、当前页高亮
├── data/
│   ├── series.json             # 系列数据（5.2 契约）
│   └── photos.json             # 照片数据（5.3 契约），全站唯一数据真源
├── assets/
│   └── photos/
│       ├── full/<series-slug>/ # 灯箱图 / 详情页大图
│       └── thumb/<series-slug>/# 网格图 / 系列门封面
├── docs/
│   └── site-spec.md            # 本规格卡（唯一施工依据）
├── robots.txt                  # P1
├── sitemap.xml                 # P1
└── .nojekyll                   # 关闭 Jekyll 处理，保证静态目录原样发布
```

**数据同步规则**：`data/photos.json` 是 103 条照片元数据唯一真源；每个 `photo/<photo-slug>.html` 是对应记录的静态 HTML 呈现，写入时必须与 JSON 中的 `title`、`location`、`date`、`caption`、`alt`、`width`、`height`、`srcset`、`thumbSrc`、`fullSrc`、6 项 EXIF、`license` 完全一致。7 个 `series/<slug>.html` 由 `series.json` + `photos.json` 按 `series[].order` 与 `photos[].order` 驱动生成/维护。`series/` 与 `photo/` 目录不得残留占位期旧页面（当前占位期有 4 个系列页与 3 个照片页，须在实图上线前清理或替换），不输出指向不存在文件的链接。

### 7.1 `assets/photos/` 文件命名规范（用户放图直接照此执行）

**目录与文件名模板**

```
assets/photos/thumb/<series-slug>/<photo-id>-<width>w.jpg
assets/photos/full/<series-slug>/<photo-id>-<width>w.jpg
```

| 段 | 规则 | 示例 |
|---|---|---|
| `<series-slug>` | 与 `series[].slug` 完全一致，7 个固定值：`guilin` / `xizang` / `qinghai` / `guizhou` / `xiamen` / `sunrise-sunset` / `nian` | `guilin` |
| `<photo-id>` | `p-<YYYY>-<NNN>`，`YYYY` 为 EXIF 拍摄年份的四位数字（EXIF 缺失时为 `0000`），`NNN` 为三位零填充序号；全站唯一、删除后不复用 | `p-2024-001` |
| `<width>w` | **该文件的真实像素宽度**（必须等于 `srcset[].width` 与文件名数字，供 `w` 描述符使用） | `800w`、`2400w` |
| 扩展名 | 一律 `.jpg`（baseline progressive JPEG，sRGB，**剥离全部 EXIF/GPS**） | `.jpg` |

**双规格建议尺寸与体积预算（按 103 张实图重算）**

| 规格 | 目录 | 本次实际产出 | 长边上限 | JPEG 质量 | 单文件体积上限 | 用途 |
|---|---|---|---|---|---|---|
| 缩略图 / 网格图 | `thumb/` | 每张 1 档 `800w` | 2400 px（竖幅 `800w` 等比长边可超 1200 px，按硬上限控制） | 78–82 | ≤ 120 KB | 首页 7 个系列门封面、7 个系列页网格 |
| 灯箱图 / 详情大图 | `full/` | 每张 1 档：横幅 `2400w`、竖幅 `2000w`（保证长边 ≤2400 px） | 2400 px | 82–86 | ≤ 480 KB | 全屏灯箱、103 个照片详情页 |

**硬性规则**
1. **不裁切、不改画幅**：按原片比例等比缩放导出；`width`/`height` 如实写回 `photos.json` 并同步到对应 `photo/<slug>.html`。
2. **命名全小写 ASCII**：禁止中文、空格、下划线、括号；源文件夹中文名仅映射到固定 `<series-slug>`，原始相机文件名不进入仓库。
3. **不加水印、不加边框、不做锐化过度**，派生图剥离全部 EXIF（含 GPS、序列号、内嵌缩略图）。
4. **仅派生图入库**：`G:\修好的` 中 103 张 JPEG 原图共 971 MB 与 `贵州/DSC_0002.dng` **一律不进仓库**；仓库只存 `assets/photos/{thumb,full}/` 下的 206 个派生 JPEG（每张照片 2 档）。源目录只作为只读生成输入。
5. **总体积预算**：206 个派生 JPEG 合计 50–60 MB（上限 65 MB）；单张两档合计 ≤ 600 KB；仓库总体积（含 114 个 HTML、JSON、CSS、JS、文档）≤ 75 MB。

### 7.2 相机原名 → `photo-id` 确定性映射与排序规则

源文件名混杂 `DSC_xxxx.jpg`、`DSC_xxxx-已增强-SR/NR.jpg`、`DSC_xxxx_1.jpg`、`DSC_0613-2.jpg`、`未标题-1.jpg`、`未标题-1_1.jpg`、`未标题-1_2.jpg`、`微信图片_*.jpg`、`1797065318xxx.jpg`、`DSC_3112.JPG` 等。**禁止人工挑图或凭印象编号**，按以下纯确定性流水线生成：

1. **筛选**：仅取 7 个分类文件夹内扩展名不区分大小写匹配 `.jpg` / `.jpeg` 的文件，共 103 个；排除 `.dng`（`贵州/DSC_0002.dng`）。
2. **系列归属**：按所在文件夹中文名映射到 5.2.1 的固定 `slug`，不跨文件夹移动、不按内容重分类。
3. **系列内排序**：以完整文件名的 `filename.lower()` 字符串按 Unicode 码点升序排序（同小写名时以原始 `filename` 升序打破平局），得到该系列 1..N 的 `order`。**不按 EXIF 拍摄时间排序**，避免设备时钟异常导致顺序漂移；`.JPG` 与 `.jpg` 统一按小写比较。
4. **标题与序号**：`title = "<系列中文名> " + f"{order:02d}"`（如 `桂林 01`…`桂林 14`、`年 24`）；`alt = title + " 风光摄影作品"`；`caption = ""`。
5. **`photo-id` 年份段**：取 EXIF `DateTimeOriginal`（回退 `DateTime`）的 4 位年份；EXIF 无日期的 8 张统一取 `0000`。
6. **`photo-id` 序号段**：在同一年份段内，将该年份全部照片按「系列 `order` 升序 → 系列内 `order` 升序」排序后依次赋予 `001`、`002`…（三位零填充）；因此 `p-2024-001` 等在同一年内全站唯一，且与文件路径一一对应。
7. **`slug` 与路径**：`slug = id.toLowerCase()`，详情页 `photo/<slug>.html`；派生图路径 `assets/photos/{thumb,full}/<series-slug>/<photo-id>-<width>w.jpg`。
8. **封面**：每个系列 `coverPhotoId` 固定取该系列 `order = 1` 的照片 `id`。

> 唯一性校验：103 个 `id`、103 个 `slug`、103 个 `photo/<slug>.html` 路径、206 个派生图路径必须各自无重复；任一重复即视为构建失败，不得上线。

### 7.3 超大图异常处理决策（`贵州/未标题-1_2.jpg`）

实测该文件约 84.5 MB、285,202,720 像素，超过 Pillow 默认 `MAX_IMAGE_PIXELS = 178,956,970`，直接 `Image.open().load()` 会抛 `DecompressionBombError`。

**裁定：放宽上限并限制内存生成派生，不跳过该文件**（以保证 103 张全部收录）。执行约束：
1. 仅对该白名单文件把 Pillow `Image.MAX_IMAGE_PIXELS` 放宽至 `400_000_000`（其余文件保持默认上限，不放宽）；禁止 `LOAD_TRUNCATED_IMAGES = True`。
2. 解码前先调用 `im.draft("RGB", (2400, 2400))` 利用 JPEG DCT 分级降采样，再 `im.thumbnail((2400, 2400), Image.Resampling.LANCZOS)` 生成 `full` 档、由 `full` 档等比缩出 `800w` 的 `thumb` 档；**严禁在内存中展开完整 285 MP 的 RGB 缓冲区**。
3. 在独立子进程中处理并设超时 120 s、峰值内存上限约 1.5 GB；输出后校验长边 ≤2400 px、宽高比与原图一致、文件体积 ≤480 KB、且无 EXIF/GPS。
4. **若守卫失败（OOM / 超时 / 解码错误）**：不静默丢弃，也不阻塞其余 102 张；该条照片记录保留在 `photos.json`，`thumbSrc = ""`、`fullSrc = ""`、`srcset = []`，按第 4.3 节降级为占位，并将失败原因显式上报 team-lead 记录为已知风险；此时 103 条数据与 103 个详情页仍完整，站内零死链、零破图。

### 7.4 放图与更新操作步骤

1. 以 `G:\修好的` 为只读输入，按 7.2 流水线生成 7 条 `series.json` 与 103 条 `photos.json`，按 5.3.1 抽取 EXIF（严禁读取 GPS）。
2. 按 7.1 与 7.3 生成 206 个无 EXIF 派生 JPEG 到 `assets/photos/{thumb,full}/<series-slug>/`。
3. 生成 7 个 `series/<slug>.html` 与 103 个 `photo/<slug>.html`，逐字段与两份 JSON 对齐；清理占位期旧页面。
4. 本地 `python -m http.server 8000` 核对 114 个 HTML 全 200、零死链、零破图，再推 GitHub 触发 Pages 更新。

---

## 8. 性能与可访问性验收目标

### 8.1 性能目标

| 指标 | 目标 | 达成手段 |
|---|---|---|
| LCP（首页，4G 模拟） | ≤ 2.5 s | 首张系列门封面 `eager` + `fetchpriority="high"`，其余 `lazy`；无外部字体/脚本 |
| CLS | ≤ 0.1 | 所有 `<img>` 写 `width`/`height` 属性 + CSS `height: auto`；占位块固定 `3:2` |
| INP | ≤ 200 ms | 零框架、无重排布局计算，灯箱切换只改 DOM 属性 |
| 首页首屏传输量 | ≤ 500 KB（HTML+CSS+JS+首张封面） | 零依赖，7 张系列门封面仅首张 `eager`（`800w` ≤120 KB），其余 `lazy`；首页全量 7 封面 ≤ 840 KB |
| 单页首屏图片总量 | ≤ 1.2 MB；单页全量图片（含懒加载）≤ 3.2 MB | 最大系列「年」24 张 × `800w` ≤120 KB ≈ 2.9 MB，`srcset` + `sizes` + 懒加载把首屏控制在 6–8 张；单张详情页仅 1 张大图 ≤ 480 KB |
| 仓库总体积 | ≤ 75 MB（206 个派生 JPEG 50–60 MB，上限 65 MB） | 仅派生图入库，971 MB 原图与 DNG 不入库；单张两档合计 ≤ 600 KB |
| 外部请求数 | 0（除用户点击的社交外链与 `mailto:`） | 无 CDN、无统计脚本、无远程字体 |
| 完整性验收（114 页） | 本地 HTTP `python -m http.server 8000` 下 114 个静态 HTML 全 200；零死链、零破图、零未捕获 JS 错误；`sitemap.xml` 110 个 URL 全 200；全部资源与链接在 GitHub Pages 仓库子路径下可解析（无前导 `/`） | 上线前逐页链接与资源核查；`data-root` 相对路径策略 |
| Lighthouse 移动端参考 | Performance ≥ 90 / SEO ≥ 95 | 上列各项综合；为验收目标，非排名承诺 |

### 8.2 可访问性目标

| 项 | 目标 |
|---|---|
| 对比度 | `#f2f2f2` / `#0b0b0d` ≈ 18:1，`#8a8f98` / `#0b0b0d` ≈ 6.2:1，正文与参数均满足 WCAG AA ≥ 4.5:1；`#26262c` 1px 细线仅作装饰，不单独承载信息 |
| 图片替代文本 | 100% `<img>` 有非空描述性 `alt`；占位块用 `role="img"` + `aria-label="照片待补充"` |
| 键盘可达 | 全部交互元素可 Tab 到达，首屏首个可聚焦元素为「跳到主要内容」skip link；焦点环 `2px solid #f2f2f2`、`outline-offset: 2px` |
| 灯箱 | `role="dialog"`、`aria-modal="true"`、焦点锁定、`Esc` 关闭、焦点精确返回触发元素、`aria-live="polite"` 播报切换 |
| 触屏目标尺寸 | 所有按钮/链接点击区 ≥ 44×44 CSS px |
| 语义结构 | `lang="zh-CN"`、每页唯一 H1、`<header>`/`<nav>`/`<main>`/`<footer>` 地标、EXIF 用 `<dl>`、面包屑用 `<nav aria-label="面包屑">` |
| 动效减弱 | `@media (prefers-reduced-motion: reduce)` 关闭过渡与平滑滚动 |
| 参考分值 | Lighthouse Accessibility ≥ 95（验收目标） |

---

## 范围建议（砍到哪层能上线）

- **首发必做（P0，不可砍）**：114 个静态 HTML（7 系列 + 103 照片详情 + index/about/contact/404）、7 个系列门与文字索引、自然比例网格、全屏灯箱（键盘/触屏/焦点/ARIA/EXIF）、103 页 EXIF 与版权、关于、联系（mailto + 社交）、移动端导航、返回顶部、无图降级占位、`srcset` + 懒加载 + 预留宽高、`data-root` 相对路径、EXIF 自动提取且严禁 GPS、206 个无 EXIF 派生图。
- **首发可做（P1，时间紧可整层砍掉不影响上线）**：`robots.txt`、`sitemap.xml`（110 个作品内容页）、`404.html` 样式精修。
- **上线后迭代（P2）**：WebP `<picture>`、图片缩放/原图下载、标签筛选、多语言、统计。
- **预算或时间不足时**：直接砍掉 P1 与 P2，仅交付 P0 即可完成「浏览作品 → 看拍摄参数 → 发邮件」完整转化路径并上线；P1 仅影响收录辅助，P2 不影响任何核心动作。

## 最大风险（一句话）

**`贵州/未标题-1_2.jpg`（285 MP / 84.5 MB）的超大图内存受限派生与 103 张照片在 `photos.json`、103 个静态详情页、206 个派生图三处的数据同步，一旦内存守卫失败或任一处路径/字段漂移，就会出现缺图、占位或大面积 404，必须由 7.3 处理决策与 114 页全量链接检查守住。**

## 需要用户拍板的 1–3 个决策

1. **默认版权许可**：`photos[].license` 在 103 条记录中统一取 `"All Rights Reserved"`（保守，授权需单独邮件洽谈）还是 `"CC BY-NC 4.0"`（允许非商用署名转载）？规格卡已按两者枚举冻结，只需用户选定默认值。
2. **联系邮箱与社交渠道**：`js/config.js` 中 `email`、`emailSubject`、`socialLinks` 的真实取值（决定联系页能否真正完成 `mailto:` 转化）。
3. **超大图降级是否接受**：若 `贵州/未标题-1_2.jpg` 在内存/超时守卫下仍无法派生，是否接受该条保留占位（103 条数据与 103 个详情页仍完整、零死链）并在交付报告列为已知风险？
