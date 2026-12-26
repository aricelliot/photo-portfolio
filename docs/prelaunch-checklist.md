# 上线前检查表（最终定稿）· 114 页全量实测

> 产出：`deploy-seo-engineer`（郝收录）｜依据：`docs/site-spec.md`（修订后 114 页口径）、`docs/content-plan.md`、`docs/design-spec.md`。
> **站点身份与域名**：署名「惊蛰 / JINGZHE」，页脚版权「© 2026 惊蛰」，联系邮箱 `2410199152@qq.com`，默认许可 `All Rights Reserved`（103 张全部）；正式域名 **`https://aricelliot.github.io/photo-portfolio`**（GitHub 用户名 `aricelliot` / 仓库 `photo-portfolio`，GitHub Pages 项目子路径）。
> **测量基线**：`E:/github/web 0.1`（本地完成域名替换与全部终检；**尚未推送远程、尚未真正部署上线**）。
> **复跑命令**（仓库根，先起本地 HTTP 服务）：
> ```bash
> python -m http.server 8000              # 终端 A
> python scripts/audit.py                 # 静态/HTTP/2652 链接/SEO/数据/图片/性能预算
> node scripts/browser-check.mjs --all    # Edge headless × 3 档视口 × 114 页 = 342 次渲染
> python scripts/set-domain.py --check    # 域名一致性校验（当前 PASS）
> ```

---

## 汇总

| 来源 | PASS | FAIL | N-A | 说明 |
|---|---|---|---|---|
| `python scripts/audit.py`（含本地 HTTP） | **41** | **0** | **3** | 0 FAIL；N-A 3 项均为选填/未记录信息（社交链接 0 条、拍摄手记选填、EXIF 源缺失统计） |
| `node scripts/browser-check.mjs --all`（342 次渲染 + 交互 + 无障碍） | **全部 PASS** | **0** | **1** | 仅「跨浏览器」N-A（本机仅 Edge，无 Firefox/Safari） |
| 冷缓存 CLS 专项（全新 Edge profile × 6 组页面/视口） | **PASS** | — | — | index / series/nian / photo 详情页 @1440、@375 共 6 组 CLS 全部 = 0 |
| `python scripts/set-domain.py`（正式域名替换 + `--check`） | **PASS** | — | — | 替换 116 个文件，`--check`：残留 `example.org` = 0、缺 canonical/og:url = 0、统一基址 `https://aricelliot.github.io/photo-portfolio`、`CHECK: PASS` |

---

## A. 交付完整性与路由 / 链接（实测）

| # | 检查项 | 结论 | 实测命令与证据 |
|---|---|---|---|
| A1 | 本地 HTTP 全量 200 | **PASS** | `python scripts/audit.py`：**357/357** 文件返回 200（含 114 个 HTML、207 张 JPEG、CSS/JS/JSON、sitemap.xml、robots.txt、.nojekyll、scripts、docs 等；不含 `.git`/`.workbuddy`/`__pycache__`/本地备份），异常 0 |
| A2 | 不存在路径返回 404 | **PASS** | `GET /__no_such_page__.html -> HTTP 404`；`404.html` 含 H1「页面未找到」与「返回首页」「浏览系列」入口（线上 GitHub Pages 返回自定义 404 待部署后实测） |
| A3 | 站内相对链接零前导 `/` | **PASS** | 扫描 **2652** 条站内引用，前导 `/` = **0**；越出站点根 `..` = **0**（页面间链接均为 `./` 或 `../`，兼容 `/photo-portfolio/` 子路径） |
| A4 | 零死链 | **PASS** | 2652 条引用全部命中真实文件，死链 **0**；CSS `url()` = 0 条；JSON 非空路径 412 条，前导 `/` = 0、缺失 = 0 |
| A5 | `DETAIL_SLUGS` 白名单与详情页一一对应 | **PASS** | `js/render.js` 白名单 **103** 个 slug = `photo/*.html` 103 个文件名，差异 0 |
| A6 | `data-root` 相对路径策略（子路径部署） | **PASS** | 114 页逐页核对：根级页 `data-root="."`、`series/` 与 `photo/` 内页 `data-root=".."`，`lang="zh-CN"` 全通过；浏览器 342 次渲染 0 失败请求（在根路径伺服下；子路径由相对链接机制保证，见 deploy-guide §3） |
| A7 | 零外部资源请求 | **PASS** | 资源加载类引用外部计数 **0**（canonical/og/JSON-LD 现指向 `aricelliot.github.io` 的元数据不计入子资源请求；`<a>` 外链不计入） |

---

## B. SEO 技术项（实测）

| # | 检查项 | 结论 | 实测命令与证据 |
|---|---|---|---|
| B1 | 每页 title / description 唯一且非空 | **PASS** | `audit.py`：title 唯一 **114/114**、description 唯一 **114/114**，重复 0；全站「山间记」/「SHAN JIAN JI」残留 **0**（已替换为「惊蛰」/「JINGZHE」） |
| B2 | 每页唯一 H1 | **PASS** | 唯一 H1 **114/114**，重复 0；浏览器 342 次渲染 `h1Violations=0` |
| B3 | canonical 齐全且指向本页正确子路径 | **PASS** | 缺失 **0/114**；114 页逐页比对 `canonical == https://aricelliot.github.io/photo-portfolio/<页面相对路径>`，不一致 **0**，无双斜杠 |
| B4 | og:url / og:image / twitter:card 齐全且正确 | **PASS** | og:url 缺失 0、与 canonical 不一致 0；og:image 114/114 为 `https://aricelliot.github.io/photo-portfolio/assets/og/og-default.jpg`；`twitter:card=summary_large_image` 全站 |
| B5 | JSON-LD 语法合法 | **PASS** | 114 个 `application/ld+json` 块（每页 1 个），`json.loads` 失败 **0**；WebSite/Organization `name` 均为「惊蛰」 |
| B6 | JSON-LD 全部绝对 URL 且含子路径 | **PASS** | 递归检查 `url` / `item` / `image` / `@id`：相对 URL **0**，不在 `https://aricelliot.github.io/photo-portfolio/` 下的节点 **0** |
| B7 | `sitemap.xml` = 110 个作品内容页 | **PASS** | 110 条 `<loc>`（去重 110）全部位于 `https://aricelliot.github.io/photo-portfolio/` 下（如 `.../series/guilin.html`），与 7 系列 + 103 详情页一一对应，差集 0；不含 404/index/about/contact |
| B8 | `robots.txt` 与 sitemap 基址一致 | **PASS** | `Sitemap: https://aricelliot.github.io/photo-portfolio/sitemap.xml`（带项目子路径）；`Allow: /` |
| B9 | 部署域名已确定（非占位） | **PASS** | `audit.py`：`sitemap 基址=https://aricelliot.github.io/photo-portfolio/（host=['aricelliot.github.io']）（非 example.org 占位）`；`set-domain.py --check` → **CHECK: PASS** |
| B10 | 分享图 `og:image` 文件规格 | **PASS** | `assets/og/og-default.jpg` = 1200×630、115.1 KB（≥1200×630，16:9） |

---

## C. 数据与图片（实测）

| # | 检查项 | 结论 | 实测命令与证据 |
|---|---|---|---|
| C1 | 数据规模与唯一性 | **PASS** | `series.json` 7 条、`photos.json` 103 条；id/slug 去重各 103；外键 103/103 命中；`coverPhotoId` 均为该系列 `order=1` 照片；每系列 `order` 为 1..N |
| C2 | 字段合法性 | **PASS** | `slug == id.toLowerCase()` 且匹配 `p-YYYY-NNN` 103/103；`year` 与 `date` 年份一致（`p-0000-001` 为规格哨兵 `year=0` / `date="未记录"`）；`license` 全部 `All Rights Reserved`；`alt` 均 ≥8 字 |
| C3 | 派生图数量与一一对应 | **PASS** | thumb 103 + full 103 = **206**；引用未命中 0、孤儿文件 0；全站图片含 og 共 207 JPEG（41.54 MB） |
| C4 | 照片命名 / 真实宽高 / 长边 / 比例 | **PASS** | 206 文件命名 `<width>` = 实测像素宽；`full` 宽高 = JSON `width/height`；`srcset` 宽高一致；长边最大 2400；比例相对误差 ≤1.5%；派生图携带 EXIF 段 = **0** |
| C5 | 单张体积上限 | **PASS** | thumb ≤120 KB、full ≤480 KB、单张两档 ≤600 KB：超限 **0**；最大 full 478.9 KB、最大两档合计 **594.5 KB** |
| C6 | 206 派生 JPEG 总量 | **PASS** | **41.43 MB**（< 65 MB 上限）；低于 50–60 MB 预期区间原因：16 张原图自身宽度不足 2400/2000 未上采样（合规） |
| C7 | 仓库总体积 | **PASS** | 站点文件（含 README/docs/scripts 等、不含本地工具目录）357 个文件合计 **42.87 MB** ≤ 75 MB |
| C8 | 数据与 HTML 无控制字符（NUL） | **PASS** | `photos.json` 含控制字符字段 = **0**，114 个 HTML 含 NUL 字节 = **0/114** |

---

## D. 域名替换与可逆性实测

| # | 检查项 | 结论 | 实测命令与证据 |
|---|---|---|---|
| D1 | `--dry-run` 替换范围 | **PASS** | `python scripts/set-domain.py --dry-run https://aricelliot.github.io/photo-portfolio` → 扫描 **116** 个文件（`sitemap.xml` + `robots.txt` + 114 HTML）、将修改 116 个、`[dry-run] 未写入任何文件` |
| D2 | 正式域名应用与 `--check` | **PASS** | 执行 `python scripts/set-domain.py https://aricelliot.github.io/photo-portfolio` → `--check`：`残留 example.org=0；缺 canonical/og:url=0；统一基址=https://aricelliot.github.io/photo-portfolio，robots Sitemap=['https://aricelliot.github.io/photo-portfolio/sitemap.xml']，canonical 不一致=0，sitemap 前缀异常=0，CHECK: PASS` |
| D3 | 子路径与双斜杠抽样核验 | **PASS** | `index.html` canonical/og:url = `https://aricelliot.github.io/photo-portfolio/index.html`，og:image = `.../assets/og/og-default.jpg`；`photo/p-2026-001.html` canonical = `.../photo/p-2026-001.html`、JSON-LD `image` = `.../assets/photos/full/guilin/p-2026-001-1600w.jpg`；全站 `photo-portfolio//` / `github.io//` 双斜杠 = **0**、`example.org` 残留 = **0** |
| D4 | 脚本可复跑性（二次换域名） | **PASS** | 已增强 `set-domain.py` 支持从非 `example.org` 基址再次迁移：`--dry-run` 当前域名改 0 个文件（幂等）；测试切换到 `https://switch-test.example.net/testsite`（`--force`）→ `--check` PASS（含子路径基址与 robots Sitemap 一致）→ `--restore` 后 **116 文件 SHA256 与正式域名状态完全一致** |

---

## E. 浏览器真实渲染 / 交互 / 无障碍（实测，正式域名终检）

### E1. 全量渲染（`node scripts/browser-check.mjs --all`）

**114 页 × 3 档视口（1440×900 / 768×1024 / 375×812）= 342 次真实渲染**：

| 指标 | 实测 | 结论 |
|---|---|---|
| 控制台错误 / 未捕获异常 / 失败请求（HTTP≥400） | 0 / 0 / 0（三档视口分别 0/114 页出错） | **PASS** |
| 破图（`complete && naturalWidth===0`） | 0 | **PASS** |
| 横向溢出（`scrollWidth > innerWidth`） | 0 | **PASS** |
| H1 数量异常 / 地标缺失 / 卡片数不符 | 0 / 0 / 0（累计 309 张卡片、21 个系列门） | **PASS** |
| 累计加载图片（3 轮渲染） | 503 张，全部 `naturalWidth>0` | **PASS** |

### E2. 交互、联系转化与无障碍实测

| 项目 | 实测结果 | 结论 |
|---|---|---|
| 联系页 `mailto` 与署名（核心转化） | `emailSlot` =「写信至 2410199152@qq.com…复制邮箱地址」；`mailto` 链接数 **1**；href = `mailto:2410199152@qq.com?subject=%E6%91%84%E5%BD%B1%E4%BD%9C%E5%93%81%E5%90%88%E4%BD%9C%E5%92%A8%E8%AF%A2`（即 `subject=摄影作品合作咨询`）；「复制邮箱地址」按钮存在；页脚版权「© 2026 惊蛰」；顶栏品牌「惊蛰 / JINGZHE」；社交区块正确移除；脚本 `contact.ok = true` | **PASS** |
| 375px 移动菜单 | 点击 `aria-expanded=true`、导航可见、焦点在按钮；`Esc` 后 `false`、焦点回按钮；首页 7 个系列门、7 条索引行、skip link 存在 | **PASS** |
| 灯箱（`series/nian.html`） | `role="dialog"`、`aria-modal="true"`、`aria-label="照片查看器"`、焦点进入框内、`01 / 24`「年 01」、EXIF 6 行、`aria-live="polite"`、详情链接 `../photo/p-2026-048.html`；`ArrowRight`→02/24、`End`→24/24 且不越界、`Home`→01/24 且不越界；焦点锁定 3 个可聚焦元素；`Esc` 后 `hidden=true`、焦点回触发缩略图、解除滚动锁；375px 触摸左滑→02、右滑→01 | **PASS** |
| 触控目标 ≥44×44 | index / series/nian / photo 详情 / about / contact × 1440 与 375 共 **10 组 `smallCount=0`、最小 44×44**；详情页面包屑 53×44 与 44×44（1440）、49×44 与 44×44（375） | **PASS** |
| 跨浏览器 | 本机仅 Microsoft Edge（Chromium）headless；Firefox / Safari 未测（可在部署后补测，不阻塞本次静态发布） | **N-A** |

### E3. 性能实测（冷缓存首次加载，全新 Edge profile，lab 值无节流）

| 页面 / 视口 | HTML（encoded） | 资源总量（encoded） | 首屏可见图片（数量 / 体积） | LCP（lab） | CLS |
|---|---|---|---|---|---|
| `index.html` @1440×900 | 14,222 B | 346,352 B（338.2 KB） | 1 张 / 116.7 KB | 116 ms | **0** |
| `index.html` @375×812 | 14,222 B | 466,085 B（455.2 KB） | 1 张 / 116.7 KB | 108 ms | **0** |
| `series/nian.html` @1440×900 | 21,543 B | 726,705 B（709.7 KB） | 2 张 / 84.0 KB | 132 ms | **0** |
| `series/nian.html` @375×812 | 21,543 B | 533,892 B（521.4 KB） | 1 张 / 38.1 KB | 116 ms | **0** |
| `photo/p-2026-001.html` @1440×900 | 7,108 B | 653,055 B（637.8 KB） | 1 张 / 454.0 KB | 136 ms | **0** |
| `photo/p-2026-001.html` @375×812 | 7,108 B | 307,672 B（300.5 KB） | 1 张 / 116.7 KB（选 800w thumb） | 104 ms | **0** |

**预算核对（`audit.py`）**：
- 首页首屏（HTML 14,222 + CSS 33,988 + JS 47,175 + JSON 99,930 = 190.7 KB）+ 首张封面 116.7 KB = **307.4 KB** ≤ 500 KB → **PASS**。
- 首页全量 7 封面 **507.3 KB** ≤ 840 KB → **PASS**；最大系列 nian 全量缩略图 **1471.6 KB** ≤ 3.2 MB → **PASS**；全站图片 41.54 MB → **PASS**。
- CLS 冷加载 6 组全部 **0** ≤ 0.1 → **PASS**。
- LCP ≤2.5 s（4G 真实网络）：本地 lab 96–136 ms，**真实网络 4G LCP 为 N-A**，上线后在 PageSpeed / CrUX 实测。

---

## F. 真实信息与许可项（已全部落实）

| # | 项 | 结论 | 实测证据 |
|---|---|---|---|
| F1 | 真实公开邮箱（核心转化） | **PASS** | `js/config.js` `email="2410199152@qq.com"`、`emailSubject="摄影作品合作咨询"`；浏览器实测 `mailto` 链接 1 条且主题正确、复制按钮存在（见 E2） |
| F2 | 署名与版权许可 | **PASS** | `copyright="© 2026 惊蛰"`（不含「山间记/示例/占位/待补」）；全站品牌「惊蛰 / JINGZHE」（残留 0）；103 张 `license` = `{All Rights Reserved: 103}`；联系页版权说明「站内照片版权归惊蛰所有…」；页脚版权「© 2026 惊蛰」 |
| F3 | 关于页真实身份 | **PASS** | `about.html` 不含「尚未提供」等占位表述；简介段为「惊蛰，个人摄影作品集的署名。镜头覆盖桂林、西藏、青海、贵州、厦门等地的风景，以及日出日落与年度精选。合作与图片授权请通过联系页发邮件。」不虚构城市与器材 |
| F4 | 部署域名 | **PASS** | 正式基址 `https://aricelliot.github.io/photo-portfolio` 已写入 sitemap/robots/114 HTML 的 canonical、og:url、og:image 与 JSON-LD（见 B3–B9、D 节） |
| F5 | 社交链接 | **N-A（选填）** | `socialLinks: []`（用户未配置，契约允许 0 条），浏览器实测社交区块正确移除 |
| F6 | 拍摄手记 caption（选填） | **N-A** | 103/103 张 `caption=""`（选填留空，不渲染），未虚构手记 |
| F7 | EXIF 自动提取覆盖 | **N-A（源数据限制）** | camera 未记录 9、lens 2、focalLength 5、aperture 5、shutter 5、iso 5；`date="未记录"` 1 张（`p-0000-001`，`year=0`）；`location="地点未详"` 30 张；页面如实显示「未记录」，不编造 |

> 小提示（不阻塞）：`contact.html` 静态 HTML 初始槽位保留 `<p class="empty-note">邮箱未填写</p>` 作为无 JS 兜底文案，JS 加载后立即替换为真实 `mailto` 链接与复制按钮（E2 浏览器实测已验证替换后状态）。

---

## G. 判定

**我的判定：全部上线前检查通过，可推送至 GitHub Pages 上线（尚未真正部署上线）**
- 本地已完成：114 个静态页、103 张照片 / 206 张派生图（41.43 MB）、`sitemap.xml` 110 个作品内容页、正式域名 `https://aricelliot.github.io/photo-portfolio` 替换与 `--check` PASS、`audit.py` **41 PASS / 0 FAIL / 3 N-A**、`browser-check.mjs --all` **342 次渲染 0 错误 0 破图 0 溢出**、冷加载 CLS 全 0、真实 `mailto` 转化链路浏览器实测可用。
- **尚未完成（须远程/线上执行）**：远程 GitHub 仓库 `aricelliot/photo-portfolio` 创建与 `git push`（本机无 GitHub 凭据，待用户提供授权方式）、GitHub Pages 开启（`main` / `/ (root)`）、线上 HTTP 200 / 404 / Search Console 提交与真实 4G LCP 实测。

**需要用户/主理人完成的剩余步骤清单**
1. 提供 GitHub 授权方式（凭据/PAT 或已登录凭据管理器）→ 创建远程仓库 `aricelliot/photo-portfolio` 并 `git push origin main`（本地 `main` 分支与提交已就绪，**禁止在本流程提前 push**）。
2. 远程推送后在仓库 `Settings → Pages` 选 `Deploy from a branch` → `main` / `/ (root)`，确认线上地址 `https://aricelliot.github.io/photo-portfolio/` 返回 200（`.nojekyll` 已在根目录）。
3. 部署后按 `docs/deploy-guide.md` §6 做线上验证（重点核对带 `/photo-portfolio/` 子路径的资源、404 兜底、`sitemap.xml` 与 `robots.txt`），并在 Google Search Console 提交 `https://aricelliot.github.io/photo-portfolio/sitemap.xml`。
4. 部署后补测 Safari / Firefox 三档视口与灯箱焦点，以及 PageSpeed 真实 4G LCP。

**上线后建议观察的 2–3 个指标**
1. **Search Console 已编入索引页数与 sitemap 覆盖率**：目标 110 个作品内容页全部被收录、0 个 404/软 404（重点看带 `/photo-portfolio/` 子路径的 `series/` 与 `photo/`）。
2. **Core Web Vitals（真实网络 4G）**：LCP ≤2.5 s、CLS ≤0.1、INP ≤200 ms；同时看单页首屏图片传输 ≤1.2 MB。
3. **联系页 `mailto` 点击与线上错误日志**：确认「任一详情页 → 联系页 → 写信至 `2410199152@qq.com`」转化链路在线上正常，控制台无 404 与破图。
