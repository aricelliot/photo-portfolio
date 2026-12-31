# 惊蛰 · 个人风光摄影作品集

> 摄影师署名：惊蛰｜线上地址：`https://aricelliot.github.io/photo-portfolio/`
> 视觉风格参考 [mzylxh/starglow-photography](https://github.com/mzylxh/starglow-photography)（Starglow / Ruud Luijten）：大字号衬线、全屏沉浸、错落网格、随机柔和配色与全套进场动效。

纯静态摄影作品展示站：7 个分类系列、103 张真实照片、113 个静态页面。零依赖、零构建、无后端，托管在 GitHub Pages。

- **风格**：5 套 AA 校正的柔和相近色随机配色（默认深墨蓝 `#101216` / 暖白墨 `#e9e5da` / 珊瑚红 `#f75253`，另有暖棕、浅米白、墨绿、墨紫）；空格键或右上角圆点按钮随机切换并记住上次选择；大字号衬线标题、100svh 全屏 hero 与 7 组分类封面（巨型描边编号 01–07）、12 栏错落网格
- **作品**：桂林 14 · 西藏 20 · 青海 17 · 贵州 12 · 厦门 10 · 日出日落 6 · 年 24
- **浏览**：顶栏只有 `Photographs`（悬停/点击展开 7 系列子菜单、滚动高亮）+ `About Me` + 配色圆点；系列页保留原画幅不裁切，图下右侧常显 `f/8 · 1/250s · 35mm`；点图开全屏灯箱（键盘 ←/→/Esc/Home/End、触屏滑动、焦点锁定）；详情页完整展示 EXIF；联系入口统一在页脚大号邮箱 `2410199152@qq.com`
- **动效**：preloader、文字拆行上浮、clip-path 揭幕、滚动视差、hover 微缩放、自定义光标；严格遵守 `prefers-reduced-motion` 全量降级；静态预渲染保证冷加载 CLS = 0
- **隐私**：不读取 GPS，派生图剥离全部 EXIF

## 本地预览

在仓库根目录执行（**不能直接双击 `index.html`**，`file://` 下浏览器会拦截 JSON 读取）：

```bash
python -m http.server 8000
# 打开 http://localhost:8000/
```

## 目录结构

```
index.html / about.html / 404.html                  首页、关于、兜底页（无独立联系页）
series/<slug>.html × 7                              7 个系列页（guilin / xizang / qinghai / guizhou / xiamen / sunrise-sunset / nian）
photo/p-<YYYY>-<NNN>.html × 103                     103 张照片详情页（EXIF + 版权条 + 同系列上下张）
data/series.json / data/photos.json                 唯一数据源（7 系列 / 103 照片）
assets/photos/{thumb,full}/<series-slug>/           206 张双规格派生图（800w 缩略 / 2000–2400w 大图）
assets/covers/<slug>-{1280,1920,2880}w.jpg          7 系列全屏封面高清套件 21 张（共 9.76 MB，data/covers.json）
css/main.css                                        5 套配色 token + Starglow 全部样式与动效
js/{config,data,render,lightbox,nav,effects}.js     config 站点信息；effects 配色/拆行/视差/光标/preloader
scripts/build_photos.py   读取 G:\修好的 批量派生图片并写入 data/*.json
scripts/build_covers.py   为 7 个系列封面重新派生 1280/1920/2880w 高清图并写 data/covers.json
scripts/build_pages.py    由 JSON 生成 113 个 HTML + sitemap.xml + robots.txt
scripts/set-domain.py     域名替换脚本（支持 --dry-run / --check / --restore）
scripts/audit.py          上线前全量技术审计
scripts/browser-check.mjs 无头 Edge 三档视口真实渲染与交互检查
docs/                     过程与交付文档（见下）
```

## 已配置的真实信息

- 署名与版权：`惊蛰`，页脚 `© 2026 惊蛰 · All Rights Reserved`；默认版权许可 `All Rights Reserved`
- 联系邮箱：`2410199152@qq.com`（页脚大号 `mailto` 预填主题「摄影作品合作咨询」+ 复制邮箱按钮；`js/config.js` 的 `email`）
- 部署域名：`https://aricelliot.github.io/photo-portfolio`（已写入 113 页 canonical/og/JSON-LD 与 sitemap、robots）
- 选填项：`js/config.js` 的 `socialLinks` 当前为 `[]`；照片「拍摄手记」`caption` 当前为空串，可后续补写后重跑 `python scripts/build_pages.py`

## 以后加照片 / 改站点

1. 把新照片放进 `G:\修好的\<系列文件夹>\`（或修改 `scripts/build_photos.py` 顶部的来源目录），按现有 7 个文件夹名归类即可；
2. `python scripts/build_photos.py`（重新派生图片并写 `data/*.json`，约 1 分钟；约 42 MB 派生图，绝不入库原图与 RAW）；
3. `python scripts/build_covers.py`（为 7 个系列封面重新生成 1280/1920/2880w 高清封面，约 30 秒；改了 `coverPhotoId` 后必跑）；
4. `python scripts/build_pages.py`（重新生成 113 页 + sitemap，域名已固定在脚本 `BASE` 中）；
5. `python scripts/audit.py` 与 `node scripts/browser-check.mjs --all` 检查无误后 `git add -A && git commit && git push`。

更详细的命名规范、失败处理与 `G:\修好的` 只读约定见 `docs/maintenance.md`。

## 文档索引

| 文档 | 内容 |
|------|------|
| `docs/site-spec.md` | 站点规格卡（站点地图、数据契约、EXIF 映射、验收口径的唯一事实来源） |
| `docs/content-plan.md` | 内容策划书（逐页 TDK、7 系列文案、SEO 关键词地图） |
| `docs/design-spec-starglow.md` | **现行视觉规范**（Starglow 风格：5 套配色 AA 验算、衬线字阶、版式、动效、无障碍） |
| `docs/design-spec.md` | 初版深色画廊视觉规范（历史存档） |
| `docs/deploy-guide.md` | GitHub Pages 部署手册（推送、Pages 设置、域名替换、自定义域名与 HTTPS） |
| `docs/prelaunch-checklist.md` | 上线前检查表（逐项 PASS/FAIL 与实测证据） |
| `docs/maintenance.md` | 养护与更新说明（加照片、改配置、重跑脚本、域名切换） |
| `docs/delivery.md` | 交付清单、质量门记录与已知风险 |

## 当前状态

- 已上线：`https://aricelliot.github.io/photo-portfolio/`（Starglow 改版已推送）
- 检查全绿：`audit.py` PASS 41 / FAIL 0 / N-A 3；`browser-check.mjs --all` 113 页 × 3 视口共 339 次渲染，0 控制台错误、0 破图、0 横向溢出，冷加载 CLS = 0
- 跨浏览器仅 Edge 实测，Safari / Firefox 建议上线后手工抽查
