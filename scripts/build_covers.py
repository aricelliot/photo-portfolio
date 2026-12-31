#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 7 个系列的全屏封面高清图（assets/covers/<slug>-<width>w.jpg）与 data/covers.json。

背景：分类封面为 100svh 全屏展示层，原派生 full 图受单张 480 KB 预算限制被压到 1600–2400w，
高分屏/全屏下偏糊。本脚本直接读取 G:\\修好的 原图（只读），为每个系列当前 coverPhotoId
生成 1280w / 1920w / 2880w 三档封面（质量 80、渐进式、剥离全部 EXIF），供 <img srcset>
按屏幕密度选择；不改动 assets/photos/ 下的派生图与 data/photos.json 契约。

用法（仓库根执行）：
    python scripts/build_covers.py
"""
import json
import os
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(r"G:\修好的")
FOLDERS = {
    "guilin": "桂林",
    "xizang": "西藏",
    "qinghai": "青海",
    "guizhou": "贵州",
    "xiamen": "厦门",
    "sunrise-sunset": "日出日落",
    "nian": "年",
}
WIDTHS = [1280, 1920, 2880]
QUALITY = 80


def main():
    series = json.loads((ROOT / "data/series.json").read_text(encoding="utf-8"))
    photos = json.loads((ROOT / "data/photos.json").read_text(encoding="utf-8"))
    outdir = ROOT / "assets/covers"
    outdir.mkdir(parents=True, exist_ok=True)
    manifest = {}
    total = 0
    for s in sorted(series, key=lambda x: x["order"]):
        slug = s["slug"]
        cover = next(p for p in photos if p["id"] == s["coverPhotoId"])
        folder = FOLDERS[slug]
        files = sorted(
            [f for f in os.listdir(SRC / folder) if f.lower().endswith((".jpg", ".jpeg"))],
            key=lambda x: x.lower(),
        )
        src = SRC / folder / files[cover["order"] - 1]
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        cands = []
        for w in WIDTHS:
            if w > im.width:
                continue
            h = round(im.height * w / im.width)
            out = outdir / f"{slug}-{w}w.jpg"
            im.resize((w, h), Image.LANCZOS).save(
                out, "JPEG", quality=QUALITY, optimize=True, progressive=True
            )
            size = out.stat().st_size
            total += size
            cands.append({"src": f"assets/covers/{slug}-{w}w.jpg", "width": w, "height": h})
            print(f"{slug:14s} {w}w  {w}x{h}  {size / 1024:.0f} KB  <- {folder}/{files[cover['order'] - 1]}")
        if not cands:
            raise SystemExit(f"[ERROR] {slug}: 原图尺寸不足以生成封面 {im.size}")
        pick = next((c for c in cands if c["width"] == 1920), cands[-1])
        manifest[slug] = {
            "coverPhotoId": cover["id"],
            "src": pick["src"],
            "width": pick["width"],
            "height": pick["height"],
            "srcset": cands,
        }
    (ROOT / "data/covers.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    n_files = sum(len(m["srcset"]) for m in manifest.values())
    print(f"[done] covers={len(manifest)} files={n_files} total={total / 1048576:.2f} MB -> data/covers.json")


if __name__ == "__main__":
    main()
