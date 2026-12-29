# 上线前检查表（Starglow 改版定稿）· 113 页全量实测

> 产出：`deploy-seo-engineer`（初版）+ 主理人 2026-12-29 终检校准｜依据：`docs/site-spec.md`、`docs/content-plan.md`、`docs/design-spec-starglow.md`。
> **站点身份与域名**：署名「惊蛰 / JINGZHE」，页脚版权「© 2026 惊蛰 · All Rights Reserved」，页脚联系邮箱 `2410199152@qq.com`（全站唯一联系入口，已彻底删除 `contact.html`），正式域名 **`https://aricelliot.github.io/photo-portfolio`**（仓库 `aricelliot/photo-portfolio`）。
> **路线**：2026-12-26 首发上线 → 2026-12-29 按 `mzylxh/starglow-photography` 全面改版（5 套 AA 校正随机配色、衬线大标题、全屏 hero/分类封面、12 栏错落网格、全套动效、双入口导航），已推送 `main`（`e7d7835`）并线上验证生效。
> **复跑命令**（仓库根，先起本地 HTTP 服务）：
> ```bash
> python -m http.server 8000
> python scripts/audit.py --base http://127.0.0.1:8000
> BASE_URL=http://127.0.0.1:8000 node scripts/browser-check.mjs --all
> python scripts/set-domain.py --check
> ```

## 汇总

| 来源 | PASS | FAIL | N-A | 说明 |
|---|---|---|---|---|
| `python scripts/audit.py`（校准后，含本地 HTTP） | **41** | **0** | **3** | N-A 3 项为选填/未记录统计（社交链接 0 条、caption 选填、EXIF 源缺失统计） |
| `node scripts/browser-check.mjs --all`（校准后，339 次渲染 + 交互 + 无障碍） | **全部 PASS** | **0** | **1** | 仅「跨浏览器」N-A（本机仅 Edge headless） |
| 冷缓存 CLS 专项（index / series/nian / photo 详情 @1440、@375） | **PASS** | — | — | 6 组 CLS 全部 = 0；LCP 48–68 ms（本地无节流） |
| `python scripts/set-domain.py --check` | **PASS** | — | — | 115 文件扫描：`example.org` 残留 0、canonical 不一致 0、sitemap/robots 基址一致 |

## A. 交付完整性与路由 / 链接

| # | 检查项 | 结论 | 实测证据 |
|---|---|---|---|
| A1 | 本地 HTTP 全量 200 | **PASS** | 351/351 个文件返回 200（113 HTML + 206 派生图 + 1 OG + CSS/JS/JSON/静态资源），异常 0 |
| A2 | 站内相对链接零前导 `/` 零死链 | **PASS** | 扫描 3365 条站内引用：前导 `/` = 0、死链 = 0、越界 `..` = 0；JSON 路径 412 条命中 0 缺失 |
| A3 | 页面规模与导航契约 | **PASS** | 113 个静态 HTML：index/about/404 + 7 系列页 + 103 详情页；**0 个 `contact.html` 链接**（全站 113 页 + JS + sitemap/robots 检索） |
| A4 | `DETAIL_SLUGS` 白名单 | **PASS** | 103 = `photo/*.html` 103，差异 0 |
| A5 | `data-root` 与 `lang` | **PASS** | 113 页 `lang="zh-CN"`、根级 `data-root="."`、series/photo 内 `data-root=".."` 全通过；WebSite/Organization 名称均为「惊蛰」 |
| A6 | 零外部资源请求 | **PASS** | 资源加载类外部引用 0；无外部字体/`@font-face`（衬线走系统字体栈） |
| A7 | 404 兜底 | **PASS** | `404.html` 含 H1「页面未找到」与返回首页/浏览系列入口；线上不存在路径返回 404 页 |

## B. SEO 与技术项

| # | 检查项 | 结论 | 实测证据 |
|---|---|---|---|
| B1 | title / description / H1 唯一 | **PASS** | 各 113/113 唯一，重复 0 |
| B2 | canonical 齐全且逐页精确 | **PASS** | 缺失 0/113；每页 canonical = `https://aricelliot.github.io/photo-portfolio/<相对路径>`，不一致 0 |
| B3 | og:url / og:image 齐全一致 | **PASS** | 缺失 0/113；og:image = `.../assets/og/og-default.jpg`（1200×630，115 KB） |
| B4 | JSON-LD 合法且全绝对 URL | **PASS** | 113 块全部 json 解析通过，相对 URL = 0；已删 ContactPage，保留 WebSite/Organization/BreadcrumbList/VisualArtwork |
| B5 | sitemap.xml = 110 作品内容页 | **PASS** | 7 系列 + 103 详情 = 110，不含 404/index/about；robots.txt `Sitemap` 基址一致 |
| B6 | 域名一致性 | **PASS** | 全站 `example.org` 0 处，canonical/og/JSON-LD/sitemap/robots 均为正式域名 |

## C. 数据与图片资产（改版期间零变更）

| # | 检查项 | 结论 | 实测证据 |
|---|---|---|---|
| C1 | 7 系列 / 103 照片 / 外键 | **PASS** | series.json 7 条、photos.json 103 条；id/slug 去重 103；coverPhotoId=每系列 order 1；license 全 `All Rights Reserved` |
| C2 | 派生图 206 张 + 命名/尺寸/体积 | **PASS** | thumb 103 + full 103，命名 `p-YYYY-NNN-<width>w.jpg` 全匹配，引用 0 缺失 0 孤儿；总量 41.43 MB（上限 65 MB）；单张最大两档 594.5 KB |
| C3 | EXIF 与隐私 | **PASS** | 6 项参数 + 日期 + 地点由 JPEG 自动提取，缺失「未记录」/ iso=0；派生图零 EXIF 段、零 GPS；NUL/控制字符 0（photos.json 与 113 HTML） |
| C4 | 原画幅保护 | **PASS** | 系列页网格与 103 详情主图 `width:100%;height:auto` 不裁切；仅首页 hero 与 7 组分类封面（展示层）允许 cover + scrim + 压字 |
| C5 | 首页与单页预算 | **PASS** | 首页首屏约 337 KB（HTML 45.7 KB + CSS/JS/JSON + 首张封面 116.7 KB）；最大系列 nian 全量缩略图 1471.6 KB（lazy）；仓库 358 文件 43.25 MB |

## D. Starglow 改版专项（交互 · 视觉 · 无障碍）

| # | 检查项 | 结论 | 实测证据 |
|---|---|---|---|
| D1 | 5 套配色 AA 对比度 | **PASS** | 从 `css/main.css` 解析 5 套 token 逐套验算 10 组组合：P0 最低 5.23 / P1 5.50 / P2 5.24 / P3 5.33 / P4 5.33:1，全局最差 5.23:1 ≥ 4.5；封面 `#f4f1e8`/scrim 合成底 11.70:1 |
| D2 | 随机配色切换与记忆 | **PASS** | 连点 5 次序列 `1→2→3→2→0` 无相邻重复；`localStorage["jz-palette"]` 与 `data-palette` 一致（persisted=true）；`aria-live` 播报「已切换配色：深墨蓝（1 / 5）」；圆点按钮 44×44 |
| D3 | 顶栏双入口与 7 系列子菜单 | **PASS** | `Photographs` 点击展开（375px：`aria-expanded=true`、`navVisible=true`、7 个链接）；Esc 关闭（`aria-expanded=false`）且焦点归还链接；首页 `.cat-cover` 7 个；IntersectionObserver 滚动高亮已实现 |
| D4 | 全屏灯箱契约 | **PASS** | role=dialog / aria-modal=true / aria-label=照片查看器；01/24「年 01」；6 行 EXIF；详情链接 `../photo/p-2026-048.html`；→ 02/24、End 24/24 不回绕、Home 01/24；焦点锁定 Tab 循环；Esc 后 hidden=true、焦点精确归还触发图；body 锁滚动释放 |
| D5 | 触屏滑动 | **PASS** | 375px 左滑 01→02、右滑 02→01；Esc 关闭后焦点归还 |
| D6 | 页脚邮箱联系入口 | **PASS** | `mailto:2410199152@qq.com?subject=摄影作品合作咨询` 1 条 + `.copy-email` 复制按钮；版权行「© 2026 惊蛰 · All Rights Reserved」；`contact.html` 链接 0 |
| D7 | 全量渲染回归 | **PASS** | 113 页 × 1440/768/375 = **339 次渲染**：consoleErrors 0 / exceptions 0 / failedRequests 0 / brokenImgs 0 / overflow 0 / h1Violations 0 / landmarkViolations 0 / cardCountViolations 0；累计加载图片 399、照片卡 435、分类封面 42 |
| D8 | 冷加载 CLS / LCP | **PASS** | index / series/nian / photo/p-2026-001 @1440、@375 六组 CLS 均 0，LCP 48–68 ms（本地无节流） |
| D9 | 触控目标 ≥44×44 | **PASS** | index / series/nian / photo / about / 404 × 1440、375 共 10 组 `smallCount=0`，最小 44×44 |
| D10 | 无障碍降级 | **PASS** | `prefers-reduced-motion` 关闭 preloader/光标/视差/拆行位移；skip link 存在；`data-split`、`reveal`、`data-parallax`、自定义光标仅 `pointer:fine` |
| D11 | 跨浏览器 | **N-A** | 本机仅 Edge headless；Safari / Firefox 建议上线后手工抽查 |

## E. 真实信息与部署

| # | 检查项 | 结论 | 实测证据 |
|---|---|---|---|
| E1 | 联系邮箱 | **PASS** | `js/config.js` email=`2410199152@qq.com`；页脚 mailto 实测一致 |
| E2 | 署名与版权许可 | **PASS** | copyright=`© 2026 惊蛰`；全站「山间记」残留 0；103 张 license=`All Rights Reserved`；about 无「尚未提供」占位 |
| E3 | 关于页真实身份 | **PASS** | about.html 为真实署名文案，无虚构城市/器材 |
| E4 | 正式域名 | **PASS** | `https://aricelliot.github.io/photo-portfolio`；`set-domain.py --check` PASS |
| E5 | 部署上线状态 | **PASS** | 仓库 `aricelliot/photo-portfolio` 公开，`main` 已推送（改版提交 `e7d7835`）；GitHub Pages `main/(root)` 已开启；线上探测首页含 `Photographs`/`preloader` 且 `contact.html` 引用 0 |
| E6 | 线上可达性 | **PASS** | 线上抽检 `/`、`series/guilin.html`、`series/nian.html`、`photo/p-2026-001.html`、`about.html`、`js/nav.js`、`css/main.css`、`sitemap.xml` 返回 200；sitemap 110 条全部正式域名 |

## F. 判定

**全部上线前检查通过（41 PASS / 0 FAIL / 3 N-A + 339 次渲染零异常 + 线上生效）**；唯 N-A 为跨浏览器手工抽查与选填项（社交链接、拍摄手记）。后续改版或加片后，按「复跑命令」重新过一遍即可。
