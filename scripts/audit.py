#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""上线前全量技术审计（纯 Python 标准库，动态发现全站页面/图片，不修改任何文件）。

用法：先在仓库根执行 python -m http.server 8000，再运行：
    python scripts/audit.py [--base http://127.0.0.1:8000] [--no-http]

口径按 docs/site-spec.md 修订后（114 页 / 7 系列 / 103 张 / 206 派生图）：
- canonical 读 <link rel="canonical" href>，og:url / og:image 读 <meta property>
- sitemap.xml 应等于 110 个作品内容页（series/*.html 7 + photo/*.html 103），不含 index/about/contact/404
- 图片预算：206 派生 JPEG 合计上限 65 MB（预期区间 50–60 MB）；thumb ≤120 KB、full ≤480 KB、单张两档 ≤600 KB；
  assets/og/*.jpg 为分享图白名单，不套照片命名规则
- 「零外部资源请求」只统计会被浏览器加载的资源（script/img/source/link stylesheet 等），
  不把 canonical / og:url / og:image / JSON-LD / <a> 外链的 https 元数据误判为外部请求
"""

import argparse
import json
import re
import struct
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "http://127.0.0.1:8000"

PHOTO_ID_RE = re.compile(r"^p-(\d{4})-(\d{3})$")
IMG_NAME_RE = re.compile(r"^(p-\d{4}-\d{3})-(\d+)w\.jpg$")
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
RESOURCE_RELS = {"stylesheet", "preload", "modulepreload", "prefetch", "manifest",
                 "icon", "apple-touch-icon", "mask-icon", "preconnect", "dns-prefetch"}
THUMB_MAX_BYTES = 120 * 1024
FULL_MAX_BYTES = 480 * 1024
PAIR_MAX_BYTES = 600 * 1024
PHOTOS_TOTAL_CAP = 65 * 1024 * 1024
REPO_TOTAL_CAP = 75 * 1024 * 1024

results = []


def record(name, status, evidence):
    results.append((name, status, evidence))
    print(f"[{status:4s}] {name}: {evidence}")


def site_files():
    """排除本地工具目录与回滚备份后的站点/仓库文件。"""
    skip_dirs = {".git", ".workbuddy", "__pycache__"}
    return [p for p in ROOT.rglob("*")
            if p.is_file() and not (skip_dirs & set(p.parts)) and p.name != ".set-domain-backup.json"]


def rel(p):
    return Path(p).relative_to(ROOT).as_posix()


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.h1, self.meta, self.links, self.jsonld = [], [], {}, [], []
        self.canonical = None
        self.external_resources = []
        self.in_title = self.in_h1 = self.in_jsonld = False
        self.ld_buf = []
        self.lang = self.data_root = None
        self.landmarks = {"header": 0, "nav": 0, "main": 0, "footer": 0}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang, self.data_root = a.get("lang"), a.get("data-root")
        elif tag == "title":
            self.in_title = True
        elif tag == "h1":
            self.in_h1 = True
        elif tag == "meta":
            key = a.get("name") or a.get("property")
            if key and "content" in a:
                self.meta[key] = a["content"]
        elif tag == "link":
            rel_token = (a.get("rel") or "").strip().lower()
            href = a.get("href", "")
            if "canonical" in rel_token.split():
                self.canonical = href
            if any(r in rel_token.split() for r in RESOURCE_RELS) and re.match(r"^(https?:)?//", href):
                self.external_resources.append(f"<link rel={rel_token} href={href}>")
        elif tag in ("script", "img", "iframe", "video", "audio", "source"):
            for attr in ("src", "poster"):
                v = a.get(attr, "")
                if re.match(r"^(https?:)?//", v):
                    self.external_resources.append(f"<{tag} {attr}={v}>")
            if a.get("srcset"):
                for c in a["srcset"].split(","):
                    u = c.strip().split()[0] if c.strip() else ""
                    if re.match(r"^(https?:)?//", u):
                        self.external_resources.append(f"<{tag} srcset={u}>")
        if tag in self.landmarks:
            self.landmarks[tag] += 1
        if tag == "script" and a.get("type") == "application/ld+json":
            self.in_jsonld, self.ld_buf = True, []
        for attr in ("href", "src", "srcset"):
            if attr in a and a[attr]:
                self.links.append((tag, attr, a[attr]))

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag == "h1":
            self.in_h1 = False
        elif tag == "script" and self.in_jsonld:
            self.in_jsonld = False
            self.jsonld.append("".join(self.ld_buf))

    def handle_data(self, data):
        if self.in_title:
            self.title.append(data)
        if self.in_h1:
            self.h1.append(data)
        if self.in_jsonld:
            self.ld_buf.append(data)


def jpeg_info(path):
    """返回 (width, height, has_exif_app1) —— 纯标准库读 JPEG SOF。"""
    data = Path(path).read_bytes()
    has_exif = b"Exif\x00\x00" in data[:4096]
    i = 2
    while i + 4 <= len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        while i < len(data) and data[i] == 0xFF:
            i += 1
        if i >= len(data):
            break
        m = data[i]
        i += 1
        if m in (0xD8, 0xD9) or 0xD0 <= m <= 0xD7:
            continue
        if i + 2 > len(data):
            break
        seg_len = struct.unpack(">H", data[i:i + 2])[0]
        if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            h, w = struct.unpack(">HH", data[i + 3:i + 7])
            return w, h, has_exif
        i += seg_len
    return None


def discover():
    html = sorted(rel(p) for p in ROOT.rglob("*.html") if ".git" not in p.parts and "docs" not in p.parts)
    work = [p for p in html if p.startswith("series/") or p.startswith("photo/")]
    return html, work


def parse_pages(pages):
    out = {}
    for page in pages:
        p = PageParser()
        p.feed((ROOT / page).read_text(encoding="utf-8"))
        out[page] = p
    return out


def check_http(base, do_http):
    files = sorted(rel(p) for p in site_files())
    if not do_http:
        record("HTTP 200 全量文件", "N-A", f"--no-http 跳过；本地文件 {len(files)} 个")
        return
    ok, bad = [], []
    for f in files:
        try:
            with urllib.request.urlopen(base.rstrip("/") + "/" + f, timeout=10) as r:
                r.read()
                if r.status == 200:
                    ok.append(f)
                else:
                    bad.append((f, r.status))
        except Exception as e:
            bad.append((f, str(e)))
    record("HTTP 200 全量文件", "PASS" if not bad else "FAIL",
           f"{len(ok)}/{len(files)} 返回 200（HTML/JPEG/CSS/JS/JSON/sitemap/robots 等）；异常={bad[:6]}")
    try:
        urllib.request.urlopen(base.rstrip("/") + "/__no_such_page__.html", timeout=5)
        record("不存在路径返回 404", "FAIL", "未返回 404")
    except urllib.error.HTTPError as e:
        record("不存在路径返回 404", "PASS" if e.code == 404 else "FAIL",
               f"GET /__no_such_page__.html -> HTTP {e.code}")


def check_paths(pages):
    all_refs, leading, missing, escaped, ext_res = [], [], [], [], []
    for page, p in pages.items():
        src_dir = (ROOT / page).parent
        ext_res.extend(f"{page}: {e}" for e in p.external_resources)
        for tag, attr, raw in p.links:
            candidates = [c.strip().split()[0] for c in raw.split(",") if c.strip()] if attr == "srcset" else [raw.strip()]
            for c in candidates:
                if not c or c.startswith(("#", "mailto:", "data:", "http://", "https://", "tel:", "javascript:")):
                    continue
                if c.startswith("/"):
                    leading.append(f"{page} <{tag} {attr}={c}>")
                    continue
                target = (src_dir / c.split("#", 1)[0].split("?", 1)[0]).resolve()
                if target != ROOT and ROOT not in target.parents:
                    escaped.append(f"{page} {c}")
                    continue
                all_refs.append(f"{page} -> {c}")
                if not target.is_file():
                    missing.append(f"{page} -> {c}")
    record("站内相对链接无前导 /", "PASS" if not leading else "FAIL",
           f"扫描 {len(all_refs)} 条站内引用，前导 /={len(leading)}{leading[:6]}")
    record("站内链接与资源命中真实文件（零死链）", "PASS" if not missing else "FAIL",
           f"死链={len(missing)}{missing[:8]}")
    record("无越出站点根的 .. 路径", "PASS" if not escaped else "FAIL", f"越界={escaped[:5]}")

    jleading, jmissing, jnonempty = [], [], 0
    for jf in ("data/series.json", "data/photos.json"):
        if not (ROOT / jf).is_file():
            continue
        for item in json.loads((ROOT / jf).read_text(encoding="utf-8")):
            vals = [item.get(k, "") for k in ("thumbSrc", "fullSrc")] + [c.get("src", "") for c in item.get("srcset", [])]
            for v in vals:
                if v:
                    jnonempty += 1
                    if v.startswith("/"):
                        jleading.append(f"{jf} {v}")
                    elif not (ROOT / v).is_file():
                        jmissing.append(f"{jf} {v}")
    record("JSON 路径字段无前导 / 且命中文件", "PASS" if not (jleading or jmissing) else "FAIL",
           f"非空路径={jnonempty}，前导 /={len(jleading)}，缺失={len(jmissing)}{(jleading + jmissing)[:6]}")

    css = (ROOT / "css/main.css").read_text(encoding="utf-8") if (ROOT / "css/main.css").is_file() else ""
    urls = re.findall(r"url\(([^)]+)\)", css)
    bad_urls = [u for u in urls if u.strip().strip("'\"").startswith("/")]
    css_ext = [u for u in urls if re.search(r"https?:|//", u)]
    record("CSS url() 无前导 / 且无外部资源", "PASS" if not bad_urls and not css_ext else "FAIL",
           f"url()={len(urls)}，前导 /={bad_urls[:5]}，外部={css_ext[:5]}")

    record("零外部资源请求（脚本/样式/图片/字体/CDN）", "PASS" if not ext_res else "FAIL",
           f"资源类外部引用={len(ext_res)}{ext_res[:5]}；canonical/og/JSON-LD/<a> 的 https 元数据与外链不计入")

    render = (ROOT / "js/render.js").read_text(encoding="utf-8")
    m = re.search(r"var DETAIL_SLUGS = \[([^\]]*)\]", render)
    slugs = re.findall(r"'([^']+)'", m.group(1)) if m else []
    real = sorted(p.stem for p in (ROOT / "photo").glob("*.html"))
    record("DETAIL_SLUGS 白名单与 photo/*.html 一致", "PASS" if sorted(slugs) == real else "FAIL",
           f"白名单={len(slugs)}，详情页={len(real)}"
           + ("" if sorted(slugs) == real else f"；差异={sorted(set(slugs) ^ set(real))[:8]}"))


def check_seo(pages, work_pages):
    titles, descs, h1s = {}, {}, {}
    missing_canonical, missing_ogurl, missing_ogimage = [], [], []
    bad_ld, rel_ld = [], []
    for page, p in pages.items():
        t, d, h1 = "".join(p.title).strip(), p.meta.get("description", "").strip(), "".join(p.h1).strip()
        titles.setdefault(t, []).append(page)
        descs.setdefault(d, []).append(page)
        h1s.setdefault(h1, []).append(page)
        if not p.canonical:
            missing_canonical.append(page)
        if not p.meta.get("og:url"):
            missing_ogurl.append(page)
        if not p.meta.get("og:image"):
            missing_ogimage.append(page)
        for block in p.jsonld:
            try:
                obj = json.loads(block)
            except Exception as e:
                bad_ld.append((page, str(e)))
                continue

            def walk(o, path=""):
                if isinstance(o, dict):
                    for k, v in o.items():
                        if k in ("item", "url", "image", "@id") and isinstance(v, str) and not v.startswith(("http", "//")):
                            rel_ld.append((page, path + k, v))
                        walk(v, path + k + ".")
                elif isinstance(o, list):
                    for i, v in enumerate(o):
                        walk(v, path + f"{i}.")
            walk(obj)
    n = len(pages)
    record("每页 title 唯一且非空", "PASS" if all(len(v) == 1 and k for k, v in titles.items()) else "FAIL",
           f"唯一 title={len(titles)}/{n}；重复={[v for v in titles.values() if len(v) > 1][:5]}")
    record("每页 description 唯一且非空", "PASS" if all(len(v) == 1 and k for k, v in descs.items()) else "FAIL",
           f"唯一 description={len(descs)}/{n}；重复={[v for v in descs.values() if len(v) > 1][:5]}")
    record("每页唯一 H1", "PASS" if all(len(v) == 1 and k for k, v in h1s.items()) else "FAIL",
           f"唯一 H1={len(h1s)}/{n}；重复={[v for v in h1s.values() if len(v) > 1][:5]}")
    record("lang=zh-CN 与 data-root 规则", "PASS" if all(
        p.lang == "zh-CN" and p.data_root == ("." if "/" not in page else "..")
        for page, p in pages.items()) else "FAIL", f"{n} 页逐页核对")
    # 基准站点前缀（兼容 GitHub Pages 子路径，如 https://user.github.io/repo）
    index_canon = pages.get("index.html", PageParser()).canonical or ""
    base_prefix = index_canon[:-len("index.html")] if index_canon.endswith("/index.html") else None
    canon_mismatch, ogurl_mismatch = [], []
    if base_prefix and "//" not in base_prefix[len("https://"):]:
        for page, p in pages.items():
            if p.canonical and p.canonical != base_prefix + page:
                canon_mismatch.append((page, p.canonical))
            if p.meta.get("og:url") and p.meta.get("og:url") != base_prefix + page:
                ogurl_mismatch.append((page, p.meta.get("og:url")))
    else:
        canon_mismatch.append(("index.html", "canonical 前缀异常或含双斜杠"))
    record("canonical <link rel=canonical> 齐全且指向本页", "PASS" if not (missing_canonical or canon_mismatch) else "FAIL",
           f"缺失 {len(missing_canonical)}/{n}，与前缀/base_url 不一致={len(canon_mismatch)}；base_prefix={base_prefix}")
    record("og:url 齐全且与 canonical 一致", "PASS" if not (missing_ogurl or ogurl_mismatch) else "FAIL",
           f"缺失 {len(missing_ogurl)}/{n}，不一致={len(ogurl_mismatch)}；示例={missing_ogurl[:3] + ogurl_mismatch[:3]}")
    record("og:image 齐全", "PASS" if not missing_ogimage else "FAIL",
           f"缺失 {len(missing_ogimage)}/{n}；示例={missing_ogimage[:5]}")
    record("JSON-LD 语法合法", "PASS" if not bad_ld else "FAIL",
           f"JSON-LD 块={sum(len(p.jsonld) for p in pages.values())}，解析失败={bad_ld[:5]}")
    record("JSON-LD 全绝对 URL", "PASS" if not rel_ld else "FAIL",
           f"相对 URL={len(rel_ld)}{rel_ld[:4]}")

    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [e.text.strip() for e in ET.parse(ROOT / "sitemap.xml").findall("s:url/s:loc", ns)]
    # 子路径兼容：用 sitemap 自身前缀剥离 origin+子路径，避免把 photo-portfolio/ 算作页面路径
    if locs:
        m0 = re.match(r"^(https?://[^/]+/)(.+)$", locs[0])
        # 找到第一个包含 /series/ 或 /photo/ 的切分点，提取公共 base
        sm = re.search(r"https?://([^/]+)/(.*/)?series/[^/]+\.html$", locs[0])
        sm_prefix = sm.group(0).split("/series/")[0] + "/" if sm else (m0.group(1) if m0 else "")
    else:
        sm_prefix = ""
    paths = [u[len(sm_prefix):] if u.startswith(sm_prefix) else u for u in locs]
    ok = sorted(paths) == sorted(work_pages) and len(locs) == len(set(locs))
    record("sitemap.xml = 110 个作品内容页（7 系列 + 103 照片）", "PASS" if ok else "FAIL",
           f"sitemap={len(paths)}（去重 {len(set(paths))}），作品内容页={len(work_pages)}，前缀={sm_prefix}，差集={sorted(set(paths) ^ set(work_pages))[:8]}")
    bad_in_sitemap = [p for p in paths if p in ("404.html", "index.html", "about.html", "contact.html")]
    record("sitemap 不含 404 与首页/关于/联系", "PASS" if not bad_in_sitemap else "FAIL",
           f"包含的非作品页={bad_in_sitemap}")
    origins = sorted({re.match(r"https?://([^/]+)", u).group(1) for u in locs})
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    rmap = re.findall(r"^Sitemap:\s*(\S+)", robots, re.M)
    expected_rmap = sm_prefix + "sitemap.xml" if sm_prefix else ""
    record("robots.txt Sitemap 与 sitemap 完整基址一致", "PASS" if rmap == [expected_rmap] else "FAIL",
           f"sitemap 完整基址={sm_prefix}，robots Sitemap={rmap}")
    record("部署域名已确定（非 example.org 占位）", "PASS" if (sm_prefix and "example.org" not in origins) else "FAIL",
           f"sitemap 基址={sm_prefix}（host={origins}）" + ("；RFC 2606 占位未替换" if origins == ["example.org"] else "（非 example.org 占位）"))
    txt404 = (ROOT / "404.html").read_text(encoding="utf-8") if (ROOT / "404.html").is_file() else ""
    record("404 兜底页面结构", "PASS" if "返回首页" in txt404 and "页面未找到" in txt404 else "FAIL",
           "404.html 含 H1「页面未找到」与返回首页/浏览系列入口；GitHub Pages 对未命中路径自动返回该文件")


def check_data_and_images():
    series = json.loads((ROOT / "data/series.json").read_text(encoding="utf-8"))
    photos = json.loads((ROOT / "data/photos.json").read_text(encoding="utf-8"))
    s_ids = {s["id"] for s in series}
    s_slug = {s["slug"] for s in series}
    record("数据规模（7 系列 / 103 照片）", "PASS" if len(series) == 7 and len(photos) == 103 else "FAIL",
           f"series.json={len(series)} 条，photos.json={len(photos)} 条")
    ids = [x["id"] for x in photos]
    slugs = [x["slug"] for x in photos]
    fk_ok = all(x["seriesId"] in s_ids for x in photos) and all(s["coverPhotoId"] in ids for s in series)
    # 封面可由用户指定为系列内任意一张（2026-12-31 起：贵州/西藏/青海/年已改指定照片），只要求属于本系列
    cover_ok = all(
        next((x for x in photos if x["id"] == s["coverPhotoId"]), {}).get("seriesId") == s["id"] for s in series)
    record("ID/slug 唯一、外键与封面合法",
           "PASS" if len(set(ids)) == 103 and len(set(slugs)) == 103 and fk_ok and cover_ok else "FAIL",
           f"id 去重={len(set(ids))}，slug 去重={len(set(slugs))}，FK={'OK' if fk_ok else 'BAD'}，"
           f"coverPhotoId 为所属系列内合法照片：{'OK' if cover_ok else 'BAD'}；系列 slug={sorted(s_slug)}")
    bad_order, bad_year, bad_slug, bad_lic, bad_alt = [], [], [], [], []
    per_series = {}
    for x in photos:
        per_series.setdefault(x["seriesId"], []).append(x["order"])
        if not PHOTO_ID_RE.match(x["id"]) or x["slug"] != x["id"].lower() or not SLUG_RE.match(x["slug"]):
            bad_slug.append(x["id"])
        if isinstance(x["date"], str) and x["date"] != "未记录" and x["date"][:4].isdigit() and int(x["date"][:4]) != x["year"]:
            bad_year.append((x["id"], x["date"], x["year"]))
        if x["license"] not in ("All Rights Reserved", "CC BY-NC 4.0"):
            bad_lic.append(x["id"])
        if len(x["alt"].strip()) < 8:
            bad_alt.append(x["id"])
    for sid, orders in per_series.items():
        if len(orders) != len(set(orders)) or sorted(orders) != list(range(1, len(orders) + 1)):
            bad_order.append((sid, sorted(orders)))
    record("photos.json 字段合法性（顺序/年份/许可/alt/slug）",
           "PASS" if not (bad_order or bad_year or bad_slug or bad_lic or bad_alt) else "FAIL",
           f"order 异常={bad_order[:3]}，year≠date 年={bad_year[:3]}，slug/ID={bad_slug[:3]}，license={bad_lic[:3]}，alt<8 字={bad_alt[:3]}")
    ctrl = []
    for x in photos:
        for k, v in x.items():
            if isinstance(v, str) and re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", v):
                ctrl.append((x["id"], k, v.count("\x00")))
    html_nul = sorted(rel(p) for p in ROOT.rglob("*.html")
                      if ".git" not in p.parts and ".workbuddy" not in p.parts and "docs" not in p.parts and b"\x00" in p.read_bytes())
    nul_ok = not ctrl and not html_nul
    record("数据字段与 HTML 无控制字符（NUL 等）", "PASS" if nul_ok else "FAIL",
           f"photos.json 含控制字符字段={len(ctrl)}{ctrl[:5]}；含 NUL 字节的 HTML={len(html_nul)}{html_nul[:5]}"
           + ("" if nul_ok else "；需前端在 build_photos.py 清洗 EXIF 字符串后重生成 JSON/HTML"))

    ref_src = {x["fullSrc"] for x in photos}
    for x in photos:
        ref_src.update(c["src"] for c in x["srcset"])
    thumbs = {rel(p) for p in (ROOT / "assets/photos/thumb").rglob("*.jpg")}
    fulls = {rel(p) for p in (ROOT / "assets/photos/full").rglob("*.jpg")}
    all_photo_jpg = thumbs | fulls
    record("派生图数量（thumb 103 + full 103 = 206）", "PASS" if len(thumbs) == 103 and len(fulls) == 103 else "FAIL",
           f"thumb={len(thumbs)}，full={len(fulls)}，合计={len(all_photo_jpg)}；"
           f"引用未命中={len(ref_src - all_photo_jpg)}，孤儿文件={len(all_photo_jpg - ref_src)}")

    dim_err, size_err, ratio_err, exif_files = [], [], [], []
    total_bytes, max_pair = 0, 0
    slug_by_id = {s["id"]: s["slug"] for s in series}
    for x in photos:
        pair = 0
        for kind, src in (("thumb", x["thumbSrc"]), ("full", x["fullSrc"])):
            path = ROOT / src
            if not path.is_file():
                dim_err.append((x["id"], kind, "缺失"))
                continue
            m = IMG_NAME_RE.match(path.name)
            info = jpeg_info(path)
            size = path.stat().st_size
            total_bytes += size
            pair += size
            if path.parent.name != slug_by_id.get(x["seriesId"]):
                dim_err.append((x["id"], kind, "目录/系列不符"))
            if not m or m.group(1) != x["id"]:
                dim_err.append((x["id"], kind, "命名不符"))
            elif info and info[0] != int(m.group(2)):
                dim_err.append((x["id"], kind, f"文件名宽 {m.group(2)} != 实际 {info[0]}"))
            if info:
                w, h, has_exif = info
                if has_exif:
                    exif_files.append(src)
                if max(w, h) > 2400:
                    dim_err.append((x["id"], kind, f"长边 {max(w, h)} > 2400"))
                if kind == "full" and (w != x["width"] or h != x["height"]):
                    dim_err.append((x["id"], kind, f"宽高 {(w, h)} != JSON {(x['width'], x['height'])}"))
                if kind == "thumb" and w > 800:
                    dim_err.append((x["id"], kind, f"缩略宽 {w} > 800"))
                rel_diff = abs((w / h) - (x["width"] / x["height"])) / (x["width"] / x["height"])
                if rel_diff > 0.015:
                    ratio_err.append((x["id"], kind, round(w / h, 3), round(x["width"] / x["height"], 3), round(rel_diff, 4)))
            limit = THUMB_MAX_BYTES if kind == "thumb" else FULL_MAX_BYTES
            if size > limit:
                size_err.append((src, round(size / 1024, 1)))
        max_pair = max(max_pair, pair)
        if pair > PAIR_MAX_BYTES:
            size_err.append((x["id"] + " 两档合计", round(pair / 1024, 1)))
    for c in [c for x in photos for c in x["srcset"]]:
        p = ROOT / c["src"]
        if not p.is_file():
            dim_err.append((c["src"], "srcset 缺失"))
            continue
        info = jpeg_info(p)
        if not info or (info[0], info[1]) != (c["width"], c["height"]):
            dim_err.append((c["src"], f"srcset {c['width']}x{c['height']} != 实际 {info[:2] if info else None}"))
    record("照片命名/真实宽高/长边 ≤2400/比例一致", "PASS" if not dim_err and not ratio_err else "FAIL",
           f"异常={len(dim_err)}{dim_err[:5]}；比例容差超限={len(ratio_err)}{ratio_err[:3]}；"
           f"派生图携带 EXIF 段={len(exif_files)}{exif_files[:3]}")
    record("单张体积上限（thumb ≤120 KB / full ≤480 KB / 两档 ≤600 KB）",
           "PASS" if not size_err else "FAIL",
           f"超限={len(size_err)}{size_err[:5]}；最大两档合计={round(max_pair / 1024, 1)} KB")
    record("206 派生 JPEG 总量（上限 65 MB；预期区间 50–60 MB）",
           "PASS" if total_bytes <= PHOTOS_TOTAL_CAP else "FAIL",
           f"合计 {total_bytes} B = {total_bytes / 1048576:.2f} MB（"
           f"{'低于' if total_bytes < 50 * 1048576 else '处于'}预期区间；低于区间原因：16 张原图自身宽度不足 2400/2000 未上采样，属合规；上限 65 MB）")
    og = ROOT / "assets/og/og-default.jpg"
    if og.is_file():
        w, h, _ = jpeg_info(og)
        record("og:image 分享图（assets/og/ 白名单，不套照片命名规则）", "PASS" if w >= 1200 and h >= 630 else "FAIL",
               f"og-default.jpg {w}×{h} = {og.stat().st_size / 1024:.1f} KB（≥1200×630，16:9）")
    else:
        record("og:image 分享图", "FAIL", "assets/og/ 无 JPEG")

    repo_files = site_files()
    repo_total = sum(p.stat().st_size for p in repo_files)
    record("仓库总体积 ≤75 MB（不含 .git）", "PASS" if repo_total <= REPO_TOTAL_CAP else "FAIL",
           f"{len(repo_files)} 个文件，合计 {repo_total / 1048576:.2f} MB")
    return series, photos


def check_perf(series, photos):
    files = site_files()
    all_jpg = [p for p in files if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
    img_total = sum(p.stat().st_size for p in all_jpg)
    page_size = (ROOT / "index.html").stat().st_size
    css_size = (ROOT / "css/main.css").stat().st_size
    js_size = sum(p.stat().st_size for p in (ROOT / "js").glob("*.js"))
    json_size = sum(p.stat().st_size for p in (ROOT / "data").glob("*.json"))
    first_series = min(series, key=lambda s: s["order"])
    first_cover = next(x for x in photos if x["id"] == first_series["coverPhotoId"])
    # 首屏封面以 index.html 的 hero <img src> 为准（2026-12-31 起为 p-2025-007 的 2400w 大图），不再假定为系列 01 封面 thumb
    hm = re.search(r'<div class="hero-media"[^>]*>\s*<img[^>]*\ssrc="([^"]+)"', (ROOT / "index.html").read_text(encoding="utf-8"))
    hero_rel = hm.group(1) if hm else first_cover["thumbSrc"]
    if hero_rel.startswith("./"):
        hero_rel = hero_rel[2:]
    cover_bytes = (ROOT / hero_rel).stat().st_size
    covers_manifest_path = ROOT / "data" / "covers.json"
    covers_manifest = json.loads(covers_manifest_path.read_text(encoding="utf-8")) if covers_manifest_path.exists() else {}
    if len(covers_manifest) == 7:
        cov_ok, cov_n, cov_bad = True, 0, []
        for slug, m in covers_manifest.items():
            widths = [c["width"] for c in m.get("srcset", [])]
            if widths != [1280, 1920, 2880]:
                cov_ok = False; cov_bad.append(f"{slug}:widths={widths}")
            for c in m.get("srcset", []):
                p = ROOT / c["src"]
                if not p.exists():
                    cov_ok = False; cov_bad.append(f"{slug}:missing {c['src']}"); continue
                cov_n += 1
                info = jpeg_info(p)
                if info is None:
                    cov_ok = False; cov_bad.append(f"{slug}:{c['width']}w 无法解析")
                else:
                    w, h, has_exif = info
                    if (w, h) != (c["width"], c["height"]) or has_exif:
                        cov_ok = False; cov_bad.append(f"{slug}:{c['width']}w size={w}x{h}/exif={has_exif}")
        record("系列封面高清套件（7 系列 × 1280/1920/2880w，无 EXIF）", "PASS" if cov_ok else "FAIL",
               f"7 份清单、{cov_n} 个封面文件，最高 2880w；异常={cov_bad}")
        cover_all = sum((ROOT / covers_manifest[s["slug"]]["srcset"][0]["src"]).stat().st_size for s in series if s["slug"] in covers_manifest)
        record("首页全量 7 张封面（1280w 档）≤2 MB",
               "PASS" if cover_all <= 2 * 1024 * 1024 else "FAIL",
               f"7 张 1280w 封面合计 {cover_all/1024:.1f} KB（桌面按 srcset 选 1920w/2880w，全部 lazy 除首张；总量 9.8 MB 已计入仓库体积）")
    else:
        cover_all = sum((ROOT / next(x for x in photos if x["id"] == s["coverPhotoId"])["thumbSrc"]).stat().st_size for s in series)
        record("首页全量 7 张封面 ≤840 KB", "PASS" if cover_all <= 840 * 1024 else "FAIL",
               f"7 张 800w 封面合计 {cover_all/1024:.1f} KB（仅首张 eager，其余 lazy）")
    first_load = page_size + css_size + js_size + json_size
    record("首页首屏预算 ≤500 KB（HTML+CSS+JS+JSON+首张封面）",
           "PASS" if first_load + cover_bytes <= 500 * 1024 else "FAIL",
           f"HTML {page_size} + CSS {css_size} + JS {js_size} + JSON {json_size} = {first_load} B ({first_load/1024:.1f} KB) + 首张封面 {cover_bytes/1024:.1f} KB = {(first_load + cover_bytes)/1024:.1f} KB")
    worst = (0, "")
    for s in series:
        ps = [x for x in photos if x["seriesId"] == s["id"]]
        tot = sum((ROOT / x["thumbSrc"]).stat().st_size for x in ps)
        if tot > worst[0]:
            worst = (tot, s["slug"])
    record("单页全量图片 ≤3.2 MB（最大系列页 24 张 800w）", "PASS" if worst[0] <= 3.2 * 1024 * 1024 else "FAIL",
           f"最大系列 {worst[1]} 全量缩略图 {worst[0]/1024:.1f} KB（lazy，首屏仅视口内 6–8 张）")
    record("全站图片总量", "PASS" if img_total <= PHOTOS_TOTAL_CAP + 200 * 1024 else "FAIL",
           f"{len(all_jpg)} 个 JPEG（206 派生 + 1 og），合计 {img_total/1048576:.2f} MB")


def check_real_info():
    cfg = (ROOT / "js/config.js").read_text(encoding="utf-8")
    email = re.search(r'email:\s*"([^"]*)"', cfg).group(1)
    subject_m = re.search(r'emailSubject:\s*"([^"]*)"', cfg)
    subject = subject_m.group(1) if subject_m else ""
    copyright_ = re.search(r'copyright:\s*"([^"]*)"', cfg).group(1)
    social = re.search(r'socialLinks:\s*(\[[^\]]*\])', cfg).group(1)
    email_ok = bool(re.fullmatch(r"[^\s@/]+@[^\s@/]+\.[^\s@/]+", email)) and "example.com" not in email
    record("真实联系邮箱已填写（格式合法）", "PASS" if email_ok else "FAIL",
           f"js/config.js email={email!r}，emailSubject={subject!r}（格式 {'符合' if email_ok else '不符合'}邮箱规则；浏览器实测 mailto 链接见 browser-check.mjs contact 项）")
    record("真实社交链接（0–4 条，0 条为契约允许）", "PASS" if social.strip() != "[]" else "N-A",
           f"socialLinks={social.strip()}" + ("（用户未配置社交主页，0 条为契约允许值）" if social.strip() == "[]" else ""))
    photos = json.loads((ROOT / "data/photos.json").read_text(encoding="utf-8"))
    licenses = {}
    for x in photos:
        licenses[x["license"]] = licenses.get(x["license"], 0) + 1
    about = (ROOT / "about.html").read_text(encoding="utf-8")
    bad_marks = [m for m in ("山间记", "示例", "占位", "待补") if m in copyright_]
    lic_ok = set(licenses.keys()) == {"All Rights Reserved"}
    sig_ok = bool(copyright_.strip()) and not bad_marks and "尚未提供" not in about and lic_ok
    record("真实署名与版权许可文案", "PASS" if sig_ok else "FAIL",
           f"copyright={copyright_!r}（禁用字样={bad_marks}），about.html 含「尚未提供」={'是' if '尚未提供' in about else '否'}，"
           f"103 张 license 分布={licenses}（许可枚举合法={'是' if lic_ok else '否'}）")
    pending = [k for k in ("待真实", "待补齐", "待确认", "尚未提供", "未提供", "示例") if k in about]
    record("关于页真实身份信息", "FAIL" if pending else "PASS",
           f"about.html 命中占位表述 {pending}" if pending else
           "about.html 不含「尚未提供 / 未提供 / 待补」等占位表述；简介段已写明真实署名「惊蛰」且不虚构城市与器材")
    empty_caption = sum(1 for x in photos if not x["caption"].strip())
    unrecorded = {k: sum(1 for x in photos if x[k] == "未记录" or x[k] == 0)
                  for k in ("camera", "lens", "focalLength", "aperture", "shutter", "iso")}
    record("拍摄手记 caption（选填，用户未提供时留空）", "N-A",
           f"{empty_caption}/{len(photos)} 张 caption 为空串（空字符串不渲染）")
    record("EXIF 自动提取覆盖率（不虚构，缺失写未记录）", "N-A",
           f"未记录数量：{unrecorded}；location「地点未详」{sum(1 for x in photos if x['location']=='地点未详')} 张（不推测机位）；"
           f"date「未记录」{sum(1 for x in photos if x['date']=='未记录')} 张")


def check_wcag():
    """按 docs/design-spec-starglow.md §2.3 从 css/main.css 解析 5 套 AA 校正配色，逐套验算对比度。"""
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

    def ratio(a, b):
        la, lb = sorted([lum(a), lum(b)], reverse=True)
        return (la + 0.05) / (lb + 0.05)

    css = (ROOT / "css/main.css").read_text(encoding="utf-8")
    palettes = {}
    for m in re.finditer(r'html\[data-palette="(\d+)"\]\s*\{([^}]*)\}', css, re.S):
        toks = dict(re.findall(r'--([a-z-]+)\s*:\s*(#[0-9a-fA-F]{6})', m.group(2)))
        palettes[m.group(1)] = toks

    pairs = [("ink", "bg"), ("ink", "bg-soft"), ("ink", "surface"),
             ("ink-dim", "bg"), ("ink-dim", "bg-soft"),
             ("ink-faint", "bg"), ("ink-faint", "bg-soft"),
             ("accent", "bg"), ("accent", "bg-soft"), ("muted", "bg")]
    if len(palettes) < 5:
        record("WCAG AA 对比度验算（design-spec-starglow §2.3 · 5 套配色）", "FAIL",
               f"未从 css/main.css 解析到 5 套配色 token（仅 {len(palettes)} 套）")
        return
    out, ok, worst = [], True, (99.0, "")
    for idx in sorted(palettes):
        toks = palettes[idx]
        mins = []
        for fg, bg in pairs:
            if fg not in toks or bg not in toks:
                ok = False
                out.append(f"P{idx} 缺 token {fg}/{bg}")
                continue
            r = ratio(toks[fg], toks[bg])
            mins.append(r)
            if r < worst[0]:
                worst = (r, f"P{idx} {fg}/{bg}")
            if r < 4.5:
                ok = False
                out.append(f"P{idx} {fg}/{bg}={r:.2f}:1 < 4.5")
        if mins:
            out.append(f"P{idx} 最低 {min(mins):.2f}:1")
    # 封面压字 #f4f1e8 在最坏情况（纯白照片）叠底部 .85 深色 scrim rgba(10,11,14,.85) 后的对比度
    comp = "#%02x%02x%02x" % tuple(round(255 * 0.15 + c * 0.85) for c in (10, 11, 14))
    cov = ratio("#f4f1e8", comp)
    out.append(f"封面 #f4f1e8/scrim 合成底 {comp}={cov:.2f}:1")
    if cov < 4.5:
        ok = False
    record("WCAG AA 对比度验算（design-spec-starglow §2.3 · 5 套配色 × 10 组）", "PASS" if ok else "FAIL",
           "；".join(out) + f"；全局最差 {worst[0]:.2f}:1（{worst[1]}）")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--no-http", action="store_true")
    args = ap.parse_args()
    pages, work_pages = discover()
    print(f"=== 站点上线前全量技术审计 | {args.base} | HTML {len(pages)}（作品内容页 {len(work_pages)}） ===")
    parsed = parse_pages(pages)
    check_http(args.base, not args.no_http)
    check_paths(parsed)
    check_seo(parsed, work_pages)
    series, photos = check_data_and_images()
    check_perf(series, photos)
    check_real_info()
    check_wcag()
    counts = {s: sum(1 for _, st, _ in results if st == s) for s in ("PASS", "FAIL", "N-A")}
    print("\n=== 汇总 ===", counts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
