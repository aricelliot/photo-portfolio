# 交付清单 · 惊蛰（风光摄影作品展示站点 · Starglow 改版）

> 主理人 岳上线 汇编（Phase 5）｜依据：docs/site-spec.md、docs/content-plan.md、docs/design-spec-starglow.md、docs/prelaunch-checklist.md 与各成员最终回传
> 状态：**已上线且全部检查通过（G3 PASS）**。线上地址 `https://aricelliot.github.io/photo-portfolio/`；2026-12-29 按 `mzylxh/starglow-photography` 风格完成全面改版并推送（`main` 提交 `e7d7835`）。

## 1. 五项交付物

| 交付物 | 路径 | 状态与说明 |
|--------|------|------------|
| ① 可访问的站 | 本地 `E:/github/web 0.1/index.html` 及 113 个静态页；线上 `https://aricelliot.github.io/photo-portfolio/` | 7 系列 103 张真实照片（G:\修好的 全程只读），206 张双规格派生图共 41.43 MB；署名惊蛰，页脚邮箱 2410199152@qq.com；Starglow 风格（5 套随机配色、衬线大字、全屏 hero 与 7 组分类封面、12 栏错落网格、全套动效） |
| ② 代码仓 | `E:/github/web 0.1/`（本地 `main`）与远程 `https://github.com/aricelliot/photo-portfolio` | 纯静态 HTML/CSS/JS（含新增 `js/effects.js`）+ `data/*.json` + `assets/photos/` + `scripts/`；`.nojekyll`、`.gitignore`、`README.md` 就绪；`contact.html` 已按用户授权删除 |
| ③ 部署配置 | `docs/deploy-guide.md`、`scripts/set-domain.py`、`.nojekyll`、`sitemap.xml`（110 条）、`robots.txt`、`404.html` | GitHub Pages（main / root）已开启；正式域名写入全站 canonical/og/JSON-LD/sitemap/robots，`--check` PASS |
| ④ 上线前检查表 | `docs/prelaunch-checklist.md`（Starglow 改版定稿） | `audit.py` 41 PASS / 0 FAIL / 3 N-A；`browser-check.mjs --all` 339 次渲染零异常；判定：全部通过且线上生效 |
| ⑤ 养护与更新说明 | `docs/maintenance.md`、`README.md` | 加照片、改配置、重跑 `build_photos.py` → `build_pages.py` → `audit.py`、配色/动效文件说明、域名切换 |

配套过程文档：`docs/site-spec.md`（规格卡）、`docs/content-plan.md`（内容策划与 SEO）、`docs/design-spec-starglow.md`（现行视觉规范）、`docs/design-spec.md`（初版视觉规范存档）。

## 2. 质量门记录（G0–G3 与改版复评）

| 门 | 阶段 | 判定 | 依据与处置 |
|----|------|------|------------|
| G0 | 需求确认 | PASS | 站点类型、页面规模、深色沉浸画廊、极简顶栏 + 首页系列门、零后端、GitHub Pages 拍板；真实素材变更后重冻结为 7 真实系列 / 103 张 / 114 页；2026-12-29 改版决策：保留 103 照片与详情页架构，全面换 Starglow 视觉、5 套随机配色、全套动效、双入口并删除联系页 |
| G1 | 架构与内容 | 初判 CONCERNS → 修订后 PASS | 3 处契约冲突以 site-spec.md 为准清零；真实素材后重写内容策划；改版后规格卡同步为 113 页 / 无 contact.html / 页脚邮箱唯一入口，内容策划同步完成（`contact.html`、`联系页` 零残留） |
| G2 | 视觉设计 | PASS | 初版配色对比度 AA 达标；改版出具 `design-spec-starglow.md`，发现参考项目 5 套配色原值中 `--ink-faint` 与 P2 部分组合不达 AA，改为 AA 校正值（实测 5 套最低 5.23:1） |
| G3 | 上线前检查（改版后复评） | **PASS** | 真实信息已落实：`2410199152@qq.com`、署名「惊蛰」、`All Rights Reserved`、`https://aricelliot.github.io/photo-portfolio`；`audit.py` PASS 41 / FAIL 0 / N-A 3；339 次渲染零错误、零破图、零溢出；冷加载 CLS 全 0；线上探测已生效（含 `Photographs`/`preloader`，`contact.html` 引用 0） |

## 3. 跨成员一致性检查（已完成）

- 页面结构 / URL / 数据契约：113 页（首页 + 关于 + 404 + 7 系列 + 103 详情）与 `data/series.json` 7 条、`data/photos.json` 103 条一致；`sitemap.xml` 110 个内容页与 7 系列 + 103 详情完全一致，不含 404 / 首页 / 关于；全站 0 个 `contact.html` 链接
- 文案与实现：逐页 title / description / H1 唯一（113/113）；7 系列封面编号 01–07 与张数 14/20/17/12/10/6/24 相符；联系入口统一页脚大号邮箱「2410199152@qq.com」+ 复制按钮，详情页版权条 CTA 为 mailto
- 设计规范与实现：5 套配色 token 集中声明于 `css/main.css` 的 `html[data-palette="N"]`；衬线标题、100svh hero 与分类封面、巨型描边编号、12 栏错落网格（图片 `width:100%;height:auto` 不裁切）、`f/8 · 1/250s · 35mm` 三参数行（98 张显示）；preloader/拆行/揭幕/视差/光标仅 `pointer:fine` 且 reduced-motion 全量降级；触控最小 44×44
- 数据卫生：EXIF 仅取 6 项参数 + 日期 + 地点（来自文件夹名），缺失「未记录」/ iso=0；`photos.json` 与 113 个 HTML 的 NUL/控制字符 = 0；派生图零 EXIF 零 GPS；`DETAIL_SLUGS` 103 = 详情页 103；206 派生图引用 0 缺失 0 孤儿；改版未改动任何数据与派生图

## 4. 已知风险与缓解

| 风险 | 影响 | 缓解 |
|------|------|------|
| GitHub Pages 重建需 1–3 分钟 | 推送后立刻访问可能短暂显示旧版或 404 | 推后轮询线上首页是否出现新标记（`Photographs`/`preloader`）与 `contact.html` 是否 404 再确认 |
| 跨浏览器仅实测 Edge headless | Safari / Firefox 渲染或交互差异未验证 | 上线后手工抽查首页、系列页灯箱、配色切换与页脚邮箱 |
| 「年」系列含旅行人文 / 街景 / 烟花，非纯风光 | 与「风光作品集」定位略有出入 | 已与用户确认保留为「年度精选合集」，文案已如实说明 |
| 30 张照片地点为「地点未详」（日出日落 6 + 年 24） | 详情页地点字段不完整 | 不虚构地点；用户可后续在 `photos.json` 补写后重跑 `build_pages.py` |
| 原图 971 MB 与 `DSC_0002.dng` 不入库，仅派生图入仓 | 大图再导出需回到源目录 | 仅约 43 MB 入仓，远低于 GitHub 限制；`scripts/build_photos.py` 可复跑（顶部来源目录为 `G:\修好的`） |
| 超大图 `贵州/未标题-1_2.jpg`（2.85 亿像素 / 84.5 MB） | 解码内存风险 | `build_photos.py` 仅对该文件放宽上限 + 子进程 1.5 GB / 120 s 守卫，已成功派生（2400w 62.7 KB + 800w 10.4 KB） |
| 自定义域名 DNS / CNAME / Enforce HTTPS | 只能在用户自己的域名与 GitHub 平台完成 | `docs/deploy-guide.md` 给出手动步骤，不代办 |
| 首页全量图片较重（7 分类 × 4–6 张预览，约 3.5 MB） | 弱网首屏以下图片加载慢 | 预览图全部 `loading="lazy"`，首屏仅 hero 首图 eager；如需更轻可减少每分类预览数为 3–4 张（`scripts/build_pages.py` 常量） |
| 真实信息/文案变更后需重新生成页面 | 遗漏会致页面与配置不一致 | 固定顺序：改 `js/config.js` / `data/photos.json` / `build_pages.py` 文案 → `build_pages.py` → `set-domain.py --check` → `audit.py` → `browser-check.mjs --all` → commit & push |
| 脚本硬编码来源目录 `G:\修好的` | 换机器或改目录会失败 | 位于 `scripts/build_photos.py` 顶部常量，改一处即可；源目录全程只读 |

## 5. 上线后观察指标

1. Search Console：已索引页数 / 110 个内容页覆盖率、404 报告、sitemap 提交结果（`https://aricelliot.github.io/photo-portfolio/sitemap.xml`）
2. 真实网络 Core Web Vitals：LCP ≤ 2.5 s、CLS ≤ 0.1、INP ≤ 200 ms；单页首屏图片 ≤ 1.2 MB
3. 页脚邮箱 `mailto` 点击是否正常唤起邮件客户端；配色按钮/空格键切换在真实浏览器是否顺手
4. 更新照片后：`build_photos.py` → `build_pages.py` → `audit.py` 全过再推送

## 6. 上线后选填项（不影响上线）

1. `js/config.js` 的 `socialLinks`（0–4 条社交链接）
2. 为部分照片补写「拍摄手记」`caption`（补后重跑 `python scripts/build_pages.py`）
3. 用 Safari / Firefox 手工抽查首页、系列页灯箱与页脚邮箱
4. 在 Search Console 提交 `https://aricelliot.github.io/photo-portfolio/sitemap.xml`
