#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从只读源目录 G:\\修好的 生成 data/*.json 与 206 个无 EXIF 派生 JPEG。

严格遵循 docs/site-spec.md 第 5.2 / 5.3 / 5.3.1 / 5.4 / 7.1 / 7.2 / 7.3 节：
- 仅收 .jpg/.jpeg 共 103 张，排除 .dng；只读源文件，绝不修改或移动。
- 仅读取白名单 EXIF 标签；严禁访问 GPSInfoIFD(34853)；派生图不写 exif 参数。
- 等比不裁切不放大；thumb 800w，full 横幅 2400w / 竖幅 2000w（长边 ≤2400）。
- 超大图 贵州/未标题-1_2.jpg 在独立子进程 120s / 1.5GB 守卫下 draft + thumbnail。

用法（仓库根执行）：
    python scripts/build_photos.py
    python scripts/build_photos.py --source "G:\\修好的"
    python scripts/build_photos.py --worker-large <src> <full_out> <thumb_out>   # 内部子进程
"""

import argparse
import ctypes
import datetime
import json
import os
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = Path(r"G:\修好的")

# (order, 源文件夹中文名, 固定 slug, location 口径)
SERIES_MAP = [
    (1, "桂林", "guilin", "桂林"),
    (2, "西藏", "xizang", "西藏"),
    (3, "青海", "qinghai", "青海"),
    (4, "贵州", "guizhou", "贵州"),
    (5, "厦门", "xiamen", "厦门"),
    (6, "日出日落", "sunrise-sunset", "地点未详"),
    (7, "年", "nian", "地点未详"),
]

# 系列封面指定（用户 2026-12-31 指定；未列出的系列默认取 order=1）
COVER_OVERRIDES = {
    "xizang": "p-2025-014",   # DSC_2195.jpg（西藏 14）
    "qinghai": "p-2026-027",  # DSC_0980.jpg（青海 13）
    "guizhou": "p-2026-042",  # 未标题-1_1.jpg（贵州 11）
    "nian": "p-2026-061",     # DSC_3819.jpg（年 17）
}

# EXIF 白名单（IFD0 与 ExifIFD）；绝不包含 34853 GPSInfoIFD
TAG_MAKE = 271
TAG_MODEL = 272
TAG_ORIENTATION = 274
TAG_DATETIME = 306
TAG_EXPOSURE_TIME = 33434
TAG_FNUMBER = 33437
TAG_ISOSPEED = 34855
TAG_PHOTOGRAPHIC_SENSITIVITY = 41988
TAG_DATETIME_ORIGINAL = 36867
TAG_LENS_MAKE = 42035
TAG_LENS_MODEL = 42036
EXIF_IFD = 0x8769

LARGE_REL = Path("贵州") / "未标题-1_2.jpg"
LARGE_MAX_PIXELS = 400_000_000
WORKER_TIMEOUT = 120
MEM_LIMIT_BYTES = 1_500_000_000

THUMB_TARGET_W = 800
FULL_LONG_EDGE = 2400
FULL_PORTRAIT_W = 2000
THUMB_QUALITY = (80, 78)
FULL_QUALITY = (84, 82)
THUMB_MAX_BYTES = 120 * 1024
FULL_MAX_BYTES = 480 * 1024  # 2400w 目标上限；极限高噪图按 600 KB 硬上限逐级降宽
FULL_HARD_CAP = 600 * 1024
FULL_WIDTH_LADDER = (2400, 2000, 1800, 1600, 1400, 1200)
THUMB_WIDTH_LADDER = (800, 720, 640)


def is_jpeg(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in (".jpg", ".jpeg")


CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def clean_text(value):
    """统一清理 EXIF 字符串：去除 NUL/控制字符并裁剪首尾空白。"""
    if value is None:
        return ""
    s = value if isinstance(value, str) else str(value)
    s = s.replace("\x00", "")
    s = CTRL_RE.sub("", s)
    return s.strip()


def to_float(value):
    """把 Pillow IFDRational / tuple / str / float 转为有限正浮点数。"""
    if value is None:
        return None
    try:
        if hasattr(value, "numerator") and hasattr(value, "denominator"):
            if not value.denominator:
                return None
            v = float(value.numerator) / float(value.denominator)
        elif isinstance(value, (tuple, list)) and len(value) == 2 and value[1]:
            v = float(value[0]) / float(value[1])
        elif isinstance(value, (int, float)):
            v = float(value)
        else:
            s = clean_text(value)
            if "/" in s:
                a, b = s.split("/", 1)
                b = float(b)
                if not b:
                    return None
                v = float(a) / b
            else:
                v = float(s)
        return v if (v == v and v not in (float("inf"), float("-inf"))) else None
    except (TypeError, ValueError, ZeroDivisionError, OverflowError):
        return None


def fmt_decimal(value, allow_zero=False):
    v = to_float(value)
    if v is None or (v <= 0 and not allow_zero):
        return None
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    return s if s and s != "-0" else None


def fmt_focal(value):
    s = fmt_decimal(value)
    return f"{s}mm" if s else "未记录"


def fmt_aperture(value):
    s = fmt_decimal(value)
    return f"f/{s}" if s else "未记录"


def fmt_shutter(value):
    v = to_float(value)
    if v is None or v <= 0:
        return "未记录"
    if v < 1:
        denom = round(1.0 / v)
        if denom > 0 and abs(1.0 / denom - v) <= max(0.0005, v * 0.01):
            return f"1/{denom}s"
        return f"{v:.3f}".rstrip("0").rstrip(".") + "s"
    s = fmt_decimal(v)
    return f"{s}s" if s else "未记录"


def fmt_camera(make, model):
    mk = clean_text(make)
    md = clean_text(model)
    if mk and md:
        if md.lower().startswith(mk.lower()):
            return md
        first_word = mk.split()[0].lower() if mk.split() else ""
        if first_word and md.lower().startswith(first_word):
            return md
        return f"{mk} {md}"
    return md or mk or "未记录"


def fmt_lens(lens_make, lens_model):
    lm = clean_text(lens_model)
    mk = clean_text(lens_make)
    if lm and mk and not lm.lower().startswith(mk.lower()):
        return f"{mk} {lm}"
    return lm or "未记录"


def parse_date(raw):
    if raw is None:
        return None
    m = re.match(r"^(\d{4}):(\d{2}):(\d{2})", clean_text(raw))
    if not m:
        return None
    try:
        d = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        return d.isoformat()
    except ValueError:
        return None


def read_exif(path: Path, allow_large: bool = False):
    """只读取白名单 EXIF 标签；不调用 get_ifd(0x8825)，不读 GPS。"""
    if allow_large:
        Image.MAX_IMAGE_PIXELS = LARGE_MAX_PIXELS
    else:
        Image.MAX_IMAGE_PIXELS = 178_956_970
    with Image.open(path) as im:
        orig_w, orig_h = im.size
        ifd0 = im.getexif()
        try:
            exif_ifd = ifd0.get_ifd(EXIF_IFD)
        except Exception:
            exif_ifd = {}

        def get(tag):
            if tag in exif_ifd:
                return exif_ifd[tag]
            return ifd0.get(tag)

        orientation = ifd0.get(TAG_ORIENTATION, 1)
        swapped = orientation in (5, 6, 7, 8)
        width, height = (orig_h, orig_w) if swapped else (orig_w, orig_h)
        iso_raw = get(TAG_ISOSPEED)
        if iso_raw is None:
            iso_raw = get(TAG_PHOTOGRAPHIC_SENSITIVITY)
        iso_val = to_float(iso_raw)
        iso = int(iso_val) if iso_val is not None and iso_val >= 1 else 0

        dt = parse_date(get(TAG_DATETIME_ORIGINAL)) or parse_date(get(TAG_DATETIME))
        return {
            "width": width,
            "height": height,
            "camera": fmt_camera(get(TAG_MAKE), get(TAG_MODEL)),
            "lens": fmt_lens(get(TAG_LENS_MAKE), get(TAG_LENS_MODEL)),
            "focalLength": fmt_focal(get(37386)),
            "aperture": fmt_aperture(get(TAG_FNUMBER)),
            "shutter": fmt_shutter(get(TAG_EXPOSURE_TIME)),
            "iso": iso,
            "date": dt or "未记录",
            "year": int(dt[:4]) if dt else 0,
        }


def target_full_size(w: int, h: int, cap_w: int = FULL_LONG_EDGE):
    """横幅 2400w、竖幅 2000w，长边 ≤2400，不放大。"""
    if w >= h:
        fw = min(w, cap_w)
    else:
        fw = min(w, FULL_PORTRAIT_W, cap_w, int(round(FULL_LONG_EDGE * w / h)))
    fh = max(1, int(round(h * fw / w)))
    return fw, fh


def target_thumb_size(w: int, h: int, fw: int, cap_w: int = THUMB_TARGET_W):
    tw = min(cap_w, w, fw)
    th = max(1, int(round(h * tw / w)))
    return tw, th


def save_jpeg(image, out_path: Path, quality: int):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(out_path, format="JPEG", quality=quality, optimize=True, progressive=True)
    size = out_path.stat().st_size
    with Image.open(out_path) as check:
        if len(check.getexif()) != 0:
            raise RuntimeError(f"{out_path.name} 仍含 EXIF 元数据")
    return size


def derive_full(rgb, orig_w, orig_h, out_path: Path):
    """按 2400w/2000w 目标生成；若高噪图超预算，保持质量 82–86 逐级降宽。"""
    for cap_w in FULL_WIDTH_LADDER:
        fw, fh = target_full_size(orig_w, orig_h, cap_w)
        cap = FULL_MAX_BYTES
        full = rgb if rgb.size == (fw, fh) else rgb.resize((fw, fh), Image.Resampling.LANCZOS)
        for q in FULL_QUALITY:
            size = save_jpeg(full, out_path, q)
            if size <= cap:
                return (fw, fh, size)
    return (fw, fh, size)


def derive_thumb(full, orig_w, orig_h, fw, out_path: Path):
    for cap_w in THUMB_WIDTH_LADDER:
        tw, th = target_thumb_size(orig_w, orig_h, fw, cap_w)
        thumb = full if full.size == (tw, th) else full.resize((tw, th), Image.Resampling.LANCZOS)
        for q in THUMB_QUALITY:
            size = save_jpeg(thumb, out_path, q)
            if size <= THUMB_MAX_BYTES:
                return (tw, th, size)
    return (tw, th, size)


def derive_from_image(rgb, orig_w, orig_h, full_path: Path, thumb_path: Path):
    full_info = derive_full(rgb, orig_w, orig_h, full_path)
    fw, fh = full_info[0], full_info[1]
    with Image.open(full_path) as saved_full:
        thumb_info = derive_thumb(saved_full.convert("RGB"), orig_w, orig_h, fw, thumb_path)
    return full_info, thumb_info


def derive_normal(src: Path, full_path: Path, thumb_path: Path):
    Image.MAX_IMAGE_PIXELS = 178_956_970
    with Image.open(src) as raw:
        im = ImageOps.exif_transpose(raw)
        im.load()
        w, h = im.size
        return derive_from_image(im.convert("RGB"), w, h, full_path, thumb_path)


def derive_large_worker(src: Path, full_path: Path, thumb_path: Path):
    """贵州/未标题-1_2.jpg 专用：白名单放宽 + draft + thumbnail，不展开 285MP RGB。"""
    Image.MAX_IMAGE_PIXELS = LARGE_MAX_PIXELS
    with Image.open(src) as raw:
        orig_w, orig_h = raw.size
        raw.draft("RGB", (2400, 2400))
        im = ImageOps.exif_transpose(raw)
        im.load()
        im.thumbnail((2400, 2400), Image.Resampling.LANCZOS)
        full_info, thumb_info = derive_from_image(im.convert("RGB"), orig_w, orig_h, full_path, thumb_path)
    print(json.dumps({"full": list(full_info), "thumb": list(thumb_info)}))


def _win_job_memory_limit(mem_bytes: int):
    """Windows 下用 JobObject 给子进程设置硬内存上限；失败返回 None。"""
    if os.name != "nt":
        return None
    try:
        class IO_COUNTERS(ctypes.Structure):
            _fields_ = [("ReadOperationCount", ctypes.c_ulonglong),
                        ("WriteOperationCount", ctypes.c_ulonglong),
                        ("OtherOperationCount", ctypes.c_ulonglong),
                        ("ReadTransferCount", ctypes.c_ulonglong),
                        ("WriteTransferCount", ctypes.c_ulonglong),
                        ("OtherTransferCount", ctypes.c_ulonglong)]

        class JOB_OBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
            _fields_ = [("PerProcessUserTimeLimit", ctypes.c_longlong),
                        ("PerJobUserTimeLimit", ctypes.c_longlong),
                        ("LimitFlags", ctypes.c_ulong),
                        ("MinimumWorkingSetSize", ctypes.c_size_t),
                        ("MaximumWorkingSetSize", ctypes.c_size_t),
                        ("ActiveProcessLimit", ctypes.c_ulong),
                        ("Affinity", ctypes.c_size_t),
                        ("PriorityClass", ctypes.c_ulong),
                        ("SchedulingClass", ctypes.c_ulong)]

        class JOB_OBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
            _fields_ = [("BasicLimitInformation", JOB_OBJECT_BASIC_LIMIT_INFORMATION),
                        ("IoInfo", IO_COUNTERS),
                        ("ProcessMemoryLimit", ctypes.c_size_t),
                        ("JobMemoryLimit", ctypes.c_size_t),
                        ("PeakProcessMemoryUsed", ctypes.c_size_t),
                        ("PeakJobMemoryUsed", ctypes.c_size_t)]

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CreateJobObjectW.restype = ctypes.c_void_p
        kernel32.CreateJobObjectW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p]
        job = kernel32.CreateJobObjectW(None, None)
        if not job:
            return None
        info = JOB_OBJECT_EXTENDED_LIMIT_INFORMATION()
        info.BasicLimitInformation.LimitFlags = 0x2000  # JOB_OBJECT_LIMIT_PROCESS_MEMORY
        info.ProcessMemoryLimit = mem_bytes
        ok = kernel32.SetInformationJobObject(ctypes.c_void_p(job), 9,
                                               ctypes.byref(info), ctypes.sizeof(info))
        if not ok:
            kernel32.CloseHandle(ctypes.c_void_p(job))
            return None
        return job
    except Exception:
        return None


def run_large_guarded(src: Path, full_path: Path, thumb_path: Path):
    cmd = [sys.executable, str(Path(__file__).resolve()), "--worker-large",
           str(src), str(full_path), str(thumb_path)]
    job = _win_job_memory_limit(MEM_LIMIT_BYTES)
    guard = "JobObject 1.5GB + 120s" if job else "120s"
    try:
        if os.name == "nt":
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if job:
                ctypes.WinDLL("kernel32").AssignProcessToJobObject(ctypes.c_void_p(job),
                                                                   ctypes.c_void_p(proc._handle))
            try:
                out, err = proc.communicate(timeout=WORKER_TIMEOUT)
            except subprocess.TimeoutExpired:
                proc.kill()
                out, err = proc.communicate()
                raise RuntimeError("超大图子进程超时 120s")
        else:
            import resource
            def limit():
                resource.setrlimit(resource.RLIMIT_AS, (MEM_LIMIT_BYTES, MEM_LIMIT_BYTES))
            done = subprocess.run(cmd, capture_output=True, text=True, timeout=WORKER_TIMEOUT,
                                  preexec_fn=limit)
            out, err = done.stdout, done.stderr
            if done.returncode != 0:
                raise RuntimeError(err.strip()[:300] or "子进程非零退出")
        payload = json.loads(out.strip().splitlines()[-1])
        return payload, guard
    finally:
        if job:
            ctypes.WinDLL("kernel32").CloseHandle(ctypes.c_void_p(job))


def discover(src_root: Path):
    records = []
    for order, folder, slug, location in SERIES_MAP:
        folder_path = src_root / folder
        if not folder_path.is_dir():
            raise RuntimeError(f"缺少源分类目录：{folder_path}")
        files = [p for p in folder_path.iterdir() if is_jpeg(p)]
        files.sort(key=lambda p: (p.name.lower(), p.name))
        for idx, path in enumerate(files, start=1):
            records.append({
                "series_order": order,
                "series_folder": folder,
                "series_slug": slug,
                "series_id": "s-" + slug,
                "location": location,
                "order": idx,
                "title": f"{folder} {idx:02d}",
                "alt": f"{folder} {idx:02d} 风光摄影作品",
                "src": path,
                "is_large": (folder == LARGE_REL.parts[0] and path.name == LARGE_REL.parts[1]),
            })
    return records


def assign_ids(records):
    by_year = defaultdict(list)
    for r in records:
        by_year[r["exif"]["year"]].append(r)
    for year in sorted(by_year):
        group = sorted(by_year[year], key=lambda r: (r["series_order"], r["order"]))
        for seq, r in enumerate(group, start=1):
            pid = f"p-{year:04d}-{seq:03d}"
            r["photo_id"] = pid
            r["slug"] = pid.lower()
    # 唯一性硬校验
    for key in ("photo_id", "slug"):
        vals = [r[key] for r in records]
        if len(vals) != len(set(vals)):
            raise RuntimeError(f"{key} 存在重复，构建中止")


def deep_clean(obj):
    """写出 JSON 前递归清理所有字符串字段的 NUL/控制字符（兜底）。"""
    if isinstance(obj, str):
        return clean_text(obj)
    if isinstance(obj, list):
        return [deep_clean(x) for x in obj]
    if isinstance(obj, dict):
        return {k: deep_clean(v) for k, v in obj.items()}
    return obj


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(deep_clean(data), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="从只读源目录生成 7 系列 / 103 照片 JSON 与 206 派生 JPEG")
    ap.add_argument("--source", default=str(DEFAULT_SOURCE))
    ap.add_argument("--worker-large", nargs=3, metavar=("SRC", "FULL", "THUMB"),
                    help="内部子进程：处理超大图白名单文件")
    args = ap.parse_args()

    if args.worker_large:
        derive_large_worker(Path(args.worker_large[0]), Path(args.worker_large[1]),
                            Path(args.worker_large[2]))
        return 0

    src_root = Path(args.source)
    if not src_root.is_dir():
        print(f"ERROR: 源目录不存在: {src_root}", file=sys.stderr)
        return 2

    t0 = time.time()
    records = discover(src_root)
    print(f"[discover] 7 分类共 {len(records)} 张 JPEG（只读 {src_root}）")
    for rec in records:
        rec["exif"] = read_exif(rec["src"], allow_large=rec["is_large"])
    assign_ids(records)
    print(f"[ids] 103 个 photo-id / slug 唯一性校验通过；无日期 {sum(1 for r in records if r['exif']['year'] == 0)} 张")

    failures = []
    derived_count = 0
    total_bytes = 0
    for rec in records:
        pid = rec["photo_id"]
        slug = rec["series_slug"]
        full_rel = f"assets/photos/full/{slug}/{pid}-{{w}}w.jpg"
        thumb_rel = f"assets/photos/thumb/{slug}/{pid}-{{w}}w.jpg"
        # 先按目标宽度生成，再按真实像素宽度重命名（自适应降宽时保持一致）
        w0, h0 = rec["exif"]["width"], rec["exif"]["height"]
        fw0, fh0 = target_full_size(w0, h0)
        tw0, th0 = target_thumb_size(w0, h0, fw0)
        full_out = ROOT / full_rel.format(w=fw0)
        thumb_out = ROOT / thumb_rel.format(w=tw0)

        try:
            if rec["is_large"]:
                payload, guard = run_large_guarded(rec["src"], full_out, thumb_out)
                (fw, fh, fbytes), (tw, th, tbytes) = payload["full"], payload["thumb"]
                print(f"  [large-guard:{guard}] {rec['src'].name} -> full {fw}x{fh} ({fbytes} B), thumb {tw}x{th} ({tbytes} B)")
            else:
                (fw, fh, fbytes), (tw, th, tbytes) = derive_normal(rec["src"], full_out, thumb_out)
            full_p = f"assets/photos/full/{slug}/{pid}-{fw}w.jpg"
            thumb_p = f"assets/photos/thumb/{slug}/{pid}-{tw}w.jpg"
            # os.replace 原子覆盖既有同名目标（可重复执行），无需删除任何文件
            if full_out.name != Path(full_p).name:
                os.replace(full_out, ROOT / full_p)
            if thumb_out.name != Path(thumb_p).name:
                os.replace(thumb_out, ROOT / thumb_p)
            if fw < fw0:
                print(f"  [adaptive] {rec['src'].name}: full {fw0}w->{fw}w ({fbytes/1024:.0f} KB), thumb {tw}w ({tbytes/1024:.0f} KB)")
            rec["derived"] = {
                "width": fw, "height": fh,
                "thumbSrc": thumb_p, "fullSrc": full_p,
                "srcset": [
                    {"src": thumb_p, "width": tw, "height": th},
                    {"src": full_p, "width": fw, "height": fh},
                ],
            }
            derived_count += 2
            total_bytes += fbytes + tbytes
        except Exception as e:
            # 7.3 失败守卫：保留记录、派生路径置空降级占位，不阻塞其余 102 张；
            # 不做任何删除操作（残留的半成品文件由后续重跑覆盖）。
            rec["derived"] = {"width": 1200, "height": 800, "thumbSrc": "", "fullSrc": "", "srcset": []}
            failures.append((str(rec["src"]), f"{type(e).__name__}: {e}"))
            print(f"  [FAIL] {rec['src'].name}: {type(e).__name__}: {e}", file=sys.stderr)

    records.sort(key=lambda r: (r["series_order"], r["order"]))
    photos = []
    for rec in records:
        d = rec["derived"]
        e = rec["exif"]
        photos.append({
            "id": rec["photo_id"],
            "slug": rec["slug"],
            "seriesId": rec["series_id"],
            "title": rec["title"],
            "location": rec["location"],
            "date": e["date"],
            "year": e["year"],
            "caption": "",
            "alt": rec["alt"],
            "width": d["width"],
            "height": d["height"],
            "thumbSrc": d["thumbSrc"],
            "fullSrc": d["fullSrc"],
            "srcset": d["srcset"],
            "camera": e["camera"],
            "lens": e["lens"],
            "focalLength": e["focalLength"],
            "aperture": e["aperture"],
            "shutter": e["shutter"],
            "iso": e["iso"],
            "license": "All Rights Reserved",
            "order": rec["order"],
        })

    series = []
    for order, folder, slug, location in SERIES_MAP:
        group = [r for r in records if r["series_slug"] == slug]
        years = [r["exif"]["year"] for r in group if r["exif"]["year"] > 0]
        year = Counter(years).most_common(1)[0][0] if years else 0
        if years and min(years) != max(years):
            year_range = f"{min(years)}–{max(years)}"
        else:
            year_range = ""
        cover = COVER_OVERRIDES.get(slug) or min(group, key=lambda r: r["order"])["photo_id"]
        series.append({
            "id": "s-" + slug,
            "slug": slug,
            "title": folder,
            "subtitle": "",
            "description": f"{folder}共 {len(group)} 张作品，按相机原始文件名顺序排列。",
            "coverPhotoId": cover,
            "year": year,
            "yearRange": year_range,
            "order": order,
        })

    write_json(ROOT / "data" / "series.json", series)
    write_json(ROOT / "data" / "photos.json", photos)
    print(f"[done] series={len(series)} photos={len(photos)} 派生图={derived_count} 张 "
          f"合计={total_bytes/1048576:.2f} MB 用时={time.time()-t0:.1f}s")
    if failures:
        print("[WARN] 以下源图派生失败，已按 4.3 降级占位：", file=sys.stderr)
        for src, reason in failures:
            print(f"  - {src}: {reason}", file=sys.stderr)
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
