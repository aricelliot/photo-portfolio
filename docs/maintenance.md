# 养护与更新说明 · 风光摄影作品集（113 页最终态）

> 产出：`deploy-seo-engineer`（郝收录）｜依据：`docs/site-spec.md`（修订后 §5、§7.1–7.3）、`docs/content-plan.md`。
> 本站点**无后端、无运行时依赖**：更新内容＝改静态文件 → 本地预览 → `git push` → GitHub Pages 自动发布（1–2 分钟）。
> **当前状态**：**已上线** `https://aricelliot.github.io/photo-portfolio/`（仓库 `aricelliot/photo-portfolio`，`main` 分支）。113 个静态 HTML、7 系列、103 张真实照片、206 张派生 JPEG（41.43 MB）+ `og-default.jpg`、`sitemap.xml` 110 个作品内容页；署名「惊蛰」（JINGZHE）、页脚联系邮箱 `2410199152@qq.com`、默认许可 `All Rights Reserved`、正式域名均已落实；`audit.py` **41 PASS / 0 FAIL / 3 N-A**。2026-12-29 已按 Starglow 风格改版（提交 `e7d7835`）：5 套随机柔和配色（空格/圆点切换、`localStorage["jz-palette"]` 记忆，在 `css/main.css` 与 `js/effects.js`）、衬线大字与全屏封面、错落网格、全套动效；顶栏双入口（Photographs 子菜单 + About Me + 配色圆点），联系入口在页脚大号邮箱（已无 `contact.html`）。
> `G:\修好的` 为**只读源目录**（103 张 JPEG 共 971 MB + 1 张 `.dng`），构建脚本绝不修改或移动源文件。

---

## 1. 七个系列 slug 与目录对应

| 原始文件夹（`G:\修好的`，只读） | 系列 slug | 照片数 | 派生图目录 |
|---|---|---|---|
| 桂林 | `guilin` | 14 | `assets/photos/{thumb,full}/guilin/` |
| 西藏 | `xizang` | 20 | `assets/photos/{thumb,full}/xizang/` |
| 青海 | `qinghai` | 17 | `assets/photos/{thumb,full}/qinghai/` |
| 贵州 | `guizhou` | 12 | `assets/photos/{thumb,full}/guizhou/` |
| 厦门 | `xiamen` | 10 | `assets/photos/{thumb,full}/xiamen/` |
| 日出日落 | `sunrise-sunset` | 6 | `assets/photos/{thumb,full}/sunrise-sunset/` |
| 年 | `nian` | 24 | `assets/photos/{thumb,full}/nian/` |

- `title` 采用中性编号式「`<系列中文名> <两位序号>`」（如「桂林 01」「年 24」）；`alt = title + " 风光摄影作品"`；`caption` 默认空串（选填）；不虚构地点与手记。
- 拍摄日期与 6 项 EXIF 由 JPEG 自动提取（只读白名单标签，**不读 GPS**）；缺失写「未记录」（`iso` 写 `0`），`location` 无依据时写「地点未详」，`date` 缺失写「未记录」且 `year=0`（对应 `photo-id` 年份段 `0000`，现有 1 张 `p-0000-001`）。
- 页面结构：`index.html`、`about.html`、`404.html` + `series/<slug>.html` ×7 + `photo/<slug>.html` ×103 = **113 个 HTML**；`slug = photo-id.toLowerCase()`，`photo/<slug>.html` 与 `photo-id` 一一对应（如 `p-2026-001.html`）。
- `sitemap.xml` 只列 **110 个作品内容页**（7 系列 + 103 详情），**不含** `404.html` / `index.html` / `about.html`。
- 全站 `canonical` / `og:url` / `og:image` / JSON-LD / sitemap / robots 均已写入正式基址 `https://aricelliot.github.io/photo-portfolio`（`set-domain.py --check` PASS）。

---

## 2. 新增或更新照片的完整流程

### 2.1 命名（冻结规则，site-spec §7.1）

`<photo-id>` = `p-<YYYY>-<NNN>`：`YYYY` = EXIF 拍摄年份（缺失时 `0000`），`NNN` = 同年内三位序号（全站唯一、删除后不复用）；`<width>w` = **该 JPEG 真实像素宽度**，必须等于 `srcset[].width` 与文件名数字；全小写 ASCII、一律 `.jpg`（baseline progressive、sRGB，**剥离全部 EXIF/GPS**）。

```
assets/photos/thumb/<series-slug>/<photo-id>-800w.jpg    # 每张 1 档，≤120 KB，长边 ≤2400
assets/photos/full/<series-slug>/<photo-id>-2400w.jpg    # 横幅 1 档，≤480 KB，长边 ≤2400
assets/photos/full/<series-slug>/<photo-id>-2000w.jpg    # 竖幅 1 档，≤480 KB，长边 ≤2400
```

- 206 张派生图范式：**每张照片 2 档**（thumb 800w + full 2400w 或 2000w；原图偏小时按原宽不放大），单张两档合计 ≤600 KB。
- **系列全屏封面高清套件（2026-12-31 新增）**：`assets/covers/<series-slug>-{1280,1920,2880}w.jpg` 共 21 张（约 9.76 MB，质量 80、无 EXIF，尺寸按原图等比），清单在 `data/covers.json`；`build_pages.py` 为每个分类封面生成 `<img srcset>` 按屏密度选图（手机 1280w / 桌面 1920w / 高分屏 2880w）。封面源图由 `series.json` 的 `coverPhotoId` 决定（按系列内 `order` 映射回 `G:\修好的\<系列>\` 排序后的源文件）。**改了 `coverPhotoId` 后依次重跑 `python scripts/build_covers.py` → `python scripts/build_pages.py`。**
- **不放大**：原图本身宽度不足 2400（或 2000）时，直接按原宽度等比输出（现有 16 张如此：full 宽 1400–1920 不等，thumb 1 张为 720w），`width`/`height` 与 `srcset` 如实记录实测值。
- 预算：206 张派生 JPEG 合计预期 50–60 MB、**上限 65 MB**（现 41.43 MB）；派生图不得携带 EXIF/GPS（现 0 个携带）；超清大图（如 `贵州/未标题-1_2.jpg`，约 84.5 MB / 285 MP）由 `build_photos.py` 的独立子进程白名单处理（`draft` + `thumbnail`，不展开完整 RGB）。

### 2.2 首选方式：重跑构建脚本（一次生成全部 113 页与 206 图）

```bash
pip install Pillow                                  # 仅本地构建用，站点运行时零依赖

# ① 从只读源目录重新派生：data/series.json、data/photos.json、206 张 remove-EXIF JPEG
python scripts/build_photos.py --source "G:\修好的"

# ② 为 7 个系列封面重新派生高清封面套件：assets/covers/*-{1280,1920,2880}w.jpg + data/covers.json
python scripts/build_covers.py

# ③ 由 JSON 重新生成：113 个 HTML、sitemap.xml（110）、robots.txt、og-default.jpg、js/render.js 的 DETAIL_SLUGS
python scripts/build_pages.py

# ④ 本地技术服务 + 全量复核
python -m http.server 8000                          # 终端 A
python scripts/audit.py                             # 终端 B：HTTP/死链/SEO/数据/图片/预算
node scripts/browser-check.mjs --all                # 终端 B：339 次真实渲染与交互
```

- `build_photos.py`：筛选 7 个文件夹内 `.jpg/.jpeg` 共 103 张，排除 `.dng`；按 `filename.lower()` 升序定 `order`；按 EXIF 定 `photo-id`；只读源目录。新增源图后重跑即可全部重新编号生成（注意：重编号会改变已有 `photo-id`/URL，已发布后不宜整批重跑，建议按 2.3–2.5 手工增量）。系列封面可用 `COVER_OVERRIDES` 指定（现：贵州=p-2026-042、西藏=p-2025-014、青海=p-2026-027、年=p-2026-061）。
- `build_covers.py`：仅依赖 Pillow，读取当前 7 个系列 `coverPhotoId`，回查 `G:\修好的\<系列>\` 按 `order` 对应的源文件，输出 1280/1920/2880w 封面图并写 `data/covers.json`；改封面后先跑它再跑 `build_pages.py`。
- `build_pages.py`：从 JSON 重生成 113 页 HTML、sitemap、robots、`og-default.jpg`、`DETAIL_SLUGS`；`--clean-legacy` 可清理旧占位页。
- `BASE` 常量已固定为正式域名 `https://aricelliot.github.io/photo-portfolio`，重跑 `build_pages.py` 不会回退域名；若将来更换域名，执行 `python scripts/set-domain.py <新域名>` 并 `--check`（详见第 5 节），并同步修改 `build_pages.py` 的 `BASE`。
- 脚本依赖 `Pillow`；**站点运行时不依赖任何库**（无 CDN、无远程字体、无构建）。

### 2.3 手工增量：填 `data/photos.json`（唯一数据真源）

真实样例（`p-2026-001`，与仓库现状一致）：

```json
{
  "id": "p-2026-001",
  "slug": "p-2026-001",
  "seriesId": "s-guilin",
  "title": "桂林 01",
  "location": "桂林",
  "date": "2026-11-11",
  "year": 2026,
  "caption": "",
  "alt": "桂林 01 风光摄影作品",
  "width": 1600,
  "height": 1067,
  "thumbSrc": "assets/photos/thumb/guilin/p-2026-001-800w.jpg",
  "fullSrc": "assets/photos/full/guilin/p-2026-001-1600w.jpg",
  "srcset": [
    {"src": "assets/photos/thumb/guilin/p-2026-001-800w.jpg", "width": 800, "height": 533},
    {"src": "assets/photos/full/guilin/p-2026-001-1600w.jpg", "width": 1600, "height": 1067}
  ],
  "camera": "NIKON Z6_3",
  "lens": "NIKON NIKKOR Z 24-200mm f/4-6.3 VR",
  "focalLength": "未记录",
  "aperture": "未记录",
  "shutter": "未记录",
  "iso": 0,
  "license": "All Rights Reserved",
  "order": 1
}
```

关键约束：
- `slug === id.toLowerCase()`，`photo/<slug>.html` 文件名同 `slug`；`seriesId` 必须命中 `data/series.json` 的 `id`；每系列内 `order` 为 1..N 连续唯一，决定网格与灯箱顺序。
- `width`/`height` = `fullSrc` 真实宽高；`srcset` 每项 `width/height` = 对应真实文件像素；`thumbSrc` 通常取 800w 候选，`fullSrc` 取 full 档；`srcset` 至少 1 项，宽高比与主图一致（不裁切）。
- 路径均为站点根相对路径、**不带前导 `/`**；`thumbSrc`/`fullSrc` 为空串 `""` 时前端渲染占位块、不发起图片请求。
- `year === Number(date.slice(0,4))`（`date="未记录"` 时 `year=0` 哨兵）；`license` 仅允许 `"All Rights Reserved"` 或 `"CC BY-NC 4.0"`；`alt` ≥8 字、客观描述画面、不堆形容词。
- **EXIF 字符串务必清洗掉 NUL 填充**（已在 `build_photos.py` 的字段解码处 `.rstrip("\x00")`；历史曾影响 `p-2025-023/024/025`、`p-2024-012/014` 的 `lens`，现已修复，实测 `photos.json` 与 113 个 HTML 控制字符均为 0）。

### 2.4 设封面、详情页、`DETAIL_SLUGS` 与 sitemap

1. `data/series.json`：`coverPhotoId` 指向该系列作封面的照片 `id`（规格固定取该系列 `order=1` 的照片；封面不另存文件，前端派生 `thumbSrc`/`srcset`/`alt`）。
2. `photo/<slug>.html`：静态直出标题、地点、日期、说明、6 项 EXIF `<dl>`、版权与面包屑，字段与 JSON 完全一致（**推荐由 `build_pages.py` 生成**，不手写）。
3. `js/render.js` 的 `DETAIL_SLUGS` 白名单必须包含全部 103 个 slug（现为 103 个，由 `build_pages.py` 写入），否则网格图注与灯箱不出现「查看这张的拍摄参数」入口。
4. `sitemap.xml`：增删对应 `series/<slug>.html` / `photo/<slug>.html`（110 条，去重）；**不要放 `404.html`、`index.html`、`about.html`**；`robots.txt` 的 `Sitemap:` 与 sitemap 域名一致（`build_pages.py` 会重写这两份文件）。
5. 新增或删除整组系列：同时更新 `data/series.json` 的 `slug`/`order`/`coverPhotoId`、`series/<slug>.html`、`photo/` 下对应详情页、`DETAIL_SLUGS` 与 sitemap；`sitemap` 只保留真实存在的 110 个内容页（若张数变化，条数随之变化）。

### 2.5 本地预览、自检与推送

```bash
# 仓库根目录启动本地 HTTP 服务（不要用 file:// 双击打开，fetch data/*.json 会被 CORS 拦截）
python -m http.server 8000        # 浏览器打开 http://127.0.0.1:8000/

# 另一个终端：技术审计与真实浏览器复核
python scripts/audit.py
node scripts/browser-check.mjs --all

# 通过后推送（GitHub Pages 1–2 分钟自动发布）
git add -A
git commit -m "Update photos: <series-slug> <count>"
git push origin main
```

推送后打开 `https://aricelliot.github.io/photo-portfolio/` 核对；部署后逐项验证见 `docs/deploy-guide.md` 第 6 节。若改动了页面结构或数量，需重新跑 `audit.py` 确认全部本地文件（当前 357/357）HTTP 200、站内引用零前导 `/` 零死链、`sitemap` 与作品内容页一致，并重新用 `browser-check.mjs --all` 做三档视口渲染。

---

## 3. `js/config.js` 与全站真实信息（当前已落实，后续变更参考）

当前 `js/config.js` 已写入真实信息（以下数值实测通过）：

```js
window.SITE_CONFIG = {
  email: "2410199152@qq.com",
  emailSubject: "摄影作品合作咨询",
  socialLinks: [],                       // 用户未配置社交主页，0 条为契约允许值，页脚不渲染社交区块
  copyright: "© 2026 惊蛰"
};
```

- 若后续要更换邮箱或版权行：改 `js/config.js` 对应字段，并重跑 `python scripts/build_pages.py`（页脚大号邮箱为静态生成），再用浏览器打开任意页看页脚渲染出 `mailto:<新邮箱>?subject=摄影作品合作咨询` 与「复制邮箱」按钮。
- 全站署名已是「惊蛰 / JINGZHE」，页脚版权「© 2026 惊蛰」，JSON-LD `WebSite`/`Organization` `name` 均为「惊蛰」（`build_pages.py` 内常量已同步，重跑不会被还原成旧示例名——但 `build_pages.py` 的域名仍是 `example.org` 基址，重跑后按第 5 节补跑 `set-domain.py`）。
- 关于页（`about.html`）简介段已写明「惊蛰，个人摄影作品集的署名…」，不含虚构城市/器材；若用户后续提供真实常驻城市与器材可补写，不得编造。
- 拍摄手记 `caption`（选填）：现 103/103 为空串（空串不渲染），如实拍有手记可逐张补 1–3 句真实记录，不要编造。

---

## 4. 版权许可

- 当前全站 103 张 `license` 已统一为用户确认的 `"All Rights Reserved"`，详情页版权条与页脚写「版权归惊蛰所有，许可方式为 All Rights Reserved」，口径一致。
- `license` 枚举仅允许 `"All Rights Reserved"`（保守，授权需邮件洽谈）或 `"CC BY-NC 4.0"`（允许非商用署名转载）；若用户日后改为 CC BY-NC 4.0，需同步修改 `data/photos.json`、`build_pages.py` 的版权模板与页脚说明（避免「保留所有权利」与「允许非商用转载」并存），再重跑 `build_pages.py` + `set-domain.py` + `audit.py` 复核。

---

## 5. 域名状态与切换步骤（当前已是正式域名）

**当前正式基址 = `https://aricelliot.github.io/photo-portfolio`**（仓库名 `photo-portfolio`，GitHub Pages 子路径），已完成替换且 `--check` **PASS**。

脚本已支持**从非 `example.org` 基址二次切换**（例如重跑 `build_pages.py` 生成回 `example.org` 后恢复正式域名，或以后改绑自定义域名）：

```bash
# 场景 A：重跑 build_pages.py 后，恢复正式域名（若已存在本地备份则加 --force 重新备份）
python scripts/set-domain.py --force https://aricelliot.github.io/photo-portfolio
python scripts/set-domain.py --check      # 期望 CHECK: PASS

# 场景 B：未来切换到自定义域名（先在 DNS 与 GitHub Settings→Pages 配好域名，见 deploy-guide 第 5 节）
python scripts/set-domain.py --dry-run https://<新域名>
python scripts/set-domain.py --force https://<新域名>
python scripts/set-domain.py --check
```

- 作用范围固定 **115 个文件**：`sitemap.xml` + `robots.txt` + 113 个 HTML（含 canonical、og:url、og:image、JSON-LD URL）。脚本按 `base_url + '/' + 页面相对路径` 拼接，实测无 `photo-portfolio//` 双斜杠、不丢子路径。
- 自动备份到 `scripts/.set-domain-backup.json`（已加入 `.gitignore`，不入库）；存在备份时执行 `--restore` 逐字节还原并删除备份，存在备份后再次写入需加 `--force` 重新备份。
- 二次切换实测：`--dry-run` 当前域名改 0 个文件（幂等）；`--force` 切到测试子路径域名 `--check` PASS 后 `--restore`，115 文件 SHA256 与正式域名状态完全一致。
- 替换后重跑 `python scripts/audit.py`（确认 41 PASS / 0 FAIL / 3 N-A）与 `node scripts/browser-check.mjs --all`，再推送；若换了域名，推送到 Search Console 重新提交新 sitemap。
- 若误在本地重跑了 `build_pages.py` 导致域名回到 `example.org`，恢复方式：执行上面场景 A 命令即可，或 `git checkout HEAD -- sitemap.xml robots.txt *.html series/*.html photo/*.html`（回到提交时状态，需未提交页面改动时慎用）。

---

## 6. 日常养护节奏

| 频率 | 动作 |
|---|---|
| 每次加片 | `build_photos.py` → `build_pages.py` → **`set-domain.py --force https://aricelliot.github.io/photo-portfolio` + `--check`** → `audit.py` + `browser-check.mjs --all` → 提交并推送 |
| 手工改 JSON 后 | 改 `data/photos.json` 后跑 `python scripts/build_pages.py`，再跑 `set-domain.py --force https://aricelliot.github.io/photo-portfolio` 恢复正式域名（**切勿让 `example.org` 留在 sitemap/canonical 里**），然后 `audit.py` |
| 每次改域名 | `python scripts/set-domain.py --force <新基址>` → `--check` PASS → 重跑 `audit.py` → 推送 → Search Console 提交新 sitemap |
| 每月 | 跑 `python scripts/audit.py` 与 `node scripts/browser-check.mjs --all`：确认 `41 PASS / 0 FAIL`、206 派生图总量 ≤65 MB、全站 0 死链、0 控制台错误、0 破图、0 横向溢出 |
| 改 slug 或删片 | 同时删/改 `photo/<slug>.html`、`data/photos.json` 记录、`DETAIL_SLUGS` 条目与 `sitemap.xml` 条目；重跑 `audit.py`；在 Search Console 提交移除旧 URL |
| 排查 EXIF 脏值 | 若某页 EXIF 文本异常，先查 `data/photos.json` 与 HTML 是否含 `\u0000` 等控制字符（当前实测为 0）；再出现时在 `build_photos.py` 字段解码处 `.rstrip("\x00")` 后重跑 `build_photos.py` + `build_pages.py` + `set-domain.py` |
