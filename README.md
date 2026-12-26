# 惊蛰 · 个人风光摄影作品集

> 摄影师署名：惊蛰｜部署目标地址：`https://aricelliot.github.io/photo-portfolio/`

纯静态摄影作品展示站：7 个分类系列、103 张真实照片、114 个静态页面。零依赖、零构建、无后端，直接托管在 GitHub Pages。

- **风格**：深色沉浸画廊（`#0b0b0d` 近黑底 / `#f2f2f2` 白字 / `#8a8f98` 中灰），无品牌彩色、无圆角阴影；极简顶栏（作品 / 关于 / 联系）+ 首页 7 组系列门 + 画册式索引
- **作品**：桂林 14 · 西藏 20 · 青海 17 · 贵州 12 · 厦门 10 · 日出日落 6 · 年 24
- **浏览**：系列页保留原画幅自然比例网格，点图开全屏灯箱（键盘 ←/→/Esc/Home/End、触屏滑动、焦点锁定），详情页完整展示 EXIF 拍摄参数；不读 GPS、派生图剥离 EXIF
- **性能**：静态预渲染（关闭 JS 也能看到完整作品与 EXIF）、`srcset` + 懒加载 + 预留宽高，冷加载 CLS = 0；全仓库 42.83 MB

## 本地预览

在仓库根目录执行（**不能直接双击 `index.html`**，`file://` 下浏览器会拦截 JSON 读取）：

```bash
python -m http.server 8000
# 打开 http://localhost:8000/
```

## 目录结构

```
index.html / about.html / contact.html / 404.html   首页、关于、联系、兜底页
series/<slug>.html × 7                              7 个系列页（guilin / xizang / qinghai / guizhou / xiamen / sunrise-sunset / nian）
photo/p-<YYYY>-<NNN>.html × 103                     103 张照片详情页（EXIF + 版权条 + 同系列上下张）
data/series.json / data/photos.json                 唯一数据源（7 系列 / 103 照片）
assets/photos/{thumb,full}/<series-slug>/           206 张双规格派生图（800w 缩略 / 2000–2400w 大图）
css/main.css  js/{config,data,render,lightbox,nav}.js
scripts/build_photos.py   读取 G:\修好的 批量派生图片并写入 data/*.json
scripts/build_pages.py    由 JSON 生成 114 个 HTML + sitemap.xml + robots.txt
scripts/set-domain.py     一次性把 example.org 替换为真实域名（支持 --dry-run / --check / --restore）
scripts/audit.py          上线前全量审计
scripts/browser-check.mjs 无头 Edge 三档视口真实渲染与交互检查
docs/                     六份过程文档（见下）
```

## 已配置的真实信息

- 署名与版权：`惊蛰`，页脚 `© 2026 惊蛰`；默认版权许可 `All Rights Reserved`
- 联系邮箱：`2410199152@qq.com`（`js/config.js` 的 `email`，contact 页 `mailto` 预填主题「摄影作品合作咨询」+ 复制邮箱按钮）
- 部署域名：`https://aricelliot.github.io/photo-portfolio`（已写入 114 页 canonical/og/JSON-LD 与 sitemap、robots）
- 选填项：`js/config.js` 的 `socialLinks` 当前为 `[]`（联系页不显示社交区块）；照片「拍摄手记」`caption` 当前为空串，可后续补写后重跑 `python scripts/build_pages.py`

若将来更换域名，执行 `python scripts/set-domain.py <新域名>` 后用 `python scripts/set-domain.py --check` 验证。改文案后重跑 `python scripts/build_pages.py` 再依次跑 `audit.py` 与 `browser-check.mjs --all` 复查。完整部署步骤、自定义域名与 HTTPS 见 `docs/deploy-guide.md`。

## 以后加照片 / 改站点

1. 把新照片放进 `G:\修好的\<系列文件夹>\`（或修改 `scripts/build_photos.py` 顶部的来源目录），按现有 7 个文件夹名归类即可；
2. `python scripts/build_photos.py`（重新派生 206 张图并写 `data/*.json`，约 1 分钟；约 42 MB 派生图，绝不入库原图与 RAW）；
3. `python scripts/build_pages.py`（重新生成 114 页 + sitemap）；
4. `python scripts/audit.py` 检查后推送。

更详细的命名规范、失败处理与 `G:\修好的` 只读约定见 `docs/maintenance.md`。

## 文档索引

| 文档 | 内容 |
|------|------|
| `docs/site-spec.md` | 站点规格卡（站点地图、数据契约、EXIF 映射、97 项验收口径的唯一事实来源） |
| `docs/content-plan.md` | 内容策划书（逐页 TDK、7 系列文案、SEO 关键词地图） |
| `docs/design-spec.md` | 视觉设计规范（配色对比度验算、字阶、组件、断点、无障碍） |
| `docs/deploy-guide.md` | GitHub Pages 部署手册（推送、Pages 设置、域名替换、自定义域名与 HTTPS） |
| `docs/prelaunch-checklist.md` | 上线前检查表（逐项 PASS/FAIL 与实测证据，当前判定见文首） |
| `docs/maintenance.md` | 养护与更新说明（加照片、改配置、重跑脚本、域名切换） |
| `docs/delivery.md` | 交付清单、质量门记录与已知风险 |

## 当前状态

- 上线前检查全绿：`audit.py` PASS 41 / FAIL 0 / N-A 3；`browser-check.mjs --all` 114 页 × 3 视口共 342 次渲染，0 控制台错误、0 破图、0 横向溢出，冷加载 CLS = 0
- 跨浏览器仅 Edge 实测，Safari / Firefox 建议上线后手工抽查
