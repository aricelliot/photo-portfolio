#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由 data/series.json 与 data/photos.json 生成全站 114 个静态 HTML、
sitemap.xml（110 个内容页）、robots.txt、assets/og/og-default.jpg，
并同步 js/render.js 的 DETAIL_SLUGS 白名单与展示文案常量。

TDK / H1 / 正文严格取自 docs/content-plan.md；视觉与无障碍遵循 docs/design-spec.md；
所有绝对 URL 使用站点基础地址 BASE（https://aricelliot.github.io/photo-portfolio）。

用法（仓库根执行）：
    python scripts/build_pages.py
    python scripts/build_pages.py --clean-legacy    # 同时移除占位期 7 个旧示例页
"""

import argparse
import html
import json
import re
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://aricelliot.github.io/photo-portfolio"
SITE_NAME = "惊蛰"
SITE_EN = "JINGZHE"

# content-plan.md §2.1 / §2.2 / §4.2 的展示文案常量（不写入 JSON 契约）
PRESENTATION = {
    "guilin": {
        "en": "GUILIN", "subtitle": "喀斯特峰林与漓江水面。",
        "location_overview": "桂林", "og_title": "桂林｜桂林摄影作品",
        "og_desc": "14 张，喀斯特峰林与漓江水面，附自动提取的拍摄参数。",
        "title": "桂林摄影作品：峰林与漓江",
        "h1": "桂林：14 张摄影作品",
        "description": "桂林摄影作品共 14 张，按 01–14 编号排列。每张附从 JPEG 自动提取的拍摄日期与机身、镜头、焦段、光圈、快门、ISO，可按参数对照阅读。",
        "lead": "本组以喀斯特峰林与漓江水面为主题，共 14 张，按 01–14 编号排列。地点统一记为「桂林」，不推测具体机位。",
    },
    "xizang": {
        "en": "XIZANG", "subtitle": "雪山与高原湖泊。",
        "location_overview": "西藏", "og_title": "西藏｜西藏风光摄影",
        "og_desc": "20 张，雪山与高原湖泊，附拍摄日期与 EXIF。",
        "title": "西藏风光摄影：雪山与高原湖泊",
        "h1": "西藏：20 张摄影作品",
        "description": "西藏风光摄影共 20 张，按 01–20 编号排列。每张附从 JPEG 自动提取的拍摄日期与六项拍摄参数，缺失显示「未记录」，可按参数逐张对照。",
        "lead": "本组以雪山与高原湖泊为主题，共 20 张，按 01–20 编号排列。地点统一记为「西藏」，不推测具体县市或景点。",
    },
    "qinghai": {
        "en": "QINGHAI", "subtitle": "雪山、草原与公路。",
        "location_overview": "青海", "og_title": "青海｜青海风光摄影",
        "og_desc": "17 张，雪山、草原与公路，附拍摄日期与 EXIF。",
        "title": "青海风光摄影：雪山草原与公路",
        "h1": "青海：17 张摄影作品",
        "description": "青海风光摄影共 17 张，按 01–17 编号排列。每张附从 JPEG 自动提取的拍摄日期与机身、镜头、焦段、光圈、快门、ISO，缺失显示「未记录」。",
        "lead": "本组以雪山、草原与公路为主题，共 17 张，按 01–17 编号排列。地点统一记为「青海」，不推测具体路线或地名。",
    },
    "guizhou": {
        "en": "GUIZHOU", "subtitle": "山水、瀑布与村寨。",
        "location_overview": "贵州", "og_title": "贵州｜贵州风光摄影",
        "og_desc": "12 张，山水、瀑布与村寨，附拍摄日期与 EXIF。",
        "title": "贵州风光摄影：山水瀑布与村寨",
        "h1": "贵州：12 张摄影作品",
        "description": "贵州风光摄影共 12 张，按 01–12 编号排列。每张附从 JPEG 自动提取的拍摄日期与六项拍摄参数，缺失显示「未记录」，便于按编号逐张对照。",
        "lead": "本组以山水、瀑布与村寨为主题，共 12 张，按 01–12 编号排列。地点统一记为「贵州」，不推测具体村寨或景区。",
    },
    "xiamen": {
        "en": "XIAMEN", "subtitle": "海岸与老城。",
        "location_overview": "厦门", "og_title": "厦门｜厦门风光摄影",
        "og_desc": "10 张，海岸与老城，附拍摄日期与 EXIF。",
        "title": "厦门风光摄影：海岸与老城",
        "h1": "厦门：10 张摄影作品",
        "description": "厦门风光摄影共 10 张，按 01–10 编号排列。每张附从 JPEG 自动提取的拍摄日期与六项拍摄参数，缺失显示「未记录」，可按参数对照阅读。",
        "lead": "本组以海岸与老城为主题，共 10 张，按 01–10 编号排列。地点统一记为「厦门」，不推测具体街区或海岸点。",
    },
    "sunrise-sunset": {
        "en": "SUNRISE · SUNSET", "subtitle": "一天里光最薄的那一段。",
        "location_overview": "地点未详", "og_title": "日出日落｜日出日落摄影",
        "og_desc": "6 张，一天里的光，附拍摄参数。",
        "title": "日出日落摄影：一天里的光",
        "h1": "日出日落：6 张日出与日落照片",
        "description": "日出日落摄影共 6 张，按 01–06 编号排列，地点未逐张标注。每张附从 JPEG 自动提取的拍摄日期与六项拍摄参数，便于对照光线与曝光设置。",
        "lead": "本组按日出与日落的光线主题归档，共 6 张，按 01–06 编号排列。文件夹未对应单一地点，地点统一记为「地点未详」。",
    },
    "nian": {
        "en": "YEAR", "subtitle": "年度精选：旅行、街景、人文与烟花。",
        "location_overview": "年度精选 · 旅行 / 街景 / 人文 / 烟花",
        "og_title": "年｜年度摄影精选",
        "og_desc": "24 张年度精选：旅行、街景、人文与烟花。",
        "title": "年度摄影精选：旅行与街景",
        "h1": "年：24 张年度精选",
        "description": "年度摄影精选共 24 张，收录旅行、街景、人文与烟花，不按单一地点归类。每张附自动提取的拍摄日期与六项 EXIF 参数，可按编号逐张查阅。",
        "lead": "本组是年度精选合集，共 24 张，收录旅行、街景、人文与烟花等画面，不按单一地点或纯风光归类，按 01–24 编号排列。地点统一记为「地点未详」。",
    },
}

ARCHIVE_NOTE = "标题采用中性编号，地点不推测；拍摄日期与 6 项拍摄参数由 JPEG 自动提取，缺失显示「未记录」。"
LEGACY_PAGES = [
    "series/guilin-landscape.html", "series/yunnan-dawn.html",
    "series/coast-long-exposure.html", "series/mountain-mist.html",
    "photo/longji-dawn-mist.html", "photo/guilin-karst-layers.html",
    "photo/valley-mist.html",
]


def esc(s):
    return html.escape(str(s), quote=True)


def pad2(n):
    return f"{n:02d}"


SIZES = {
    "grid": "(max-width: 719px) 100vw, 50vw",
    "cover": "(max-width: 719px) 100vw, 42vw",
    "full": "100vw",
}


def build_srcset(photo, prefix, mode):
    """与 js/data.js buildSrcset 同规则：grid/cover 取 width<=1200，full 取全部。"""
    candidates = sorted(photo["srcset"], key=lambda c: c["width"])
    max_w = None if mode == "full" else 1200
    picked = [c for c in candidates if max_w is None or c["width"] <= max_w]
    if not picked:
        return ""
    return ", ".join(f'{prefix}{c["src"]} {c["width"]}w' for c in picked)


def img_tag(photo, prefix, mode, eager=False, cls=None):
    """与 js/data.js buildImage 输出一致的 <img>（宽高/alt/srcset/sizes/loading）。"""
    src_rel = photo["fullSrc"] if mode == "full" else photo["thumbSrc"]
    attrs = [
        f'class="{cls}"' if cls else '',
        f'src="{prefix}{src_rel}"',
        f'srcset="{esc(build_srcset(photo, prefix, mode))}"',
        f'sizes="{SIZES[mode]}"',
        f'width="{photo["width"]}"',
        f'height="{photo["height"]}"',
        f'alt="{esc(photo["alt"])}"',
        f'loading="{"eager" if eager else "lazy"}"',
        f'decoding="{"sync" if eager else "async"}"',
        'fetchpriority="high"' if eager else '',
    ]
    return "<img " + " ".join(a for a in attrs if a) + ">"


def placeholder_html(slug):
    return ('<div class="photo-placeholder" role="img" aria-label="照片待补充">'
            '<span class="placeholder-tag">NO IMAGE</span>'
            f'<span class="placeholder-slug">{esc(slug)}</span></div>')


def year_text(s):
    if s["year"] == 0:
        return "年份未记录"
    return s["yearRange"] or str(s["year"])


def root_of(rel):
    return ".." if "/" in rel else "."


def asset(prefix, path):
    return f'{prefix}/{path}'


def fixed_head(rel, title, description, og_title, og_desc, og_type, ld_obj):
    root = root_of(rel)
    css_href = "./css/main.css" if root == "." else "../css/main.css"
    url = f"{BASE}/{rel}"
    og_image = f"{BASE}/assets/og/og-default.jpg"
    ld = json.dumps(ld_obj, ensure_ascii=False, indent=2)
    return f"""<!DOCTYPE html>
<html lang="zh-CN" data-root="{root}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(url)}">
<meta property="og:title" content="{esc(og_title)}">
<meta property="og:description" content="{esc(og_desc)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{esc(url)}">
<meta property="og:image" content="{esc(og_image)}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">
{ld}
</script>
<link rel="icon" href="data:,">
<link rel="stylesheet" href="{css_href}">
</head>
"""


def chrome(root, page, current_nav):
    href = "./" if root == "." else "../"
    current = f' aria-current="page"' if current_nav else ""
    return f"""<a class="skip-link" href="#main">跳到主要内容</a>

<header class="site-header" id="top">
  <div class="header-inner">
    <a class="site-brand" href="{href}index.html">
      <span class="brand-cn">{SITE_NAME}</span>
      <span class="brand-en">{SITE_EN}</span>
    </a>
    <button class="menu-toggle" id="menu-toggle" type="button" aria-controls="site-nav" aria-expanded="false" aria-label="菜单"></button>
    <nav class="site-nav" id="site-nav" aria-label="主导航">
      <a href="{href}index.html#series" data-nav="works"{' aria-current="page"' if current_nav == "works" else ""}>作品</a>
      <a href="{href}about.html" data-nav="about"{' aria-current="page"' if current_nav == "about" else ""}>关于</a>
      <a href="{href}contact.html" data-nav="contact"{' aria-current="page"' if current_nav == "contact" else ""}>联系</a>
    </nav>
  </div>
</header>
"""


def footer(root):
    href = "./" if root == "." else "../"
    return f"""<footer class="site-footer">
  <div class="footer-inner">
    <p class="footer-meta"><span id="footer-copyright">© 2026 {SITE_NAME}</span> ｜ 站内照片未经书面许可不得转载</p>
    <div class="footer-links">
      <a class="text-link" href="{href}contact.html">联系合作</a>
      <a class="text-link" href="{href}about.html">关于</a>
    </div>
  </div>
</footer>
<button class="back-to-top" id="back-to-top" type="button" aria-label="返回顶部" aria-hidden="true" tabindex="-1">↑</button>

<script src="{href}js/config.js"></script>
<script src="{href}js/data.js"></script>
<script src="{href}js/lightbox.js"></script>
<script src="{href}js/render.js"></script>
<script src="{href}js/nav.js"></script>
</body>
</html>
"""


def write(rel, content):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def gates_html(series, photos_by_series):
    total = len(series)
    parts = []
    for i, s in enumerate(series):
        pres = PRESENTATION[s["slug"]]
        group = photos_by_series.get(s["id"], [])
        cover = next((p for p in group if p["id"] == s["coverPhotoId"]), None)
        subtitle = pres["subtitle"] or s["subtitle"]
        ytext = year_text(s)
        if cover and cover["thumbSrc"]:
            visual = img_tag(cover, "./", "cover", eager=(i == 0),
                             cls="gate-cover-img first-cover" if i == 0 else "gate-cover-img")
        else:
            visual = placeholder_html(cover["slug"] if cover else s["slug"]) + \
                f'<p class="placeholder-series-title" aria-hidden="true">{esc(s["title"])}</p>'
        parts.append(
            f'    <a class="series-gate" id="gate-{pad2(s["order"])}" href="./series/{s["slug"]}.html" '
            f'aria-label="{esc(s["title"])}，进入系列 {pad2(s["order"])}">\n'
            f'      <div class="gate-visual">{visual}</div>\n'
            f'      <div class="gate-text">\n'
            f'        <p class="counter">{pad2(s["order"])} / {pad2(total)}</p>\n'
            f'        <h2 class="gate-title">{esc(s["title"])}</h2>\n'
            f'        <p class="gate-subtitle">{esc(subtitle)}</p>\n'
            f'        <p class="eyebrow">{esc(pres["en"])}</p>\n'
            f'        <p class="gate-meta">{esc(ytext)} · {len(group)} 张</p>\n'
            f'        <span class="gate-cta">进入 {pad2(s["order"])} {esc(s["title"])} '
            f'<span class="gate-cta-arrow" aria-hidden="true">→</span></span>\n'
            f'      </div>\n'
            f'    </a>')
    return "\n".join(parts)


def index_rows_html(series, photos_by_series):
    head = '<div class="index-head">' + "".join(
        f'<span class="index-cell">{label}</span>' for label in ["编号", "系列", "年份", "作品数", "地点概览"]
    ) + '</div>'
    rows = []
    for s in sorted(series, key=lambda x: (-x["year"], x["order"])):
        pres = PRESENTATION[s["slug"]]
        loc = pres["location_overview"]
        ytext = year_text(s)
        rows.append(
            f'<a class="index-row" href="./series/{s["slug"]}.html">'
            f'<span class="index-cell index-cell--num">{pad2(s["order"])}</span>'
            f'<span class="index-cell index-cell--series"><span class="index-series-name">{esc(s["title"])}</span>'
            f'<span class="index-series-meta">{esc(loc)} · {esc(ytext)}</span></span>'
            f'<span class="index-cell index-cell--year">{esc(ytext)}</span>'
            f'<span class="index-cell index-cell--count">{len(photos_by_series[s["id"]])} 张</span>'
            f'<span class="index-cell index-cell--location">{esc(loc)}</span></a>')
    return head + "\n        " + "\n        ".join(rows)


def build_home(series, photos, photos_by_series):
    rel = "index.html"
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": f"{BASE}/index.html#website", "name": SITE_NAME,
             "description": "个人摄影作品集，收录七个系列共 103 张照片，每张附自动提取的拍摄日期与 EXIF 参数。",
             "inLanguage": "zh-CN", "url": f"{BASE}/index.html"},
            {"@type": "Organization", "@id": f"{BASE}/index.html#organization",
             "name": SITE_NAME, "url": f"{BASE}/index.html"},
        ],
    }
    body = f"""<body data-page="home">
{chrome(".", rel, "works")}
<main class="site-main" id="main">
  <section class="hero" aria-labelledby="page-title">
    <div class="container hero-inner">
      <p class="eyebrow">{SITE_EN}</p>
      <h1 id="page-title">按七个系列阅读个人摄影作品集</h1>
      <p class="hero-lead">七个系列，共 103 张照片。桂林、西藏、青海、贵州、厦门按地点归档，另有日出日落与年度精选两组。</p>
      <div class="hero-actions">
        <button class="btn btn--primary" id="browse-series" type="button">浏览七个系列</button>
        <a class="text-link" href="./about.html">查看拍摄理念</a>
      </div>
      <p class="hero-scroll-hint">向下，01 / 07</p>
    </div>
  </section>

  <section class="series-gates" id="series-gates" aria-label="系列门" data-prerendered="true">
{gates_html(series, photos_by_series)}
  </section>

  <section class="index-section" id="series" aria-labelledby="index-title">
    <div class="container">
      <div class="section-head">
        <h2 id="index-title">全部作品索引</h2>
        <p class="eyebrow">INDEX</p>
      </div>
      <div class="index-table" id="series-index" data-prerendered="true">
        {index_rows_html(series, photos_by_series)}
      </div>
      <p class="index-note">共 103 张。年份按各张照片 EXIF 拍摄日期汇总（2024–2026），不逐组预设。</p>
      <div class="index-cta">
        <p class="prose">有画册、刊物或品牌用图需求，可以写信。</p>
        <a class="btn btn--primary" href="./contact.html">写一封邮件</a>
      </div>
    </div>
  </section>
</main>

{footer(".")}"""
    write(rel, fixed_head(rel, f"{SITE_NAME}｜个人摄影作品集",
        "个人摄影作品集，收录桂林、西藏、青海、贵州、厦门、日出日落与年度精选七个系列共 103 张照片，每张附自动提取的拍摄日期与 EXIF 参数。",
        f"{SITE_NAME}｜个人摄影作品集", "七个系列、103 张照片，按地点与年份归档，每张附 EXIF 参数。",
        "website", ld) + body)


def series_grid_html(photos):
    """与 js/render.js 系列页卡片 DOM 一致的静态预渲染（避免冷加载 CLS）。"""
    if not photos:
        return ('<p class="empty-state">这一组还没有照片</p>\n      '
                '<a class="text-link" href="../index.html">返回首页</a>')
    parts = []
    for i, p in enumerate(photos):
        counter = f"{pad2(i + 1)} / {pad2(len(photos))}"
        if p["thumbSrc"]:
            frame = (f'<button type="button" class="photo-trigger" data-photo-id="{p["id"]}" '
                     f'aria-label="查看大图：{esc(p["title"])}，{counter}">'
                     f'{img_tag(p, "../", "grid", eager=(i == 0))}</button>')
        else:
            frame = placeholder_html(p["slug"])
        ymeta = "未记录" if p["year"] == 0 else str(p["year"])
        parts.append(
            f'<figure class="photo-card"><div class="photo-frame">{frame}</div>'
            f'<figcaption class="photo-caption">'
            f'<p class="caption-index">{counter}</p>'
            f'<p class="caption-title">{esc(p["title"])}</p>'
            f'<p class="caption-meta">{esc(p["location"])} / {ymeta}</p>'
            f'<a class="caption-link" href="../photo/{p["slug"]}.html">查看这张的拍摄参数</a>'
            f'</figcaption></figure>')
    return "\n      ".join(parts)


def series_switcher_html(series, s):
    prev_s = next((x for x in series if x["order"] == s["order"] - 1), None)
    next_s = next((x for x in series if x["order"] == s["order"] + 1), None)
    left = (f'<div class="switch-cell switch-cell--prev"><a class="text-link" href="../series/{prev_s["slug"]}.html">'
            f'← 上一组：{esc(prev_s["title"])} </a></div>') if prev_s else \
        '<div class="switch-cell switch-cell--prev"></div>'
    center = ('<div class="switch-cell switch-cell--center">'
              '<a class="text-link text-link--muted" href="../index.html#series">回到全部系列</a></div>')
    right = (f'<div class="switch-cell switch-cell--next"><a class="text-link" href="../series/{next_s["slug"]}.html">'
             f'下一组：{esc(next_s["title"])} →</a></div>') if next_s else \
        '<div class="switch-cell switch-cell--next"></div>'
    return f"{left}\n      {center}\n      {right}"


def build_series_pages(series, photos_by_series):
    for s in series:
        slug = s["slug"]
        rel = f"series/{slug}.html"
        pres = PRESENTATION[slug]
        group = photos_by_series[s["id"]]
        count = len(group)
        ld = {
            "@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "全部系列", "item": f"{BASE}/index.html"},
                {"@type": "ListItem", "position": 2, "name": s["title"], "item": f"{BASE}/{rel}"},
            ],
        }
        body = f"""<body data-page="series" data-slug="{slug}">
{chrome("..", rel, "works")}
<main class="site-main" id="main">
  <div class="container">
    <nav class="breadcrumb" aria-label="面包屑">
      <a href="../index.html">全部系列</a>
      <span class="crumb-sep" aria-hidden="true">/</span>
      <span id="crumb-current" aria-current="page">{esc(s["title"])}</span>
    </nav>

    <header class="series-header">
      <p class="counter" id="series-counter">{pad2(s["order"])} / {pad2(len(series))}</p>
      <h1>{esc(pres["h1"])}</h1>
      <p class="eyebrow" id="series-eyebrow">{esc(pres["en"])}</p>
      <p class="series-desc" id="series-desc">{esc(pres["lead"])}</p>
      <p class="series-archive-note">{ARCHIVE_NOTE}</p>
      <p class="series-count" id="series-count">{count} 张</p>
    </header>

    <div class="photo-grid" id="photo-grid" data-prerendered="true">
      {series_grid_html(group)}
    </div>

    <nav class="series-switcher" id="series-switcher" aria-label="系列切换" data-prerendered="true">
      {series_switcher_html(series, s)}
    </nav>
  </div>
</main>

{footer("..")}"""
        write(rel, fixed_head(rel, pres["title"], pres["description"],
            pres["og_title"], pres["og_desc"], "website", ld) + body)


def build_photo_pages(series, photos, photos_by_series, series_by_id):
    for p in photos:
        s = series_by_id[p["seriesId"]]
        slug = p["slug"]
        rel = f"photo/{slug}.html"
        group = photos_by_series[s["id"]]
        idx = [x["id"] for x in group].index(p["id"])
        prev_p = group[idx - 1] if idx > 0 else None
        next_p = group[idx + 1] if idx < len(group) - 1 else None
        title = p["title"]
        word = s["title"]
        page_title = f"{title} 拍摄参数｜EXIF"
        description = (f"{title} 拍摄参数与拍摄日期由 JPEG 自动提取，列出机身、镜头、焦段、光圈、快门、ISO 六项，"
                       "缺失显示「未记录」，便于与同组照片对照阅读。")
        y = "未记录" if p["year"] == 0 else str(p["year"])
        meta_line = f'{p["location"]} / {y} · {p["date"]}'

        crumbs = [
            {"@type": "ListItem", "position": 1, "name": "全部系列", "item": f"{BASE}/index.html"},
            {"@type": "ListItem", "position": 2, "name": s["title"], "item": f"{BASE}/series/{s['slug']}.html"},
            {"@type": "ListItem", "position": 3, "name": title, "item": f"{BASE}/{rel}"},
        ]
        artwork = {
            "@type": "VisualArtwork", "name": title, "artform": "摄影作品",
            "description": p["alt"], "url": f"{BASE}/{rel}",
        }
        if p["date"] != "未记录":
            artwork["dateCreated"] = p["date"]
        if p["location"] != "地点未详":
            artwork["locationCreated"] = p["location"]
        if p["fullSrc"]:
            artwork["image"] = f"{BASE}/{p['fullSrc']}"
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": crumbs}, artwork,
        ]}

        if p["fullSrc"] and p["srcset"]:
            srcset = ", ".join(f'../{c["src"]} {c["width"]}w' for c in sorted(p["srcset"], key=lambda x: x["width"]))
            stage = (f'      <img class="detail-image" src="../{p["fullSrc"]}" srcset="{esc(srcset)}" '
                     f'sizes="100vw" width="{p["width"]}" height="{p["height"]}" '
                     f'alt="{esc(p["alt"])}" loading="eager" fetchpriority="high">')
        else:
            stage = (f'      <div class="photo-placeholder" role="img" aria-label="照片待补充">\n'
                     f'        <span class="placeholder-tag">NO IMAGE</span>\n'
                     f'        <span class="placeholder-slug">{esc(p["slug"])}</span>\n'
                     f'      </div>')

        exif_rows = [
            ("camera", "相机", "CAMERA", p["camera"]),
            ("lens", "镜头", "LENS", p["lens"]),
            ("focalLength", "焦距", "FOCAL", p["focalLength"]),
            ("aperture", "光圈", "APERTURE", p["aperture"]),
            ("shutter", "快门", "SHUTTER", p["shutter"]),
            ("iso", "感光度", "ISO", "未记录" if p["iso"] == 0 else str(p["iso"])),
            ("date", "拍摄日期", "DATE", p["date"]),
            ("location", "拍摄地点", "LOCATION", p["location"]),
        ]
        dl = "\n".join(
            f'        <div class="exif-row"><dt class="exif-dt">{cn}<span class="exif-en">{en}</span></dt>'
            f'<dd class="exif-dd" data-exif="{key}">{esc(val)}</dd></div>'
            for key, cn, en, val in exif_rows
        )
        if caption := p["caption"]:
            cap_block = '\n      <div class="photo-caption-block" id="photo-caption">\n' + "\n".join(
                f'        <p class="prose">{esc(para.strip())}</p>' for para in caption.split("\n\n") if para.strip()
            ) + '\n      </div>\n'
        else:
            cap_block = ""

        prev_html = (f'        <div class="photo-nav-cell"><a class="text-link" href="./{prev_p["slug"]}.html">'
                     f'← 上一张：{esc(prev_p["title"])}</a></div>') if prev_p else '        <div class="photo-nav-cell"></div>'
        next_html = (f'        <div class="photo-nav-cell photo-nav-cell--next"><a class="text-link" href="./{next_p["slug"]}.html">'
                     f'下一张：{esc(next_p["title"])} →</a></div>') if next_p else '        <div class="photo-nav-cell photo-nav-cell--next"></div>'

        body = f"""<body data-page="photo" data-slug="{slug}">
{chrome("..", rel, "works")}
<main class="site-main" id="main">
  <div class="container">
    <nav class="breadcrumb" aria-label="面包屑">
      <a href="../index.html">全部系列</a>
      <span class="crumb-sep" aria-hidden="true">/</span>
      <a href="../series/{s["slug"]}.html">{esc(s["title"])}</a>
      <span class="crumb-sep" aria-hidden="true">/</span>
      <span aria-current="page">{esc(title)}</span>
    </nav>

    <div class="photo-stage" id="photo-stage" data-prerendered="true">
{stage}
    </div>

    <article class="photo-detail">
      <p class="counter" id="photo-counter">{pad2(idx + 1)} / {pad2(len(group))}</p>
      <h1>{esc(title)}</h1>
      <p class="photo-meta" id="photo-meta">{esc(meta_line)}</p>
{cap_block}
      <dl class="exif-dl" id="photo-exif">
{dl}
      </dl>

      <div class="license-bar">
        <div>
          <p class="license-title" id="license-value">版权许可：{esc(p["license"])}</p>
          <p class="license-note">未经书面许可不得转载或商用。</p>
        </div>
        <a class="btn btn--primary" href="../contact.html">联系合作</a>
      </div>

      <nav class="photo-nav" id="photo-nav" aria-label="照片切换">
{prev_html}
        <div class="photo-nav-cell photo-nav-cell--center"><a class="text-link text-link--muted" href="../series/{s["slug"]}.html">回到{esc(s["title"])}</a></div>
{next_html}
      </nav>
    </article>
  </div>
</main>

{footer("..")}"""
        write(rel, fixed_head(rel, page_title, description, page_title, description, "article", ld) + body)


def build_about():
    rel = "about.html"
    ld = {"@context": "https://schema.org", "@type": "WebPage",
          "name": "关于｜摄影师介绍与拍摄理念", "url": f"{BASE}/{rel}",
          "description": "摄影师介绍：了解常用器材、归档方式与作品授权原则，以及拍摄日期与参数来自 JPEG 原始 EXIF 的处理口径。",
          "inLanguage": "zh-CN"}
    body = f"""<body data-page="about">
{chrome(".", rel, "about")}
<main class="site-main" id="main">
  <div class="container about-inner">
    <p class="eyebrow">ABOUT</p>
    <h1>关于摄影师与拍摄理念</h1>

    <section class="about-section" aria-labelledby="about-intro">
      <p class="eyebrow">PROFILE</p>
      <h2 id="about-intro">摄影师简介</h2>
      <p class="prose">惊蛰，个人摄影作品集的署名。镜头覆盖桂林、西藏、青海、贵州、厦门等地的风景，以及日出日落与年度精选。合作与图片授权请通过联系页发邮件。</p>
    </section>

    <section class="about-section" aria-labelledby="about-approach">
      <p class="eyebrow">APPROACH</p>
      <h2 id="about-approach">拍摄理念</h2>
      <p class="prose">按地点与年份归档，不替照片补写情绪。画面保持原有影调与层次，后期以低饱和、自然过渡为主，不做元素合成。拍摄日期与参数来自文件本身，读得到什么就写什么。</p>
    </section>

    <section class="about-section" aria-labelledby="about-gear">
      <p class="eyebrow">GEAR &amp; METHOD</p>
      <h2 id="about-gear">器材与工作方式</h2>
      <p class="prose">照片由 JPEG 导出，保留原始画幅，不裁切、不加水印；拍摄日期与机身、镜头、焦段、光圈、快门、ISO 从 EXIF 读取，缺失项显示「未记录」。不读取 GPS，不推测拍摄地点。</p>
    </section>

    <div class="about-cta">
      <a class="text-link" href="./index.html#series">看七个系列</a>
      <a class="text-link" href="./contact.html">聊聊用图与约拍</a>
    </div>
  </div>
</main>

{footer(".")}"""
    write(rel, fixed_head(rel, "关于｜摄影师介绍与拍摄理念",
        "摄影师介绍：了解常用器材、归档方式与作品授权原则，以及拍摄日期与参数来自 JPEG 原始 EXIF 的处理口径。适合在约拍或购图前判断合作方式是否契合。",
        "关于｜摄影师介绍与拍摄理念", "器材、归档方式与作品授权原则。", "website", ld) + body)


def build_contact():
    rel = "contact.html"
    ld = {"@context": "https://schema.org", "@type": "ContactPage",
          "name": "写信聊聊合作", "url": f"{BASE}/{rel}",
          "description": "摄影作品合作联系：画册、刊物、品牌页面用图与地点约拍，均可发邮件咨询。",
          "inLanguage": "zh-CN"}
    body = f"""<body data-page="contact">
{chrome(".", rel, "contact")}
<main class="site-main" id="main">
  <div class="container contact-inner">
    <p class="eyebrow">CONTACT</p>
    <h1>写信聊聊合作</h1>

    <section class="contact-section" aria-labelledby="contact-inquiries">
      <p class="eyebrow">INQUIRIES</p>
      <h2 id="contact-inquiries">合作与授权</h2>
      <p class="prose">作品可用于画册、刊物、品牌页面与展览。来信请写明用途、使用媒介、预计时间与需要的画面方向，我会按具体需求回复授权范围与文件规格。</p>
    </section>

    <section class="contact-section" aria-labelledby="contact-email">
      <p class="eyebrow">EMAIL</p>
      <h2 id="contact-email">发邮件</h2>
      <div class="contact-email-slot" id="contact-email-slot">
        <p class="empty-note">邮箱未填写</p>
      </div>
      <p class="sr-only" id="copy-status" aria-live="polite"></p>
    </section>

    <section class="contact-section" id="social-section" aria-labelledby="contact-social" hidden>
      <p class="eyebrow">ELSEWHERE</p>
      <h2 id="contact-social">其他页面</h2>
      <div id="social-list"></div>
    </section>

    <div class="contact-end">
      <p class="note">站内照片版权归惊蛰所有，许可方式为 All Rights Reserved，未经许可不得转载或商用。</p>
      <a class="text-link" href="./index.html">回到首页</a>
      <a class="text-link" href="./index.html#series">看七个系列</a>
    </div>
  </div>
</main>

{footer(".")}"""
    write(rel, fixed_head(rel, "摄影作品合作联系｜作品授权咨询",
        "摄影作品合作联系：画册、刊物、品牌页面用图与地点约拍，均可发邮件咨询。来信写明用途、使用媒介与时间，便于核对授权范围与文件规格。",
        "写信聊聊合作｜摄影作品合作联系", "画册、刊物、品牌用图与约拍，发邮件写明用途与时间。", "website", ld) + body)


def build_404():
    rel = "404.html"
    ld = {"@context": "https://schema.org", "@type": "WebPage",
          "name": f"页面未找到｜{SITE_NAME}", "url": f"{BASE}/{rel}",
          "description": "所访问的页面未找到。可返回首页或按系列浏览全部摄影作品。",
          "inLanguage": "zh-CN"}
    body = f"""<body data-page="404">
{chrome(".", rel, "")}
<main class="site-main" id="main">
  <div class="container not-found">
    <p class="not-found-code">404</p>
    <h1>页面未找到</h1>
    <p class="not-found-note">链接可能已变更，或照片尚未发布。</p>
    <div class="not-found-actions">
      <a class="text-link" href="./index.html">返回首页</a>
      <a class="text-link" href="./index.html#series">浏览系列</a>
    </div>
  </div>
</main>

{footer(".")}"""
    write(rel, fixed_head(rel, f"页面未找到｜{SITE_NAME}",
        "所访问的页面未找到。可返回首页或按系列浏览全部摄影作品。",
        f"页面未找到｜{SITE_NAME}", "所访问的页面未找到，可返回首页或浏览系列。", "website", ld) + body)


def build_sitemap(series, photos):
    # site-spec.md §2 / §4：sitemap.xml 恰列 110 个作品内容页（7 系列 + 103 照片），不含 404 与其他静态页
    urls = [f"series/{s['slug']}.html" for s in series] + \
           [f"photo/{p['slug']}.html" for p in photos]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    lines += [f"  <url><loc>{BASE}/{u}</loc></url>" for u in urls]
    lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\n"
        f"Sitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    return len(urls)


def build_og_default(photos):
    cover = next((p for p in photos if p["slug"] == "p-2024-001"), None) or photos[0]
    src = ROOT / cover["fullSrc"]
    out = ROOT / "assets" / "og" / "og-default.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        rgb = im.convert("RGB")
        fitted = ImageOps.fit(rgb, (1200, 630), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
        fitted.save(out, format="JPEG", quality=82, optimize=True, progressive=True)
    with Image.open(out) as check:
        assert check.size == (1200, 630) and len(check.getexif()) == 0
    return out.stat().st_size


def patch_render(photos):
    """保持 audit.py 可解析的 var DETAIL_SLUGS = [...] 格式，并同步 7 系列展示文案。"""
    path = ROOT / "js" / "render.js"
    text = path.read_text(encoding="utf-8")
    slugs = ",\n    ".join(f"'{p['slug']}'" for p in photos)
    text = re.sub(r"var DETAIL_SLUGS = \[[^\]]*\];",
                  "var DETAIL_SLUGS = [\n    " + slugs + "\n  ];", text, count=1)
    entries = []
    for slug, pres in PRESENTATION.items():
        entries.append("    '" + slug + "': " + json.dumps({
            "en": pres["en"], "subtitle": pres["subtitle"], "location": pres["location_overview"],
        }, ensure_ascii=False))
    new_map = "var PRESENTATION = {\n" + ",\n".join(entries) + "\n  };"
    text = re.sub(r"var PRESENTATION = \{[\s\S]*?\n  \};", new_map, text, count=1)
    # 展示内容以 content-plan.md 与 JSON 外键为准：门副题/CTA/年份空态、索引列序、详情年份空态
    text = text.replace("if (s.subtitle) text.appendChild(el('p', 'gate-subtitle', s.subtitle));",
                        "var gateSubtitle = (PRESENTATION[s.slug] || {}).subtitle || s.subtitle;\n"
                        "      if (gateSubtitle) text.appendChild(el('p', 'gate-subtitle', gateSubtitle));")
    text = text.replace("cta.appendChild(document.createTextNode('进入系列 ' + pad2(s.order) + ' '));",
                        "cta.appendChild(document.createTextNode('进入 ' + pad2(s.order) + ' ' + s.title + ' '));")
    text = text.replace("var yearText = s.yearRange || String(s.year);",
                        "var yearText = s.year === 0 ? '年份未记录' : (s.yearRange || String(s.year));")
    text = text.replace("['编号', '系列', '地点', '年份', '张数']",
                        "['编号', '系列', '年份', '作品数', '地点概览']")
    text = text.replace("row.appendChild(el('span', 'index-cell index-cell--location', location));\n"
                        "      row.appendChild(el('span', 'index-cell index-cell--year', yearText));\n"
                        "      row.appendChild(el('span', 'index-cell index-cell--count', data.getPhotoCount(s.id) + ' 张'));",
                        "row.appendChild(el('span', 'index-cell index-cell--year', yearText));\n"
                        "      row.appendChild(el('span', 'index-cell index-cell--count', data.getPhotoCount(s.id) + ' 张'));\n"
                        "      row.appendChild(el('span', 'index-cell index-cell--location', location));")
    text = text.replace("    var desc = document.getElementById('series-desc');\n"
                        "    if (desc) desc.textContent = s.description;\n", "")
    text = text.replace("cap.appendChild(el('p', 'caption-meta', photo.location + ' / ' + photo.year));",
                        "cap.appendChild(el('p', 'caption-meta', photo.location + ' / ' + (photo.year === 0 ? '未记录' : String(photo.year))));")
    text = text.replace("if (meta) meta.textContent = photo.location + ' / ' + photo.year + ' · ' + photo.date;",
                        "if (meta) meta.textContent = photo.location + ' / ' + (photo.year === 0 ? '未记录' : String(photo.year)) + ' · ' + photo.date;")
    path.write_text(text, encoding="utf-8")


def patch_css():
    """导航触控目标 44×44、索引表新列序与辅助说明样式。"""
    path = ROOT / "css" / "main.css"
    text = path.read_text(encoding="utf-8")
    text = text.replace(
        """.site-nav a {
  display: inline-flex;
  align-items: center;
  min-height: 44px;""",
        """.site-nav a {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 44px;
  min-height: 44px;
  padding: 10px 8px;""")
    text = text.replace("grid-template-columns: 8% 34% 28% 18% 12%;",
                        "grid-template-columns: 8% 34% 18% 12% 28%;")
    text = text.replace("grid-template-columns: 14% 1fr 72px;",
                        "grid-template-columns: 14% 1fr 72px;")
    extra = """
.index-note {
  max-width: var(--index-max);
  margin: var(--space-4) auto 0;
  font-size: var(--text-note);
  line-height: 1.6;
  color: var(--color-text-secondary);
}
.series-archive-note {
  max-width: var(--prose-max);
  font-size: var(--text-note);
  line-height: 1.6;
  color: var(--color-text-secondary);
  margin-top: var(--space-3);
}
"""
    if ".index-note {" not in text:
        text = text.replace("/* ---------------- 页脚 ---------------- */",
                            extra + "\n/* ---------------- 页脚 ---------------- */")
    path.write_text(text, encoding="utf-8")


def clean_legacy():
    removed = []
    for rel in LEGACY_PAGES:
        p = ROOT / rel
        if p.is_file():
            p.unlink()
            removed.append(rel)
    return removed


def main():
    ap = argparse.ArgumentParser(description="由 JSON 生成 114 个静态 HTML 与 SEO 基线")
    ap.add_argument("--clean-legacy", action="store_true", help="同时删除占位期 7 个旧示例页")
    args = ap.parse_args()
    series = json.loads((ROOT / "data" / "series.json").read_text(encoding="utf-8"))
    photos = json.loads((ROOT / "data" / "photos.json").read_text(encoding="utf-8"))
    series.sort(key=lambda x: x["order"])
    series_by_id = {s["id"]: s for s in series}
    photos_by_series = {s["id"]: [] for s in series}
    for p in photos:
        photos_by_series[p["seriesId"]].append(p)
    for lst in photos_by_series.values():
        lst.sort(key=lambda x: x["order"])

    if args.clean_legacy:
        print("[clean] 移除占位期旧页:", clean_legacy())

    build_home(series, photos, photos_by_series)
    build_series_pages(series, photos_by_series)
    build_photo_pages(series, photos, photos_by_series, series_by_id)
    build_about()
    build_contact()
    build_404()
    n_sitemap = build_sitemap(series, photos)
    og_bytes = build_og_default(photos)
    patch_render(photos)
    patch_css()
    print(f"[done] HTML={1 + len(series) + len(photos) + 3}（含 404）；sitemap={n_sitemap}；og-default.jpg={og_bytes} B")


if __name__ == "__main__":
    main()
