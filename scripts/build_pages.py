#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由 data/series.json 与 data/photos.json 生成 Starglow 全站 113 个静态 HTML、
sitemap.xml（110 个内容页）、robots.txt、assets/og/og-default.jpg，
并同步 js/render.js 的 DETAIL_SLUGS 白名单与展示文案常量。

视觉与交互严格遵循 docs/design-spec-starglow.md；
所有绝对 URL 使用站点基础地址 BASE（https://aricelliot.github.io/photo-portfolio）。
全站无 contact.html、无「联系页」措辞；联系入口统一为页脚大号邮箱 + 复制按钮。

用法（仓库根执行）：
    python scripts/build_pages.py
"""

import argparse
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://aricelliot.github.io/photo-portfolio"
SITE_NAME = "惊蛰"
SITE_EN = "JINGZHE"
EMAIL = "2410199152@qq.com"
SUBJECT = "摄影作品合作咨询"
MAILTO = f"mailto:{EMAIL}?subject={quote(SUBJECT)}"

# content-plan.md §2.1 / §2.2 / §4.2 的展示文案常量（不写入 JSON 契约）
PRESENTATION = {
    "guilin": {
        "en": "GUILIN", "subtitle": "喀斯特峰林与漓江水面。",
        "location_overview": "桂林", "og_title": "桂林｜桂林摄影作品",
        "og_desc": "14 张，喀斯特峰林与漓江水面，附自动提取的拍摄参数。",
        "title": "桂林摄影作品：峰林与漓江",
        "h1": "桂林：14 张摄影作品",
        "description": "桂林摄影作品共 14 张，按 01–14 编号排列。每张附从 JPEG 自动提取的拍摄日期与机身、镜头、焦段、光圈、快门、ISO，可按参数对照阅读。",
        "lead": "本组以喀斯特峰林与漓江水面为主题。",
    },
    "xizang": {
        "en": "XIZANG", "subtitle": "雪山与高原湖泊。",
        "location_overview": "西藏", "og_title": "西藏｜西藏风光摄影",
        "og_desc": "20 张，雪山与高原湖泊，附拍摄日期与 EXIF。",
        "title": "西藏风光摄影：雪山与高原湖泊",
        "h1": "西藏：20 张摄影作品",
        "description": "西藏风光摄影共 20 张，按 01–20 编号排列。每张附从 JPEG 自动提取的拍摄日期与六项拍摄参数，缺失显示「未记录」，可按参数逐张对照。",
        "lead": "本组以雪山与高原湖泊为主题。",
    },
    "qinghai": {
        "en": "QINGHAI", "subtitle": "雪山、草原与公路。",
        "location_overview": "青海", "og_title": "青海｜青海风光摄影",
        "og_desc": "17 张，雪山、草原与公路，附拍摄日期与 EXIF。",
        "title": "青海风光摄影：雪山草原与公路",
        "h1": "青海：17 张摄影作品",
        "description": "青海风光摄影共 17 张，按 01–17 编号排列。每张附从 JPEG 自动提取的拍摄日期与机身、镜头、焦段、光圈、快门、ISO，缺失显示「未记录」。",
        "lead": "本组以雪山、草原与公路为主题。",
    },
    "guizhou": {
        "en": "GUIZHOU", "subtitle": "山水、瀑布与村寨。",
        "location_overview": "贵州", "og_title": "贵州｜贵州风光摄影",
        "og_desc": "12 张，山水、瀑布与村寨，附拍摄日期与 EXIF。",
        "title": "贵州风光摄影：山水瀑布与村寨",
        "h1": "贵州：12 张摄影作品",
        "description": "贵州风光摄影共 12 张，按 01–12 编号排列。每张附从 JPEG 自动提取的拍摄日期与六项拍摄参数，缺失显示「未记录」，便于按编号逐张对照。",
        "lead": "本组以山水、瀑布与村寨为主题。",
    },
    "xiamen": {
        "en": "XIAMEN", "subtitle": "海岸与老城。",
        "location_overview": "厦门", "og_title": "厦门｜厦门风光摄影",
        "og_desc": "10 张，海岸与老城，附拍摄日期与 EXIF。",
        "title": "厦门风光摄影：海岸与老城",
        "h1": "厦门：10 张摄影作品",
        "description": "厦门风光摄影共 10 张，按 01–10 编号排列。每张附从 JPEG 自动提取的拍摄日期与六项拍摄参数，缺失显示「未记录」，可按参数对照阅读。",
        "lead": "本组以海岸与老城为主题。",
    },
    "sunrise-sunset": {
        "en": "SUNRISE · SUNSET", "subtitle": "一天里光最薄的那一段。",
        "location_overview": "地点未详", "og_title": "日出日落｜日出日落摄影",
        "og_desc": "6 张，一天里的光，附拍摄参数。",
        "title": "日出日落摄影：一天里的光",
        "h1": "日出日落：6 张日出与日落照片",
        "description": "日出日落摄影共 6 张，按 01–06 编号排列，地点未逐张标注。每张附从 JPEG 自动提取的拍摄日期与六项拍摄参数，便于对照光线与曝光设置。",
        "lead": "本组以日出与日落的光线为主题。",
    },
    "nian": {
        "en": "YEAR", "subtitle": "年度精选：旅行、街景、人文与烟花。",
        "location_overview": "年度精选 · 旅行 / 街景 / 人文 / 烟花",
        "og_title": "年｜年度摄影精选",
        "og_desc": "24 张年度精选：旅行、街景、人文与烟花。",
        "title": "年度摄影精选：旅行与街景",
        "h1": "年：24 张年度精选",
        "description": "年度摄影精选共 24 张，收录旅行、街景、人文与烟花，不按单一地点归类。每张附自动提取的拍摄日期与六项 EXIF 参数，可按编号逐张查阅。",
        "lead": "本组是年度精选合集。",
    },
}

PALETTE_BOOT = ("(function(){try{var p=localStorage.getItem('jz-palette');"
                "if(/^[0-4]$/.test(p))document.documentElement.setAttribute('data-palette',p);}"
                "catch(e){}var r=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;"
                "var s=navigator.connection&&navigator.connection.saveData;"
                "if(s)document.documentElement.setAttribute('data-save-data','1');"
                "if(!r&&!s)document.documentElement.classList.add('js');})();")

PALETTE_ICON = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                'stroke-width="1.6" aria-hidden="true">'
                '<circle cx="12" cy="12" r="8.5"/>'
                '<circle cx="8.8" cy="8.8" r="1.7" fill="currentColor" stroke="none"/>'
                '<circle cx="15.4" cy="9.2" r="1.7" fill="currentColor" stroke="none"/>'
                '<circle cx="12" cy="15" r="1.7" fill="currentColor" stroke="none"/></svg>')

SIZES = {
    "grid": "(max-width: 719px) 100vw, 50vw",
    "cover": "100vw",
    "full": "100vw",
}


def esc(s):
    return html.escape(str(s), quote=True)


def pad2(n):
    return f"{n:02d}"


def root_of(rel):
    return ".." if "/" in rel else "."


def year_text(s):
    return "年份未记录" if s["year"] == 0 else (s["yearRange"] or str(s["year"]))


def exif_triplet(p):
    """图下右常显 f/8 · 1/250s · 35mm；三项均为未记录时不渲染该行。"""
    parts = [p["aperture"], p["shutter"], p["focalLength"]]
    if all(v == "未记录" for v in parts):
        return ""
    return " · ".join(parts)


def build_srcset(photo, prefix, mode):
    """与 js/data.js buildSrcset 同规则：grid 取 width<=1200，cover/full 取全部。"""
    candidates = sorted(photo["srcset"], key=lambda c: c["width"])
    max_w = 1200 if mode == "grid" else None
    picked = [c for c in candidates if max_w is None or c["width"] <= max_w]
    if not picked:
        return ""
    return ", ".join(f'{prefix}{c["src"]} {c["width"]}w' for c in picked)


def img_tag(photo, prefix, mode, eager=False, cls=None):
    src_rel = photo["fullSrc"] if mode in ("cover", "full") else photo["thumbSrc"]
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


def fixed_head(rel, title, description, og_title, og_desc, og_type, ld_obj):
    root = root_of(rel)
    css_href = "./css/main.css" if root == "." else "../css/main.css"
    url = f"{BASE}/{rel}"
    og_image = f"{BASE}/assets/og/og-default.jpg"
    ld = json.dumps(ld_obj, ensure_ascii=False, indent=2)
    return f"""<!DOCTYPE html>
<html lang="zh-CN" data-palette="0" data-root="{root}">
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
<script>{PALETTE_BOOT}</script>
<link rel="icon" href="data:,">
<link rel="stylesheet" href="{css_href}">
</head>
"""


def chrome(root, page, current_series_slug=None):
    """顶栏仅 Photographs（7 系列子菜单）+ About Me + 44×44 配色圆点按钮。"""
    href = "./" if root == "." else "../"
    works_href = "#works" if page == "home" else f"{href}index.html"
    sub_items = []
    for slug, pres in PRESENTATION.items():
        num = pad2(list(PRESENTATION).index(slug) + 1)
        cls = " is-active" if current_series_slug == slug else ""
        cur = ' aria-current="location"' if current_series_slug == slug else ""
        sub_items.append(
            f'          <a href="{href}index.html#cat-{slug}" data-slug="{slug}"{cls}{cur}>'
            f'<span>{esc(SERIES_TITLE[slug])}</span><span class="sub-num">{num}</span></a>')
    sub = "\n".join(sub_items)
    works_cur = ' class="is-active" aria-current="page"' if page not in ("about", "404") else ""
    about_cur = ' class="is-active" aria-current="page"' if page == "about" else ""
    return f"""<a class="skip-link" href="#main">跳到主要内容</a>
<div class="preloader" aria-hidden="true">
  <div class="preloader-inner">
    <span class="preloader-name">{SITE_NAME}</span>
    <span class="preloader-en">{SITE_EN} — PHOTOGRAPHY</span>
    <span class="preloader-bar"><i></i></span>
  </div>
</div>
<div class="cursor" aria-hidden="true"><span class="cursor-dot"></span><span class="cursor-ring"></span></div>
<p class="sr-only" id="palette-live" aria-live="polite"></p>
<p class="sr-only" id="copy-status" aria-live="polite"></p>

<header class="site-head" id="site-head">
  <a class="brand" href="{href}index.html">{SITE_NAME}<span>{SITE_EN}</span></a>
  <nav class="site-nav" aria-label="主导航">
    <span class="nav-item" id="nav-photographs">
      <a href="{works_href}" id="nav-photographs-link" data-nav="works" aria-expanded="false"{works_cur}>Photographs</a>
      <span class="nav-sub" id="nav-sub" data-prerendered="true">
{sub}
      </span>
    </span>
    <a href="{href}about.html" data-nav="about"{about_cur}>About Me</a>
    <button class="nav-palette" id="palette-btn" type="button" aria-label="随机切换配色" title="随机切换配色（空格键）">
      <span class="nav-palette-circle">{PALETTE_ICON}</span>
    </button>
  </nav>
</header>
"""


def footer(root):
    href = "./" if root == "." else "../"
    return f"""<footer class="site-foot">
  <div class="container">
    <p class="foot-kicker section-label">HAVE A STORY TO TELL? · 合作与授权</p>
    <h2 class="foot-title" data-split>聊聊合作</h2>
    <div class="foot-email-row">
      <a class="foot-mail" href="{MAILTO}">{EMAIL}</a>
      <button class="copy-email" type="button">复制邮箱</button>
    </div>
    <div class="foot-meta">
      <span>© 2026 {SITE_NAME} · All Rights Reserved</span>
      <a href="{href}about.html">About Me</a>
      <a href="#top">回到顶部 ↑</a>
    </div>
  </div>
</footer>
<button class="back-to-top" id="back-to-top" type="button" aria-label="返回顶部" aria-hidden="true" tabindex="-1">↑</button>

<script src="{href}js/config.js"></script>
<script src="{href}js/data.js"></script>
<script src="{href}js/lightbox.js"></script>
<script src="{href}js/render.js"></script>
<script src="{href}js/effects.js"></script>
<script src="{href}js/nav.js"></script>
</body>
</html>
"""


def write(rel, content):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


SERIES_TITLE = {s["slug"]: s["title"] for s in json.loads((ROOT / "data" / "series.json").read_text(encoding="utf-8"))}
# 系列全屏封面高清套件（scripts/build_covers.py 生成；缺省时回退到照片 full 派生图）
_covers_path = ROOT / "data" / "covers.json"
COVERS = json.loads(_covers_path.read_text(encoding="utf-8")) if _covers_path.exists() else {}


def cover_html(cover, prefix, parallax, eager=False, is_h1=False, slug="", num="", desc=""):
    """展示性全屏分类封面：cover + scrim + 巨型描边编号 + 压字 + 竖排英文。"""
    en = PRESENTATION[slug]["en"]
    cov = COVERS.get(slug) if slug else None
    if cover and cover["fullSrc"] and cov and cov.get("srcset"):
        ss = ", ".join(f'{prefix}{c["src"]} {c["width"]}w' for c in cov["srcset"])
        load_attrs = 'loading="eager" decoding="sync" fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
        media = (f'<div class="cat-cover-media" data-parallax="{parallax}">'
                 f'<img class="img" src="{prefix}{cov["src"]}" srcset="{ss}" sizes="100vw" '
                 f'width="{cov["width"]}" height="{cov["height"]}" alt="{esc(cover["alt"])}" {load_attrs}></div>')
    elif cover and cover["fullSrc"]:
        media = (f'<div class="cat-cover-media" data-parallax="{parallax}">'
                 f'{img_tag(cover, prefix, "cover", eager=eager, cls="img")}</div>')
    else:
        media = f'<div class="cat-cover-media">{placeholder_html(cover["slug"] if cover else slug)}</div>'
    title_tag = "h1" if is_h1 else "h2"
    link = (f'<a class="cat-link" href="{prefix}series/{slug}.html">'
            f'查看该系列全部 {len(PHOTOS_BY_SERIES[SERIES_ID_BY_SLUG[slug]])} 张 →</a>') if not is_h1 else ""
    return f"""    <div class="cat-cover" data-slug="{slug}">
      {media}
      <div class="cat-scrim"></div>
      <span class="cat-num" aria-hidden="true">{num}</span>
      <div class="cat-content">
        <{title_tag} class="cat-title" data-split>{esc(SERIES_TITLE[slug])}</{title_tag}>
        <p class="cat-en">{esc(en)}</p>
        <p class="cat-desc">{esc(desc)}</p>
        {link}
      </div>
      <span class="cat-side" aria-hidden="true">{esc(en)}</span>
    </div>"""


def g_item_html(p, idx, total, prefix, detail_prefix, first_eager=False):
    """12 栏错落网格条目：自然比例不裁切 + 图下右侧三项 EXIF（98 张显示，5 张不显示）。"""
    counter = f"{pad2(idx + 1)} / {pad2(total)}"
    if p["thumbSrc"]:
        trigger = (f'<button type="button" class="g-trigger photo-trigger" data-photo-id="{p["id"]}" '
                   f'aria-label="查看大图：{esc(p["title"])}，{counter}">'
                   f'{img_tag(p, prefix, "grid", eager=first_eager)}</button>')
    else:
        trigger = placeholder_html(p["slug"])
    triplet = exif_triplet(p)
    meta_line = f'<span class="g-meta">{esc(triplet)}</span>' if triplet else ""
    return (
        f'<figure class="g-item reveal">{trigger}'
        f'<figcaption class="g-caption">'
        f'<span class="g-index">{counter}</span>'
        f'<span class="g-title">{esc(p["title"])}</span>'
        f'<a class="g-detail" href="{detail_prefix}{p["slug"]}.html">查看这张的拍摄参数</a>'
        f'</figcaption>{meta_line}</figure>')


def build_home(series, photos, photos_by_series):
    rel = "index.html"
    # 首页 hero 封面：西藏 DSC_1858（p-2025-007，2400×1350），比原桂林 01（仅 1600w）更清晰
    hero_cover = next(p for p in photos if p["id"] == "p-2025-007")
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
    categories = []
    for s in series:
        slug = s["slug"]
        pres = PRESENTATION[slug]
        group = photos_by_series[s["id"]]
        cover = next((p for p in group if p["id"] == s["coverPhotoId"]), None)
        preview = group[:6]
        items = "\n      ".join(
            g_item_html(p, i, len(group), "./", "./photo/", first_eager=False)
            for i, p in enumerate(preview))
        categories.append(
            f'  <section class="category" id="cat-{slug}">\n'
            f'{cover_html(cover, "./", "0.18", eager=False, slug=slug, num=pad2(s["order"]), desc=pres["lead"])}\n'
            f'    <div class="gallery container" data-prerendered="true" data-series-id="{s["id"]}">\n'
            f'      {items}\n'
            f'    </div>\n'
            f'    <div class="gallery-more"><a class="text-link" href="./series/{slug}.html">'
            f'进入 {esc(s["title"])} · 全部 {len(group)} 张 →</a></div>\n'
            f'  </section>')
    body = f"""<body data-page="home" id="top">
{chrome(".", "home")}
<main class="site-main" id="main">
  <section class="hero" aria-labelledby="page-title">
    <div class="hero-media" data-parallax="0.26">
      {img_tag(hero_cover, "./", "cover", eager=True, cls="img")}
    </div>
    <div class="hero-scrim"></div>
    <div class="hero-content">
      <p class="hero-kicker">{SITE_EN} · PHOTOGRAPHY</p>
      <h1 class="hero-title" id="page-title" data-split>摄影作品集</h1>
      <p class="hero-sub">七个系列，<a href="./series/guilin.html">桂林</a>、<a href="./series/xizang.html">西藏</a>、<a href="./series/qinghai.html">青海</a>、<a href="./series/guizhou.html">贵州</a>、<a href="./series/xiamen.html">厦门</a>，<a href="./series/sunrise-sunset.html">日出日落</a>，<a href="./series/nian.html">年</a>。</p>
    </div>
    <span class="hero-side" aria-hidden="true">WANDER · SHOOT · SHARE</span>
    <div class="hero-scroll" aria-hidden="true"><span>SCROLL</span><i></i></div>
  </section>

  <section class="works" id="works" aria-label="作品">
    <div id="gallery-root" data-prerendered="true">
{chr(10).join(categories)}
    </div>
  </section>
</main>

{footer(".")}"""
    write(rel, fixed_head(rel, f"{SITE_NAME}｜个人摄影作品集",
        "个人摄影作品集，收录桂林、西藏、青海、贵州、厦门、日出日落与年度精选七个系列共 103 张照片，每张附自动提取的拍摄日期与 EXIF 参数。",
        f"{SITE_NAME}｜个人摄影作品集", "七个系列、103 张照片，按地点与年份归档，每张附 EXIF 参数。",
        "website", ld) + body)


def series_switcher_html(series, s):
    prev_s = next((x for x in series if x["order"] == s["order"] - 1), None)
    next_s = next((x for x in series if x["order"] == s["order"] + 1), None)
    left = (f'<div class="switch-cell switch-cell--prev"><a class="text-link" href="../series/{prev_s["slug"]}.html">'
            f'← 上一组：{esc(prev_s["title"])}</a></div>') if prev_s else '<div class="switch-cell switch-cell--prev"></div>'
    center = ('<div class="switch-cell switch-cell--center">'
              '<a class="text-link text-link--muted" href="../index.html#works">回到全部作品</a></div>')
    right = (f'<div class="switch-cell switch-cell--next"><a class="text-link" href="../series/{next_s["slug"]}.html">'
             f'下一组：{esc(next_s["title"])} →</a></div>') if next_s else '<div class="switch-cell switch-cell--next"></div>'
    return f"{left}\n      {center}\n      {right}"


def build_series_pages(series, photos_by_series):
    for s in series:
        slug = s["slug"]
        rel = f"series/{slug}.html"
        pres = PRESENTATION[slug]
        group = photos_by_series[s["id"]]
        cover = next((p for p in group if p["id"] == s["coverPhotoId"]), None)
        ld = {
            "@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "全部系列", "item": f"{BASE}/index.html"},
                {"@type": "ListItem", "position": 2, "name": s["title"], "item": f"{BASE}/{rel}"},
            ],
        }
        items = "\n      ".join(
            g_item_html(p, i, len(group), "../", "../photo/", first_eager=(i == 0))
            for i, p in enumerate(group))
        body = f"""<body data-page="series" data-slug="{slug}" id="top">
{chrome("..", "series", slug)}
<main class="site-main" id="main">
  <div class="container">
    <nav class="breadcrumb" aria-label="面包屑">
      <a href="../index.html">全部系列</a>
      <span class="crumb-sep" aria-hidden="true">/</span>
      <span id="crumb-current" aria-current="page">{esc(s["title"])}</span>
    </nav>
  </div>
{cover_html(cover, "../", "0.18", eager=True, is_h1=True, slug=slug, num=pad2(s["order"]), desc=pres["lead"])}
  <div class="container">
    <div class="gallery" id="photo-grid" data-prerendered="true">
      {items}
    </div>
    <div class="series-switcher" id="series-switcher" aria-label="系列切换" data-prerendered="true">
      {series_switcher_html(series, s)}
    </div>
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
        page_title = f"{title} 拍摄参数｜EXIF"
        description = (f"{title} 拍摄参数与拍摄日期由 JPEG 自动提取，列出机身、镜头、焦段、光圈、快门、ISO 六项，"
                       "缺失显示「未记录」，便于与同组照片对照阅读。")
        y = "未记录" if p["year"] == 0 else str(p["year"])
        meta_line = f'{p["location"]} / {y} · {p["date"]}'
        triplet = exif_triplet(p)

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
            stage = img_tag(p, "../", "full", eager=True, cls="detail-image")
        else:
            stage = placeholder_html(p["slug"])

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
        cap_block = ""
        if p["caption"]:
            cap_block = '\n      <div class="photo-caption-block" id="photo-caption">\n' + "\n".join(
                f'        <p class="prose">{esc(para.strip())}</p>' for para in p["caption"].split("\n\n") if para.strip()
            ) + '\n      </div>\n'
        triplet_html = f'<span class="g-meta">{esc(triplet)}</span>' if triplet else ''
        prev_html = (f'        <div class="photo-nav-cell"><a class="text-link" href="./{prev_p["slug"]}.html">'
                     f'← 上一张：{esc(prev_p["title"])}</a></div>') if prev_p else '        <div class="photo-nav-cell"></div>'
        next_html = (f'        <div class="photo-nav-cell photo-nav-cell--next"><a class="text-link" href="./{next_p["slug"]}.html">'
                     f'下一张：{esc(next_p["title"])} →</a></div>') if next_p else '        <div class="photo-nav-cell photo-nav-cell--next"></div>'

        body = f"""<body data-page="photo" data-slug="{slug}" id="top">
{chrome("..", "photo", s["slug"])}
<main class="site-main" id="main">
  <div class="container">
    <nav class="breadcrumb" aria-label="面包屑">
      <a href="../index.html">全部系列</a>
      <span class="crumb-sep" aria-hidden="true">/</span>
      <a href="../series/{s["slug"]}.html">{esc(s["title"])}</a>
      <span class="crumb-sep" aria-hidden="true">/</span>
      <span aria-current="page">{esc(title)}</span>
    </nav>
  </div>
  <div class="photo-stage" id="photo-stage" data-prerendered="true">
    {stage}
    <div class="detail-meta-line">{triplet_html}</div>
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
      <a class="license-mail" href="{MAILTO}">邮件咨询授权 →</a>
    </div>

    <nav class="photo-nav" id="photo-nav" aria-label="照片切换" data-prerendered="true">
{prev_html}
      <div class="photo-nav-cell photo-nav-cell--center"><a class="text-link text-link--muted" href="../series/{s["slug"]}.html">回到{esc(s["title"])}</a></div>
{next_html}
    </nav>
  </article>
</main>

{footer("..")}"""
        write(rel, fixed_head(rel, page_title, description, page_title, description, "article", ld) + body)


def build_about():
    rel = "about.html"
    ld = {"@context": "https://schema.org", "@type": "WebPage",
          "name": "关于｜摄影师介绍与拍摄理念", "url": f"{BASE}/{rel}",
          "description": "摄影师介绍：了解作品归档方式与作品授权原则，以及拍摄日期与参数来自 JPEG 原始 EXIF 的处理口径。",
          "inLanguage": "zh-CN"}
    body = f"""<body data-page="about" id="top">
{chrome(".", "about")}
<main class="site-main" id="main">
  <section class="about-hero">
    <div class="about-hero-inner">
      <p class="section-label">ABOUT ME · 关于我</p>
      <h1 class="about-title" data-split>{SITE_NAME}</h1>
      <p class="about-role">惊蛰，个人摄影作品集的署名。镜头覆盖桂林、西藏、青海、贵州、厦门等地的风景，以及日出日落与年度精选。合作与图片授权请通过下方邮箱发邮件。</p>
      <p class="about-location">2024–2026 · 七个系列共 103 张照片</p>
    </div>
    <span class="hero-side" aria-hidden="true">KEEP WALKING · KEEP SHOOTING</span>
  </section>

  <section class="about-body">
    <div class="container about-body-grid">
      <div><p class="section-label">01 — STORY</p></div>
      <div class="about-copy">
        <p>照片按桂林、西藏、青海、贵州、厦门与日出日落、年度精选七组归档，共 103 张，拍摄年份跨度 2024–2026。所有拍摄日期与六项参数均从 JPEG 原始 EXIF 自动读取，不补写、不推测。</p>
        <p>画面保持原有影调与层次，后期以低饱和、自然过渡为主，不做元素合成。拍摄日期与参数来自文件本身，读得到什么就写什么。</p>
      </div>
    </div>
  </section>

  <section class="about-quote">
    <div class="container"><blockquote data-split>“按地点与年份归档，不替照片补写情绪。”</blockquote></div>
  </section>

  <section class="about-contact">
    <div class="container">
      <p class="section-label">02 — CONTACT · 联系我</p>
      <div class="contact-email-row">
        <a class="foot-mail" href="{MAILTO}">{EMAIL}</a>
        <button class="copy-email" type="button">复制邮箱</button>
      </div>
    </div>
  </section>
</main>

{footer(".")}"""
    write(rel, fixed_head(rel, "关于｜摄影师介绍与拍摄理念",
        "摄影师介绍：了解作品归档方式与授权原则，以及拍摄日期与参数来自 JPEG 原始 EXIF 的处理口径。适合在约拍或购图前判断合作方式是否契合。",
        "关于｜摄影师介绍与拍摄理念", "器材、归档方式与作品授权原则。", "website", ld) + body)


def build_404():
    rel = "404.html"
    ld = {"@context": "https://schema.org", "@type": "WebPage",
          "name": f"页面未找到｜{SITE_NAME}", "url": f"{BASE}/{rel}",
          "description": "所访问的页面未找到。可返回首页或按系列浏览全部摄影作品。",
          "inLanguage": "zh-CN"}
    body = f"""<body data-page="404" id="top">
{chrome(".", "404")}
<main class="site-main" id="main">
  <section class="not-found">
    <span class="not-found-code" aria-hidden="true">404</span>
    <h1>页面未找到</h1>
    <p class="not-found-note">链接可能已变更，或照片尚未发布。</p>
    <div class="not-found-actions">
      <a class="text-link" href="./index.html">返回首页</a>
      <a class="text-link" href="./index.html#works">浏览系列</a>
    </div>
  </section>
</main>

{footer(".")}"""
    write(rel, fixed_head(rel, f"页面未找到｜{SITE_NAME}",
        "所访问的页面未找到。可返回首页或按系列浏览全部摄影作品。",
        f"页面未找到｜{SITE_NAME}", "所访问的页面未找到，可返回首页或浏览系列。", "website", ld) + body)


def build_sitemap(series, photos):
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
    path.write_text(text, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="由 JSON 生成 Starglow 全站 113 个静态 HTML 与 SEO 基线")
    ap.parse_args()
    series = json.loads((ROOT / "data" / "series.json").read_text(encoding="utf-8"))
    photos = json.loads((ROOT / "data" / "photos.json").read_text(encoding="utf-8"))
    series.sort(key=lambda x: x["order"])
    series_by_id = {s["id"]: s for s in series}
    photos_by_series = {s["id"]: [] for s in series}
    for p in photos:
        photos_by_series[p["seriesId"]].append(p)
    for lst in photos_by_series.values():
        lst.sort(key=lambda x: x["order"])
    globals()["PHOTOS_BY_SERIES"] = photos_by_series
    globals()["SERIES_ID_BY_SLUG"] = {s["slug"]: s["id"] for s in series}

    build_home(series, photos, photos_by_series)
    build_series_pages(series, photos_by_series)
    build_photo_pages(series, photos, photos_by_series, series_by_id)
    build_about()
    build_404()
    n_sitemap = build_sitemap(series, photos)
    og_bytes = build_og_default(photos)
    patch_render(photos)
    print(f"[done] HTML={1 + len(series) + len(photos) + 2}（含 404）；sitemap={n_sitemap}；og-default.jpg={og_bytes} B")


if __name__ == "__main__":
    main()
