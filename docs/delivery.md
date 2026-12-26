# 交付清单 · 惊蛰（风光摄影作品展示站点）

> 主理人 岳上线 汇编（Phase 5）｜依据：docs/site-spec.md、docs/content-plan.md、docs/design-spec.md、docs/prelaunch-checklist.md 与各成员最终回传
> 状态：**本地检查全绿（G3 PASS），正式域名 `https://aricelliot.github.io/photo-portfolio` 已写入全站**。

## 1. 五项交付物

| 交付物 | 路径 | 状态与说明 |
|--------|------|------------|
| ① 可访问的站 | `E:/github/web 0.1/index.html` 及 114 个静态页；目标线上地址 `https://aricelliot.github.io/photo-portfolio/` | 7 系列 103 张真实照片（G:\修好的 全程只读），206 张双规格派生图共 41.43 MB；署名惊蛰，邮箱 2410199152@qq.com |
| ② 代码仓 | `E:/github/web 0.1/`（本地 git 已初始化，分支 `main`） | 纯静态 HTML/CSS/JS + `data/*.json` + `assets/photos/` + `scripts/`；`.nojekyll`、`.gitignore`、`README.md` 就绪；远程仓库 `aricelliot/photo-portfolio`（公开，供 GitHub Pages 使用） |
| ③ 部署配置 | `docs/deploy-guide.md`、`scripts/set-domain.py`、`.nojekyll`、`sitemap.xml`（110 条）、`robots.txt`、`404.html` | GitHub Pages（main / root）；正式域名已写入 sitemap/robots/canonical/og/JSON-LD，`--check` PASS |
| ④ 上线前检查表 | `docs/prelaunch-checklist.md`（定稿） | `audit.py` PASS 41 / FAIL 0 / N-A 3；342 次浏览器渲染零错误；判定：全部上线前检查通过 |
| ⑤ 养护与更新说明 | `docs/maintenance.md`、`README.md` | `build_photos.py` → `build_pages.py` 主流程、加照片步骤、配置替换、域名切换、NUL/失败排查 |

配套过程文档：`docs/site-spec.md`（规格卡）、`docs/content-plan.md`（内容策划与 SEO）、`docs/design-spec.md`（视觉规范）。

## 2. 质量门记录（G0–G3）

| 门 | 阶段 | 判定 | 依据与处置 |
|----|------|------|------------|
| G0 | 需求确认 | PASS | 站点类型、页面规模、深色沉浸画廊、极简顶栏 + 首页系列门、零后端、GitHub Pages 全部拍板；后经真实素材变更（4 示例 → 7 真实系列 / 103 张 / 114 页），已重新冻结进两份上游文档 |
| G1 | 架构与内容 | 初判 CONCERNS → 修订后 PASS | 3 处契约冲突（素材命名、顶栏文案、EXIF 字段范围）以 site-spec.md 为准修订清零；真实素材接入后重写内容策划（旧示例 0 残留） |
| G2 | 视觉设计 | PASS | 配色对比度 AA 达标（正文 17.57:1、次级文字 6.05:1、交互边界 3.31:1）、零外部字体、480/720/900/1280 断点、克制动效与无障碍硬项齐全 |
| G3 | 上线前检查 | **PASS** | 4 项人工信息已由用户提供并写入：`2410199152@qq.com`、署名「惊蛰」、`All Rights Reserved`、域名 `https://aricelliot.github.io/photo-portfolio`；`audit.py` PASS 41 / FAIL 0 / N-A 3 |

## 3. 跨成员一致性检查（已完成）

- 页面结构 / URL / 数据契约：114 页（首页 + 关于 + 联系 + 404 + 7 系列 + 103 详情）与 `data/series.json` 7 条、`data/photos.json` 103 条一致；`sitemap.xml` 110 个内容页与 7 系列 + 103 详情完全一致、不含 404/首页/关于/联系
- 文案与实现：逐页 title / description / H1 唯一（114/114），7 系列门编号 01/07–07/07 与张数 14/20/17/12/10/6/24 相符；中性编号式标题（如「桂林 01」），不编造机位、画面或手记
- 设计规范与实现：配色 token 仅出现于 `:root`，无圆角阴影、无 `object-fit: cover`、文字不压图、信息常显；触控目标 1440/375 实测最小 44×44（含面包屑修复后）
- 数据卫生：EXIF 仅取 6 项参数 + 日期 + 地点（来自文件夹名），缺失「未记录」/ iso=0；`photos.json` 与 114 个 HTML 的 NUL/控制字符 = 0；派生图零 EXIF 零 GPS；`DETAIL_SLUGS` 103 = 详情页 103；206 派生图引用 0 缺失 0 孤儿

## 4. 已知风险与缓解

| 风险 | 影响 | 缓解 |
|------|------|------|
| GitHub Pages 首次构建需要 1–3 分钟 | 推送后立刻访问线上地址可能短暂 404 或样式未出 | 推送并在 Settings → Pages 开启 main/(root) 后等待构建完成，再验证 `https://aricelliot.github.io/photo-portfolio/` 与 Search Console 提交 |
| 跨浏览器仅实测 Edge headless | Safari / Firefox 渲染或交互差异未验证 | 上线前手工抽查首页、系列页灯箱与联系页 |
| 「年」系列含旅行人文 / 街景 / 烟花，非纯风光 | 与「风光作品集」定位略有出入 | 已与用户确认保留为「年度精选合集」，文案已如实说明 |
| 30 张照片地点为「地点未详」（日出日落 6 + 年 24） | 详情页地点字段不完整 | 不虚构地点；用户可后续在 `photos.json` 补写后重跑 `build_pages.py` |
| 原图 971 MB 与 `DSC_0002.dng` 不入库，仅派生图入仓 | 大图再导出需回到源目录 | 仅 42.83 MB 入仓，远低于 GitHub 限制；`scripts/build_photos.py` 可复跑 |
| 超大图 `贵州/未标题-1_2.jpg`（2.85 亿像素 / 84.5 MB） | 解码内存风险 | 仅该文件放宽上限 + 子进程 1.5 GB / 120 s 守卫，已成功派生（2400w 62.7 KB + 800w 10.4 KB） |
| 自定义域名 DNS / CNAME / Enforce HTTPS | 只能在用户自己的域名与 GitHub 平台完成 | `docs/deploy-guide.md` 给出手动步骤，不代办 |
| 真实信息补齐后需重新生成页面 | 遗漏会致页面与配置不一致 | 固定顺序：改 `js/config.js` / `about.html` / `data/photos.json` → `build_pages.py` → `set-domain.py` → `--check` → `audit.py` → `browser-check.mjs --all` |
| 脚本硬编码来源目录 `G:\修好的` | 换机器或改目录会失败 | 位于 `scripts/build_photos.py` 顶部常量，改一处即可；源目录全程只读 |

## 5. 上线后观察指标

1. Search Console：已索引页数 / 110 个内容页覆盖率、404 报告、sitemap 提交结果
2. 真实网络 Core Web Vitals：LCP ≤ 2.5 s、CLS ≤ 0.1、INP ≤ 200 ms；单页首屏图片 ≤ 1.2 MB
3. 联系页 mailto 点击是否正常唤起邮件客户端
4. 更新照片后：`build_photos.py` → `build_pages.py` → `audit.py` 三项全过再推送

## 6. 上线后选填项（不影响上线）

1. `js/config.js` 的 `socialLinks`（0–4 条社交链接）
2. 为部分照片补写「拍摄手记」`caption`（补后重跑 `python scripts/build_pages.py`）
3. 用 Safari / Firefox 手工抽查首页、系列页灯箱与联系页
4. 上线后在 Search Console 提交 `https://aricelliot.github.io/photo-portfolio/sitemap.xml`
