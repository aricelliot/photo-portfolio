# GitHub Pages 部署操作手册 · 惊蛰摄影作品集

> 产出：`deploy-seo-engineer`（郝收录）｜依据：`docs/site-spec.md` 与正式域名裁定。
> **当前状态**：**已上线**。仓库 `aricelliot/photo-portfolio` 公开，`main` 已推送，GitHub Pages（`main` / `/ (root)`）已开启，正式地址 **`https://aricelliot.github.io/photo-portfolio/`** 线上返回 200。2026-12-29 已按 Starglow 风格改版推送（提交 `e7d7835`，113 页 / 零 `contact.html` / 页脚大号邮箱联系入口）。终检：`audit.py` **41 PASS / 0 FAIL / 3 N-A**，`browser-check.mjs --all` **339 次渲染零错误**。逐项证据见 `docs/prelaunch-checklist.md`。

---

## 0. 发布目标与规模口径

| 项 | 值 |
|---|---|
| GitHub 用户名 / 仓库 | `aricelliot` / **`photo-portfolio`** |
| 托管平台 | GitHub Pages，从 `main` 分支根目录 `/ (root)` 发布（无后端、零运行时依赖） |
| 正式访问地址 | **`https://aricelliot.github.io/photo-portfolio/`**（项目站点子路径） |
| 自定义域名 | 可选后续项，见第 5 节 |
| 页面规模 | 103 张照片 + 7 个系列 + 首页/关于/404 = **113 个静态 HTML**（无独立联系页，联系入口在页脚大号邮箱）；`sitemap.xml` 列 **110 个作品内容页**（不含 404/index/about） |
| 系列 slug | `guilin` / `xizang` / `qinghai` / `guizhou` / `xiamen` / `sunrise-sunset` / `nian` |
| 图片与体积 | `assets/photos/` 下 206 张派生 JPEG（41.43 MB）+ `assets/og/og-default.jpg`（1200×630）= 207 JPEG 41.54 MB；站点文件总量约 42.87 MB（≤75 MB 上限）；仓库不含 971 MB 原图与 `.dng` |
| 署名与联系 | 署名「惊蛰 / JINGZHE」、版权行「© 2026 惊蛰」、邮箱 `2410199152@qq.com`、许可 `All Rights Reserved` |

---

## 1. 本地 git 状态与远程建仓 / 推送（推送待授权后执行）

本地已完成（分支 `main`，本地 git 身份 `user.name = aricelliot`、`user.email = 2410199152@qq.com`）：

```bash
git init
git config user.name "aricelliot"
git config user.email "2410199152@qq.com"
git add -A
git commit -m "Initial photography portfolio site (Jingzhe)"
git branch -M main
```

`.gitignore` 已排除：`.workbuddy/`、`__pycache__/`、`*.pyc`、`scripts/.set-domain-backup.json`（域名回滚本地备份）与 `*.tmp` / `*.bak` 等。**未添加任何 remote、未执行 git push**。

待主理人/用户取得 GitHub 授权（PAT / 凭据管理器，**不要把 token 打印到日志或写入仓库文件**）后执行：

```bash
# ① 在 GitHub 创建空仓库 aricelliot/photo-portfolio（不要勾选自动生成 README / .gitignore / License，避免首次推送冲突）
# ② 在仓库根目录执行：
git remote add origin https://github.com/aricelliot/photo-portfolio.git
git push -u origin main
```

> 主理人协调 push 与建仓；本工程师未执行 push。若远程仓库已存在同名空仓库，直接加 remote 推送即可；若已有内容，先 `git pull --rebase origin main` 再推送。

---

## 2. Settings → Pages 开启发布

1. 打开 `https://github.com/aricelliot/photo-portfolio/settings/pages`。
2. **Build and deployment → Source**：选择 `Deploy from a branch`。
3. **Branch**：选择 `main`，**Folder**：选择 `/ (root)`，点击 Save。
4. 等待 1–2 分钟，页面顶部会出现 `Your site is live at https://aricelliot.github.io/photo-portfolio/`。
5. 仓库根目录的 `.nojekyll`（0 字节）已入库，不要删除。

### `.nojekyll` 的作用

GitHub Pages 默认会用 Jekyll 处理站点，可能忽略下划线开头的文件/目录并改动静态目录结构。根目录放空的 `.nojekyll` 会**关闭 Jekyll 处理，让所有静态文件按原样发布**，确保 `assets/photos/{thumb,full}/...`、`data/*.json`、`css/`、`js/` 原封不动上线。

---

## 3. 为什么项目站点子路径下相对路径有效

正式地址是 `https://aricelliot.github.io/photo-portfolio/`，仓库根目录位于 **`/photo-portfolio/` 子路径**下，不是 `https://aricelliot.github.io/` 的根：

- 若写 `/assets/photos/...` 或 `/css/main.css` 这类前导 `/` 路径，浏览器会请求 `https://aricelliot.github.io/assets/...`，丢掉仓库子路径而 **404**。
- 本站点所有页面与资源都用**无前导 `/` 的相对路径**，按 `<html data-root=".">`（根级页）或 `data-root=".."`（`series/`、`photo/` 内页）解析：
  - 运行时 `resolve(path) = dataRoot === "." ? "./" + path : "../" + path`（`js/data.js`）；
  - HTML 静态引用 `./css/main.css`、`../css/main.css`、`../index.html`；JSON 中 `thumbSrc/fullSrc/srcset[].src` 存 `assets/photos/...`。
- 实测：全站 **2652** 条站内引用前导 `/` = **0**、死链 = **0**。因此挂到 `/photo-portfolio/` 下，所有链接与请求都会落在 `https://aricelliot.github.io/photo-portfolio/...` 内。
- `robots.txt` 位于 `/photo-portfolio/robots.txt`，其中 `Sitemap:` 已带完整子路径 `https://aricelliot.github.io/photo-portfolio/sitemap.xml`。

---

## 4. 域名状态与 `set-domain.py` 说明

**正式域名已完成替换（已执行）**：

```bash
# 已执行的命令（顺序：先 dry-run 确认范围，再应用，最后 --check）：
python scripts/set-domain.py --dry-run https://aricelliot.github.io/photo-portfolio   # 扫描 115、将改 115（幂等时 0）、未写入
python scripts/set-domain.py https://aricelliot.github.io/photo-portfolio               # 已应用
python scripts/set-domain.py --check                                                   # 当前输出 CHECK: PASS
```

`--check` 当前结果：`残留 example.org=0；缺 canonical/og:url=0；统一基址=https://aricelliot.github.io/photo-portfolio，robots Sitemap=['https://aricelliot.github.io/photo-portfolio/sitemap.xml']，canonical 不一致=0，sitemap 前缀异常=0 → CHECK: PASS`。

**当前 URL 抽样**：
- `sitemap.xml`：`https://aricelliot.github.io/photo-portfolio/series/guilin.html`（110 条全部位于该基址下）
- `robots.txt`：`Sitemap: https://aricelliot.github.io/photo-portfolio/sitemap.xml`
- `index.html`：`<link rel="canonical" href="https://aricelliot.github.io/photo-portfolio/index.html">`、`og:image` = `.../assets/og/og-default.jpg`
- `photo/p-2026-001.html`：canonical `.../photo/p-2026-001.html`、JSON-LD `image` = `https://aricelliot.github.io/photo-portfolio/assets/photos/full/guilin/p-2026-001-1600w.jpg`
- 全站 `example.org` 残留 = 0、`photo-portfolio//` / `github.io//` 双斜杠 = 0。

脚本范围与行为（单文件、纯 Python 标准库，不碰 css/js/data/assets/docs）：
- 作用范围固定为 `sitemap.xml` + `robots.txt` + 全部 113 个 HTML（**115 个文件**）。
- 替换 `example.org` 或既有部署基址，更新每页 canonical / og:url，并同步 og:image 与 JSON-LD 中的基址（子路径拼接为 `base_url + '/' + 页面相对路径`，无重复斜杠）。
- 每次非 `--dry-run` 写入会在 `scripts/.set-domain-backup.json` 备份原内容（已加入 `.gitignore` 不入库），可用 `--restore` 逐字节还原并删除备份；若已存在备份，加 `--force` 重新备份后再切换域名。
- 复跑与二次切换已实测：`--dry-run` 当前域名改 0 个文件（幂等）；`--force` 切到测试子路径域名 `--check` PASS 后 `--restore`，115 文件 SHA256 与正式域名状态完全一致。

若未来切自定义域名（例如 `https://photos.example.com`），同样运行：

```bash
python scripts/set-domain.py --dry-run https://photos.example.com
python scripts/set-domain.py --force https://photos.example.com   # 已有备份时加 --force 重新备份
python scripts/set-domain.py --check
```

### URL 大小写与尾斜杠一致性

- 文件名一律小写 ASCII；页面与 sitemap 统一带 `.html`（如 `https://aricelliot.github.io/photo-portfolio/series/guilin.html`），不混用省略 `.html` 的写法。
- 所有 URL 尾斜杠只出现在目录前缀；脚本保证不会出现 `photo-portfolio//` 双斜杠。

---

## 5. 自定义域名、CNAME 与 HTTPS（可选后续项）

目前使用 `https://aricelliot.github.io/photo-portfolio/`，GitHub Pages 自动签发证书并强制 HTTPS，无需自建证书或 DNS。若用户后续购买自定义域名，以下步骤**必须在用户自己的 GitHub 仓库与 DNS 服务商处操作**：

1. **DNS 记录**（以 `example.com` 为例，替换为真实域名）：
   - 根域 `example.com`：4 条 `A` 记录 `@` → `185.199.108.153`、`185.199.109.153`、`185.199.110.153`、`185.199.111.153`；可选 `AAAA` → `2606:50c0:8000::153`…`:8003::153`；或 `ALIAS`/`ANAME` → `aricelliot.github.io`。
   - 同时配置 `www.example.com`：`CNAME` `www` → `aricelliot.github.io`（**不带 `/photo-portfolio`**，不要指向 `*.pages.github.io` 唯一子域；**不要用通配符 `*.example.com`**）。
2. GitHub `Settings → Pages → Custom domain` 填入主域名并 Save；从分支发布会自动在根目录提交 `CNAME` 文件，**本地须先 `git pull` 再推送**。
3. DNS 生效后（最长约 24 小时）勾选 **Enforce HTTPS**。
4. **www / 非 www 301**：同时配好根域与 `www` 的 DNS 后，GitHub Pages 会按你在 Custom domain 设置的主域自动 301（设为 `example.com` 则 `www.example.com` → 301 → `example.com`，反之亦然）。
5. 绑定后运行 `python scripts/set-domain.py --force https://<主域名>` 与 `--check`（根域基址无子路径，`set-domain.py` 自动处理），重跑 `audit.py` 后推送。

---

## 6. 部署后线上验证清单（尚未执行，不可提前勾选 PASS）

> 以下项必须在远程 push 并开启 Pages **之后**实际打开验证：

| # | 验证动作 | 命令 / 方法 | 通过标准 |
|---|---|---|---|
| 1 | 正式首页可访问 | 浏览器打开 `https://aricelliot.github.io/photo-portfolio/` | HTTP 200，显示「惊蛰 / JINGZHE」与 7 个系列门 |
| 2 | 带项目子路径的全量检查 | `python scripts/audit.py --base https://aricelliot.github.io/photo-portfolio`（公网全量若遇限流，以本地 `http://127.0.0.1:8000` 同源全量为准） | 页面与资源 200、死链 0、前导 `/` 0 |
| 3 | 子路径资源请求 | 打开 `https://aricelliot.github.io/photo-portfolio/series/guilin.html` 与任一 `photo/<id>.html`，看浏览器 Network 面板 | 请求地址全部含 `/photo-portfolio/`、状态 200，无控制台错误 |
| 4 | 404 兜底 | 访问 `https://aricelliot.github.io/photo-portfolio/__not_found__.html` | HTTP 404 且显示自定义 `404.html`（含返回首页，回首页链接不跳出子路径） |
| 5 | robots / sitemap | 打开 `https://aricelliot.github.io/photo-portfolio/robots.txt` 与 `.../sitemap.xml` | `Sitemap:` 带 `/photo-portfolio/`；sitemap 110 个 URL 均带 `/photo-portfolio/`、不含 404 |
| 6 | 域名一致性 | `python scripts/set-domain.py --check` | CHECK: PASS |
| 7 | 三档视口与交互 | `BASE_URL=http://127.0.0.1:8000 node scripts/browser-check.mjs --all`（线上可抽查若干页） | 339 次渲染 0 控制台错误 / 0 破图 / 0 溢出，页脚大号 `mailto` 指向 `2410199152@qq.com`；5 套配色/子菜单/灯箱/触屏/焦点与 44×44 全过 |
| 8 | HTTPS | `curl -I https://aricelliot.github.io/photo-portfolio/` | 301 或 200，证书有效，无混合内容 |
| 9 | 性能 | PageSpeed Insights / Lighthouse 线上 URL | LCP ≤2.5 s、CLS ≤0.1、首屏 ≤500 KB（目标值，非承诺） |
| 10 | 收录提交 | Google Search Console 添加资源并提交 `https://aricelliot.github.io/photo-portfolio/sitemap.xml` | sitemap 成功读取；110 个作品内容页逐步收录 |

---

## 7. 回滚方式

**回滚到上一版本（推荐，git）**：

```bash
git log --oneline -5
git revert <bad-sha>            # 或：git checkout <good-sha> -- <文件路径>
git push origin main            # 需远程推送授权
```

GitHub Pages 1–2 分钟内重新发布。仅本地未推送的误改：`git restore --source=HEAD --staged --worktree .`（提交前慎用，会丢弃未提交改动）。

**回滚最近一次域名替换（`set-domain.py`）**：仅在最近一次执行 `set-domain.py` 尚未被 `--restore` 清理、且 `scripts/.set-domain-backup.json` 仍在时执行：

```bash
python scripts/set-domain.py --restore
```

若备份已不存在，改用 `git checkout HEAD -- sitemap.xml robots.txt *.html series/*.html photo/*.html` 恢复为上次提交的正式域名状态，或再运行一次 `python scripts/set-domain.py --force https://aricelliot.github.io/photo-portfolio`。

**回滚自定义域名**：在 `Settings → Pages → Custom domain` 清空并 Save，删除根目录 `CNAME` 文件后推送；DNS 记录由用户在 DNS 服务商处自行删除。

---

## 8. GitHub Actions 工作流（可选，当前纯静态不需要）

本站为**纯静态、零构建、零运行时依赖**（`build_*.py` 只是本地素材派生工具，生成结果已入库），推送 `main` 即由 GitHub Pages 直接发布，**不需要 GitHub Actions 工作流**。后续若引入构建步骤再考虑添加 `.github/workflows/deploy.yml`。
