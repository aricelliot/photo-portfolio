#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""上线域名一次性替换工具（纯 Python 标准库，单文件）。

作用范围仅限：sitemap.xml、robots.txt、全站所有 HTML 页面（根目录 + series/ + photo/）。
不改动 css/、js/、data/、assets/ 与 docs/ 下任何文件。

用法（在仓库根目录执行）：
    python scripts/set-domain.py https://<user>.github.io/<repo>   # 应用真实域名
    python scripts/set-domain.py example.com                       # 自定义域名（可省略 https://）
    python scripts/set-domain.py --check                           # 校验域名一致性
    python scripts/set-domain.py --restore                         # 从备份精确还原（可反复回滚）
    python scripts/set-domain.py --dry-run https://...             # 仅预览，不写文件

说明：
- 会同时为每页补齐/更新 <link rel="canonical"> 与 <meta property="og:url">，
  值 = <base_url>/<页面相对路径>，与 sitemap.xml 的 URL 完全一致。
- 会替换上述文件中所有 example.org 占位（含注释、sitemap、robots）。
- 会自动在 scripts/.set-domain-backup.json 保存原始内容，--restore 可逐字节还原。
- 不生成 og:image（需要真实分享图文件），不改写 JSON-LD 中的相对 URL（由前端按 content-plan §4.1 修复）。
"""

import argparse
import base64
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
BACKUP = ROOT / "scripts" / ".set-domain-backup.json"
PLACEHOLDER = "example.org"
HTML_FILES = lambda: sorted(
    p for p in ROOT.rglob("*.html")
    if ".git" not in p.parts and "docs" not in p.parts
)
TARGET_FILES = lambda: [ROOT / "sitemap.xml", ROOT / "robots.txt"] + HTML_FILES()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def normalize_domain(raw: str):
    """返回 (host, base_url)。base_url 不含末尾斜杠，可含 GitHub Pages 子路径。"""
    s = raw.strip()
    if not s:
        raise ValueError("域名不能为空")
    if "://" not in s:
        s = "https://" + s
    u = urlparse(s)
    if u.scheme != "https" or not u.netloc or u.query or u.fragment:
        raise ValueError("请提供 https:// 开头的域名或完整 GitHub Pages 地址，例如 https://user.github.io/repo")
    host = u.netloc
    path = u.path.rstrip("/")
    if path and not re.fullmatch(r"/[A-Za-z0-9._~!$&'()*+,;=:@/-]+", path):
        raise ValueError("路径部分包含非法字符: " + path)
    if "example.org" in host:
        raise ValueError("不能使用 RFC 2606 占位域名 example.org")
    return host, f"https://{host}{path}"


def page_url(base_url: str, page: Path) -> str:
    rel = page.relative_to(ROOT).as_posix()
    return f"{base_url}/{rel}"


def patch_html(text: str, base_url: str, page: Path) -> str:
    rel = page.relative_to(ROOT).as_posix()
    url = page_url(base_url, page)
    # 0. 若之前已替换过域名（非首次从 example.org 替换），先把旧基址整体换成新基址（含 og:image / JSON-LD）
    m_c = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', text)
    if m_c and m_c.group(1).endswith(rel):
        old_base = m_c.group(1)[:-len(rel)].rstrip("/")
        if old_base and old_base != base_url:
            text = text.replace(old_base, base_url)
    # 1. 替换已有 example.org 占位（含注释、canonical、og:url 中的旧值）
    text = text.replace("https://" + PLACEHOLDER, base_url)
    text = text.replace(PLACEHOLDER, urlparse(base_url).netloc)
    text = text.replace(
        "<!-- og:image / canonical / og:url 待实际部署域名与真实分享图确认后补齐 -->",
        "<!-- og:image 待真实分享图确认后补齐 -->",
    )

    canonical = f'<link rel="canonical" href="{url}">'
    og_url = f'<meta property="og:url" content="{url}">'

    if '<link rel="canonical"' in text:
        text = re.sub(r'<link\s+rel="canonical"[^>]*>', canonical, text, count=1)
    else:
        # 插在 viewport 之后（若无则插在 <head> 之后）
        m = re.search(r'(<meta\s+name="viewport"[^>]*>\s*\n)', text)
        if m:
            text = text[:m.end()] + canonical + "\n" + text[m.end():]
        else:
            text = text.replace("<head>", "<head>\n" + canonical, 1)

    if '<meta property="og:url"' in text:
        text = re.sub(r'<meta\s+property="og:url"[^>]*>', og_url, text, count=1)
    else:
        text = text.replace('<meta property="og:type"', og_url + '\n<meta property="og:type"', 1)
        if og_url not in text:
            text = text.replace("</head>", og_url + "\n</head>", 1)
    return text


def patch_text(text: str, host: str, base_url: str) -> str:
    # 子路径基址迁移：把现有基址前缀（可能已含子路径）整体换为新基址前缀
    if "Sitemap:" in text:  # robots.txt
        m = re.search(r"Sitemap:\s*(https://[^\s/]+/(?:[^\s/]+/)*)sitemap\.xml", text)
    else:  # sitemap.xml
        m = re.search(r"<loc>(https://[^\s/]+/(?:[^\s/]+/)*)series/[^/\s\"<>]+\.html", text)
        if not m:  # 若当前 loc 无 series，退化为任意 loc 第一段目录
            m = re.search(r"<loc>(https://[^\s/]+/(?:[^\s/]+/)*)[^/\s\"<>]+\.html", text)
    if m and m.group(1).rstrip("/") != base_url:
        text = text.replace(m.group(1), base_url + "/")
    text = text.replace("https://" + PLACEHOLDER, base_url)
    return text.replace(PLACEHOLDER, host)


def apply_domain(raw: str, dry_run: bool = False, force: bool = False):
    host, base_url = normalize_domain(raw)
    if BACKUP.exists() and not force and not dry_run:
        raise RuntimeError(f"已存在备份 {BACKUP.name}；请先执行 --restore 或加 --force 重新备份")

    files = TARGET_FILES()
    changed = []
    backup = {}
    for p in files:
        orig = p.read_bytes()
        text = orig.decode("utf-8")
        if p.suffix == ".html":
            new = patch_html(text, base_url, p)
        else:
            new = patch_text(text, host, base_url)
        if new != text:
            changed.append(p.relative_to(ROOT).as_posix())
        backup[p.relative_to(ROOT).as_posix()] = base64.b64encode(orig).decode("ascii")

    print(f"目标域名: {base_url} (host={host})")
    print(f"扫描文件: {len(files)}（sitemap.xml + robots.txt + {len(HTML_FILES())} 个 HTML）")
    print(f"将修改文件: {len(changed)}")
    for c in changed:
        print("  -", c)
    if dry_run:
        print("[dry-run] 未写入任何文件")
        return 0

    BACKUP.write_text(json.dumps({
        "version": 1,
        "domain": base_url,
        "files": backup,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        new = patch_html(p.read_bytes().decode("utf-8"), base_url, p) if p.suffix == ".html" \
            else patch_text(p.read_bytes().decode("utf-8"), host, base_url)
        p.write_bytes(new.encode("utf-8"))
    print(f"完成。备份已存至 {BACKUP.relative_to(ROOT).as_posix()}，可用 --restore 精确还原。")
    return 0


def restore():
    if not BACKUP.exists():
        raise RuntimeError("未找到备份文件，无法还原")
    data = json.loads(BACKUP.read_text(encoding="utf-8"))
    for rel, b64 in data["files"].items():
        (ROOT / rel).write_bytes(base64.b64decode(b64))
    BACKUP.unlink()
    print(f"已从备份精确还原 {len(data['files'])} 个文件（原域名 {data.get('domain')}），备份已删除。")
    return 0


def check():
    files = TARGET_FILES()
    leftovers = []
    missing = []
    for p in files:
        text = p.read_text(encoding="utf-8")
        if re.search(r'(?<![A-Za-z0-9.-])' + re.escape(PLACEHOLDER) + r'(?![A-Za-z0-9.-])', text):
            leftovers.append(p.relative_to(ROOT).as_posix())
        if p.suffix == ".html" and ('<link rel="canonical"' not in text or '<meta property="og:url"' not in text):
            missing.append(p.relative_to(ROOT).as_posix())
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    locs = re.findall(r"<loc>(https?://[^<]+)</loc>", sitemap)
    rmap = re.findall(r"^Sitemap:\s*(\S+)", robots, re.M)
    # 提取公共基址（含子路径）：取首个 loc 去掉末尾 series/photo/index 相对路径
    m0 = re.match(r"^(https?://[^/]+/(?:[^/]+/)?)(?:series/|photo/|index\.html)", locs[0]) if locs else None
    base = m0.group(1).rstrip("/") if m0 else ""
    bad_prefix = [u for u in locs if not u.startswith(base + "/") or base + "//" in u]
    bad_canon = []
    for p in HTML_FILES():
        t = p.read_text(encoding="utf-8")
        m = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', t)
        if not m or m.group(1) != f"{base}/{p.relative_to(ROOT).as_posix()}":
            bad_canon.append(p.relative_to(ROOT).as_posix())
    ok = (not leftovers and not missing and bool(base) and not bad_prefix and not bad_canon
          and rmap == [f"{base}/sitemap.xml"])
    print(f"扫描 {len(files)} 个文件；残留 example.org={len(leftovers)}；缺 canonical/og:url={len(missing)}")
    print(f"统一基址={base}，robots Sitemap={rmap}，canonical 不一致={len(bad_canon)}，sitemap 前缀异常={len(bad_prefix)}")
    print("CHECK:", "PASS" if ok else "FAIL")
    if leftovers:
        print("  残留文件:", leftovers[:10])
    if missing:
        print("  缺失标签文件:", missing[:10])
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="一次性替换全站部署域名并可精确还原")
    ap.add_argument("domain", nargs="?", help="真实域名或 GitHub Pages 完整地址")
    ap.add_argument("--check", action="store_true", help="校验域名一致性")
    ap.add_argument("--restore", action="store_true", help="从备份还原")
    ap.add_argument("--dry-run", action="store_true", help="仅预览，不写文件")
    ap.add_argument("--force", action="store_true", help="覆盖已有备份")
    args = ap.parse_args()
    try:
        if args.restore:
            return restore()
        if args.check:
            return check()
        if not args.domain:
            ap.error("请提供 domain，或使用 --check / --restore")
        return apply_domain(args.domain, dry_run=args.dry_run, force=args.force)
    except (ValueError, RuntimeError) as e:
        print("ERROR:", e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
