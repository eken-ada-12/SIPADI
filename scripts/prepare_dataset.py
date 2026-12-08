#!/usr/bin/env python3
"""Prepare SIPADI dataset sample (dry-run by default in workflow; copying requires explicit run).

This script DOES NOT train models or modify Django app/db/config.
It copies selected images into dataset/train|val|test/<label>/ when not --dry-run.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import os
import random
import re
import shutil
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

try:
    from PIL import Image
except Exception as e:  # pragma: no cover
    print(f"ERROR: Pillow diperlukan: {e}", file=sys.stderr)
    sys.exit(2)

try:
    import imagehash  # type: ignore

    HAS_IMAGEHASH = True
except Exception:
    HAS_IMAGEHASH = False


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}
LABEL_IDS = list(range(8))

_TRANSPOSE = getattr(Image, "Transpose", Image)
TRANSFORM_SPECS = [
    ("identity", None),
    ("flip_h", _TRANSPOSE.FLIP_LEFT_RIGHT),
    ("flip_v", _TRANSPOSE.FLIP_TOP_BOTTOM),
    ("rot90", _TRANSPOSE.ROTATE_90),
    ("rot180", _TRANSPOSE.ROTATE_180),
    ("rot270", _TRANSPOSE.ROTATE_270),
    ("transpose", _TRANSPOSE.TRANSPOSE),
    ("transverse", _TRANSPOSE.TRANSVERSE),
]
NAME_TIME_RE = re.compile(r"(20\d{6})[_\-]?(\d{6})")


@dataclass
class ImgRec:
    src: Path
    src_rel: str
    label: int
    source_id: str
    source_name: str
    license_status: str
    mapping_status: str
    mapping_path: str
    ext: str
    size_bytes: int
    md5: str = ""
    phash: str = ""
    phash_variants: List[str] = field(default_factory=list)
    width: int = 0
    height: int = 0
    status: str = "candidate"  # candidate/selected/rejected/not_selected
    reason: str = ""
    split: str = ""
    dst_rel: str = ""


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="SIPADI dataset preparation (sampled, stratified).")
    p.add_argument("--dry-run", action="store_true", help="Hanya laporan, tanpa menyalin file.")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--total-samples", type=int, default=500)
    p.add_argument("--min-size", type=int, default=64, help="Minimum width/height pixel.")
    p.add_argument("--include-augmented", action="store_true", help="Izinkan folder augmented (default false).")
    p.add_argument("--allow-empty-labels", action="store_true", help="Uji alur saja; laporan memberi peringatan keras.")
    p.add_argument("--exclude-labels", default="", help="Daftar label yang sengaja ditunda, dipisah koma (mis. 6). Tidak digagalkan; kuota tidak dibagikan.")
    p.add_argument("--mapping", default="scripts/dataset_mapping.json")
    p.add_argument("--out-dataset", default="dataset")
    p.add_argument("--manifest", default="dataset/manifest.csv")
    p.add_argument("--report-dir", default="reports", help="Direktori untuk CSV/JSON/HTML pendukung.")
    p.add_argument("--report-md", default="", help="Default: <report-dir>/dataset_report.md")
    p.add_argument("--report-csv", default="", help="Default: <report-dir>/dataset_report.csv")
    p.add_argument("--review-html", default="", help="Default: <report-dir>/review_konflik.html")
    p.add_argument("--phash-threshold", type=int, default=0, help="Max Hamming distance untuk duplikat persis phash (identity) di dalam label.")
    p.add_argument("--near-dup-threshold", type=int, default=10, help="Ambang Hamming phash untuk grup near-duplicate dan group-split.")
    p.add_argument("--cross-transform-threshold", type=int, default=4, help="Ambang Hamming transform-aware untuk konflik lintas label (default 4, berdasarkan audit).")
    p.add_argument("--burst-gap-seconds", type=int, default=10, help="Jeda maksimum antarfoto berurutan untuk burst grouping (default 10 detik, berdasarkan audit).")
    p.add_argument("--burst-max-span-seconds", type=int, default=120, help="Span maksimum satu sesi burst (default 120 detik, berdasarkan audit).")
    p.add_argument("--no-transform-dedup", action="store_true", help="Matikan pencocokan flip/rotasi 90/180/270; hanya identity phash.")
    p.add_argument("--no-burst-grouping", action="store_true", help="Matikan burst grouping berbasis timestamp nama file.")
    p.add_argument("--group-split", action="store_true", help="Kelompokkan gambar mirip/burst agar tidak terpecah lintas split.")
    return p.parse_args()


def load_mapping(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def iter_source_files(root: Path, mapping_path: str) -> List[Path]:
    p = (root / mapping_path).resolve()
    if not p.exists():
        return []
    if p.is_file():
        return [p]
    files = [x for x in p.rglob("*") if x.is_file()]
    return files


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def phash_int(ph: str) -> Optional[int]:
    if not ph:
        return None
    try:
        return int(ph, 16)
    except Exception:
        return None


def phash_audit_style(im: Image.Image) -> str:
    g = im.convert("L").resize((256, 256))
    return str(imagehash.phash(g))


def compute_phash_variants(im: Image.Image, ph: str) -> List[str]:
    if not HAS_IMAGEHASH:
        return []
    variants: List[str] = []
    g = im.convert("L").resize((256, 256))
    for _name, op in TRANSFORM_SPECS:
        try:
            variant = g if op is None else g.transpose(op)
            variants.append(str(imagehash.phash(variant)))
        except Exception:
            variants.append("")
    if variants and not variants[0] and ph:
        variants[0] = ph
    return variants


def validate_image(path: Path, min_size: int, with_variants: bool = True) -> Tuple[bool, str, int, int, str, str, List[str]]:
    ext = path.suffix.lower()
    if ext not in IMAGE_EXTS:
        return False, f"ext_not_allowed:{ext}", 0, 0, "", "", []
    try:
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            im = im.convert("RGB")
            w, h = im.size
            if w < min_size or h < min_size:
                return False, f"too_small:{w}x{h}<min{min_size}", w, h, "", "", []
            # compute hashes; phash memakai praproses audit (grayscale 256x256)
            md5 = md5_file(path)
            ph = phash_audit_style(im) if HAS_IMAGEHASH else ""
            variants = compute_phash_variants(im, ph) if (with_variants and ph) else ([ph] if ph else [])
            return True, "ok", w, h, md5, ph, variants
    except Exception as e:
        return False, f"invalid_or_corrupt:{type(e).__name__}", 0, 0, "", "", []


def rec_variants(r: ImgRec) -> List[str]:
    if r.phash_variants:
        return r.phash_variants
    return [r.phash] if r.phash else []


def variant_ints(r: ImgRec) -> List[int]:
    return [v for v in (phash_int(ph) for ph in rec_variants(r)) if v is not None]


def transform_match(a: ImgRec, b: ImgRec) -> Tuple[Optional[int], str, str]:
    ai = variant_ints(a)
    bi = variant_ints(b)
    if not ai or not bi:
        return None, "none", "none"
    best: Tuple[Optional[int], str, str] = (None, "none", "none")
    for idx_a, ha in enumerate(ai):
        d = (ha ^ bi[0]).bit_count()
        if best[0] is None or d < best[0]:
            best = (d, TRANSFORM_SPECS[idx_a][0] if idx_a < len(TRANSFORM_SPECS) else "variant", "identity")
    for idx_b, hb in enumerate(bi):
        d = (ai[0] ^ hb).bit_count()
        if best[0] is None or d < best[0]:
            best = (d, "identity", TRANSFORM_SPECS[idx_b][0] if idx_b < len(TRANSFORM_SPECS) else "variant")
    return best


def pair_distance(a: ImgRec, b: ImgRec, use_transform: bool) -> Tuple[Optional[int], str, str]:
    if use_transform:
        return transform_match(a, b)
    ha, hb = phash_int(a.phash), phash_int(b.phash)
    if ha is None or hb is None:
        return None, "none", "none"
    return (ha ^ hb).bit_count(), "identity", "identity"


def parse_file_time(stem: str) -> Optional[Tuple[str, int]]:
    m = NAME_TIME_RE.search(stem)
    if not m:
        return None
    date_key, hms = m.group(1), m.group(2)
    hh, mm, ss = int(hms[0:2]), int(hms[2:4]), int(hms[4:6])
    if hh > 23 or mm > 59 or ss > 59:
        return None
    return date_key, hh * 3600 + mm * 60 + ss


def build_transform_groups(
    records: List[ImgRec],
    threshold: int,
    use_transform: bool = True,
    burst_gap: Optional[int] = 10,
    burst_span: Optional[int] = 120,
) -> Dict[int, int]:
    n = len(records)
    parent = list(range(n))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a: int, b: int) -> None:
        pa, pb = find(a), find(b)
        if pa != pb:
            parent[pb] = pa

    for i in range(n):
        if not rec_variants(records[i]):
            continue
        for j in range(i + 1, n):
            if not rec_variants(records[j]):
                continue
            d, _ta, _tb = pair_distance(records[i], records[j], use_transform)
            if d is not None and d <= threshold:
                union(i, j)

    if burst_gap is not None and burst_gap >= 0:
        timed: Dict[int, List[Tuple[str, int, int]]] = defaultdict(list)
        for idx, r in enumerate(records):
            t = parse_file_time(Path(r.src_rel).stem)
            if t is not None:
                timed[r.label].append((t[0], t[1], idx))
        for items in timed.values():
            items.sort(key=lambda x: (x[0], x[1], x[2]))
            session: List[int] = []
            session_date = ""
            session_start = 0
            last_sec = 0
            for date_key, sec, idx in items:
                too_far = bool(session) and (
                    date_key != session_date
                    or (sec - last_sec) > burst_gap
                    or (burst_span is not None and (sec - session_start) > burst_span)
                )
                if too_far:
                    for member in session[1:]:
                        union(session[0], member)
                    session = []
                if not session:
                    session_date, session_start = date_key, sec
                session.append(idx)
                last_sec = sec
            for member in session[1:]:
                union(session[0], member)

    return {i: find(i) for i in range(n)}


def build_near_groups(records: List[ImgRec], threshold: int) -> Dict[int, int]:
    return build_transform_groups(records, threshold, use_transform=False, burst_gap=None, burst_span=None)


def compute_base_targets(total: int, labels: List[int], seed: int) -> Dict[int, int]:
    n = len(labels)
    base = total // n
    rem = total % n
    rng = random.Random(seed)
    ordered = list(labels)
    rng.shuffle(ordered)  # deterministic by seed
    bonus = set(ordered[:rem])
    return {lbl: base + (1 if lbl in bonus else 0) for lbl in labels}


def allocate_targets(available: Dict[int, int], total: int, seed: int, allow_empty: bool, excluded: set) -> Tuple[Dict[int, int], List[str]]:
    warnings: List[str] = []
    excluded = set(excluded or [])
    active = [l for l in LABEL_IDS if l not in excluded and available.get(l, 0) > 0]
    empty = [l for l in LABEL_IDS if l not in excluded and available.get(l, 0) == 0]
    if empty and not allow_empty:
        msg = (
            "Label kosong terdeteksi: "
            + ", ".join(str(e) for e in empty)
            + ". Skrip berhenti sesuai aturan (tidak membagikan kuota label kosong). "
            + "Gunakan --allow-empty-labels hanya untuk uji alur atau --exclude-labels untuk label yang sengaja ditunda."
        )
        raise RuntimeError(msg)
    if not active:
        raise RuntimeError("Tidak ada label dengan data tersedia.")

    target_labels = active if (empty or excluded) else LABEL_IDS
    targets = compute_base_targets(total, target_labels, seed)

    for l in LABEL_IDS:
        targets.setdefault(l, 0)
    for l in excluded:
        targets[l] = 0
    if empty:
        for l in empty:
            targets[l] = 0
        warnings.append(
            "PERINGATAN KERAS: --allow-empty-labels aktif. Dataset tidak mewakili 8 kelas. "
            f"Label kosong: {empty}. Kuota label kosong TIDAK dibagikan."
        )
    if excluded:
        warnings.append(
            f"Label ditunda via --exclude-labels: {sorted(excluded)}. Label ditunda tidak dihitung dalam target; total {total} dibagi ke label aktif (sesuai point 5). Kuota label KOSONG tetap tidak dibagikan."
        )

    # Redistribute only among labels that HAVE data but less than target.
    # Labels with 0 data are never increased.
    for _ in range(10000):
        deficits = [l for l in active if targets[l] > available.get(l, 0)]
        if not deficits:
            break
        for l in deficits:
            excess = targets[l] - available[l]
            targets[l] = available[l]
            donors = [d for d in active if available.get(d, 0) > targets[d]]
            if not donors or excess <= 0:
                warnings.append(f"Label {l} kekurangan data: target {targets[l]+excess}, tersedia {available[l]}.")
                continue
            # distribute evenly among donors with remaining capacity, deterministic
            donors_sorted = sorted(donors, key=lambda x: (available[x] - targets[x], x), reverse=True)
            i = 0
            guard = 0
            while excess > 0 and guard < 100000:
                d = donors_sorted[i % len(donors_sorted)]
                if available[d] > targets[d]:
                    targets[d] += 1
                    excess -= 1
                i += 1
                guard += 1
                if all(available[x] <= targets[x] for x in donors_sorted):
                    break
            if excess > 0:
                warnings.append(f"Sisa kuota {excess} untuk label {l} tidak bisa dibagikan (kapasitas habis).")
    final_total = sum(targets.values())
    if final_total != total:
        warnings.append(f"Total final {final_total} != target {total} karena keterbatasan data/aturan.")
    return targets, warnings


def phash_obj(ph: str):
    if not HAS_IMAGEHASH or not ph:
        return None
    try:
        return imagehash.hex_to_hash(ph)
    except Exception:
        return None


def stratified_split(
    items: List[ImgRec],
    seed: int,
    group_split: bool = False,
    near_thr: int = 10,
    use_transform: bool = True,
    burst_gap: Optional[int] = 10,
    burst_span: Optional[int] = 120,
) -> None:
    by_label: Dict[int, List[ImgRec]] = defaultdict(list)
    for r in items:
        by_label[r.label].append(r)
    rng = random.Random(seed)
    for label, recs in by_label.items():
        n = len(recs)
        if n == 0:
            continue
        if group_split and HAS_IMAGEHASH:
            gmap = build_transform_groups(
                recs, near_thr, use_transform=use_transform, burst_gap=burst_gap, burst_span=burst_span
            )
            clusters: Dict[int, List[ImgRec]] = defaultdict(list)
            for i, r in enumerate(recs):
                clusters[gmap[i]].append(r)
            units = list(clusters.values())
            rng.shuffle(units)
            target = {"train": max(1, int(round(n * 0.70))) if n>=3 else n, "val": max(1, int(round(n * 0.15))) if n>=3 else 0}
            target["test"] = n - target["train"] - target["val"]
            if n>=3:
                if target["val"] < 1: target["val"]=1; target["train"]=max(1,target["train"]-1)
                if target["test"] < 1:
                    target["test"]=1
                    if target["train"]>1: target["train"]-=1
                    elif target["val"]>1: target["val"]-=1
                while sum(target.values())>n:
                    for k in ["train","val","test"]:
                        if target[k]>1 and sum(target.values())>n: target[k]-=1
                while sum(target.values())<n: target["train"]+=1
            counts = {"train":0,"val":0,"test":0}
            order=["train","val","test"]
            for unit in sorted(units, key=len, reverse=True):
                best=max(order, key=lambda s:(target[s]-counts[s], -order.index(s)))
                for r in unit: r.split=best
                counts[best]+=len(unit)
            # ensure no empty split when possible by moving singleton units
            if n>=3:
                for s in order:
                    if counts[s]==0:
                        moved=False
                        for unit in units:
                            if len(unit)==1 and counts[unit[0].split]>1:
                                old=unit[0].split; unit[0].split=s; counts[old]-=1; counts[s]+=1; moved=True; break
                        if not moved:
                            # move one item from largest split (breaks group only as last resort) - avoid; keep warning via imbalance
                            pass
            continue
        rng.shuffle(recs)
        n_train = max(1, int(round(n * 0.70))) if n >= 3 else n
        n_val = max(1, int(round(n * 0.15))) if n >= 3 else 0
        n_test = n - n_train - n_val
        if n >= 3:
            if n_val < 1:
                n_val = 1; n_train = max(1, n_train - 1)
            if n_test < 1:
                n_test = 1
                if n_train > 1:
                    n_train -= 1
                elif n_val > 1:
                    n_val -= 1
            while n_train + n_val + n_test > n:
                if n_train > 1: n_train -= 1
                elif n_val > 1: n_val -= 1
                else: n_test -= 1
            while n_train + n_val + n_test < n:
                n_train += 1
        splits = (["train"] * n_train) + (["val"] * n_val) + (["test"] * n_test)
        splits = splits[:n] + ["train"] * max(0, n - len(splits))
        for rec, sp in zip(recs, splits):
            rec.split = sp


def safe_copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def analyze_savar_filenames(mapping: dict, root: Path) -> List[dict]:
    rows = []
    for s in mapping.get("sources", []):
        if s.get("id") != "mendeley_sjkptpgv79":
            continue
        for mp in s.get("mapping", []):
            p = (root / mp["path"]).resolve()
            files = [x for x in p.rglob("*") if x.is_file()] if p.exists() else []
            stems = [f.stem for f in files]
            patterns = Counter()
            base_groups = defaultdict(list)
            for f, stem in zip(files, stems):
                low = stem.lower()
                tags = []
                if re.search(r"(^|[_\-\s])(aug|flip|rot|rotate|copy|mirror|trans|zoom|blur|crop|bright|dark)([_\-\s]|$)", low):
                    tags.append("aug_keyword")
                if re.search(r"\(\d+\)$", stem):
                    tags.append("paren_number")
                if re.search(r"[_\-]\d+$", stem):
                    tags.append("trailing_number")
                if re.search(r"\d{4,}", stem):
                    tags.append("long_number")
                if not tags:
                    tags.append("plain")
                pat = "+".join(sorted(tags))
                patterns[pat] += 1
                # base normalization: strip common variant markers
                base = re.sub(r"\s*\(\d+\)$", "", stem)
                base = re.sub(r"(?i)([_\-])(aug|flip|rot|rotate|copy|mirror|trans|zoom|blur|crop|bright|dark)([_\-]?\d*)$", "", base)
                base = re.sub(r"[_\-]\d+$", "", base)
                base_groups[base.lower()].append(str(f.relative_to(root)).replace("\\", "/"))
            multi = [(b, v) for b, v in base_groups.items() if len(v) > 1]
            multi.sort(key=lambda x: len(x[1]), reverse=True)
            rows.append({
                "path": mp["path"], "label": mp.get("label"), "total": len(files),
                "patterns": dict(patterns.most_common()),
                "multi_variant_groups": len(multi),
                "top_groups": [{"base": b, "count": len(v), "examples": v[:5]} for b, v in multi[:10]],
            })
    return rows


def group_span_seconds(records: List[ImgRec]) -> Optional[int]:
    times = [parse_file_time(Path(r.src_rel).stem) for r in records]
    timed = [t for t in times if t is not None]
    if not timed:
        return None
    dates = {t[0] for t in timed}
    if len(dates) > 1:
        return None
    secs = [t[1] for t in timed]
    return max(secs) - min(secs)


def analyze_near_duplicates(
    clean: List[ImgRec],
    threshold: int,
    use_transform: bool = True,
    burst_gap: Optional[int] = 10,
    burst_span: Optional[int] = 120,
):
    summary = []
    report_rows = []
    by_label = defaultdict(list)
    for r in clean:
        by_label[r.label].append(r)
    for label, recs in by_label.items():
        gmap = build_transform_groups(recs, threshold, use_transform=use_transform, burst_gap=burst_gap, burst_span=burst_span)
        clusters = defaultdict(list)
        for i in range(len(recs)):
            clusters[gmap[i]].append(i)
        groups = [g for g in clusters.values() if len(g) > 1]
        by_src = Counter()
        for g in groups:
            srcs = Counter(recs[i].source_id for i in g)
            for sid, c in srcs.items():
                if c > 1:
                    by_src[sid] += 1
            members = [recs[i] for i in g]
            report_rows.append({
                "label": label,
                "group_size": len(g),
                "sources": dict(Counter(recs[i].source_id for i in g)),
                "paths": " | ".join(recs[i].src_rel for i in g[:8]),
                "span_sec": group_span_seconds(members),
            })
        summary.append({"label": label, "total_clean": len(recs), "near_dup_groups": len(groups), "groups_by_source_overlap": dict(by_src)})
    return report_rows, summary


def check_split_leakage(
    selected: List[ImgRec],
    threshold: int,
    use_transform: bool = True,
    burst_gap: Optional[int] = 10,
    burst_span: Optional[int] = 120,
) -> List[dict]:
    pairs: List[dict] = []
    by_label = defaultdict(list)
    for r in selected:
        by_label[r.label].append(r)
    for label, recs in by_label.items():
        gmap = build_transform_groups(recs, threshold, use_transform=use_transform, burst_gap=burst_gap, burst_span=burst_span)
        clusters = defaultdict(list)
        for i in range(len(recs)):
            clusters[gmap[i]].append(i)
        for members in clusters.values():
            if len(members) < 2:
                continue
            split_set = {recs[i].split for i in members}
            if len(split_set) < 2:
                continue
            for pos, i in enumerate(members):
                for j in members[pos + 1:]:
                    if len(pairs) >= 1000:
                        return pairs
                    if recs[i].split == recs[j].split:
                        continue
                    d, ta, tb = pair_distance(recs[i], recs[j], use_transform)
                    reason = "transform_near_dup" if d is not None and d <= threshold else "burst_session"
                    pairs.append({
                        "label": label,
                        "distance": int(d) if d is not None else "",
                        "reason": reason,
                        "transform_a": ta,
                        "transform_b": tb,
                        "split_a": recs[i].split,
                        "split_b": recs[j].split,
                        "path_a": recs[i].src_rel,
                        "path_b": recs[j].src_rel,
                        "source_a": recs[i].source_id,
                        "source_b": recs[j].source_id,
                    })
    md5_splits: Dict[Tuple[int, str], set] = defaultdict(set)
    for r in selected:
        if r.md5:
            md5_splits[(r.label, r.md5)].add(r.split)
    for (label, md5), splits in md5_splits.items():
        if len(splits) > 1:
            members = [r for r in selected if r.label == label and r.md5 == md5]
            for pos, a in enumerate(members):
                for b in members[pos + 1:]:
                    if a.split != b.split:
                        pairs.append({
                            "label": label, "distance": 0, "reason": "md5_exact",
                            "transform_a": "identity", "transform_b": "identity",
                            "split_a": a.split, "split_b": b.split,
                            "path_a": a.src_rel, "path_b": b.src_rel,
                            "source_a": a.source_id, "source_b": b.source_id,
                        })
    return pairs


def apply_cross_label_transform_conflicts(
    records: List[ImgRec],
    threshold: int,
    use_transform: bool,
):
    kept = [r for r in records if r.status != "rejected" and rec_variants(r)]
    parent = list(range(len(kept)))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a: int, b: int) -> None:
        pa, pb = find(a), find(b)
        if pa != pb:
            parent[pb] = pa

    matched: List[Tuple[int, int, int, str, str]] = []
    for i in range(len(kept)):
        for j in range(i + 1, len(kept)):
            if kept[i].label == kept[j].label:
                continue
            d, ta, tb = pair_distance(kept[i], kept[j], use_transform)
            if d is not None and d <= threshold:
                union(i, j)
                matched.append((i, j, d, ta, tb))

    clusters: Dict[int, List[int]] = defaultdict(list)
    for i in range(len(kept)):
        clusters[find(i)].append(i)

    pair_rows: List[dict] = []
    member_rows: List[dict] = []
    removed_counts: Counter = Counter()
    pair_counts: Counter = Counter()
    for members in clusters.values():
        labels = {kept[i].label for i in members}
        if len(labels) < 2:
            continue
        member_set = set(members)
        for i, j, d, ta, tb in matched:
            if i not in member_set or j not in member_set:
                continue
            a, b = kept[i], kept[j]
            if a.label == b.label:
                continue
            pair_counts[tuple(sorted((a.label, b.label)))] += 1
            pair_rows.append({
                "label_a": a.label,
                "label_b": b.label,
                "distance": int(d),
                "transform_a": ta,
                "transform_b": tb,
                "split_a": a.split,
                "split_b": b.split,
                "path_a": a.src_rel,
                "path_b": b.src_rel,
                "source_a": a.source_id,
                "source_b": b.source_id,
            })
        for idx in members:
            r = kept[idx]
            if r.status != "rejected":
                r.status = "rejected"
                r.reason = f"cross_label_phash_transform:{r.phash}"
                removed_counts[r.label] += 1
            member_rows.append({
                "hash_type": "phash_transform",
                "hash": r.phash,
                "distance": "",
                "transform_a": "",
                "transform_b": "",
                "path": r.src_rel,
                "label": r.label,
                "source": r.source_name,
                "folder": str(Path(r.src_rel).parent).replace("\\", "/"),
                "action": "rejected_from_all_labels",
            })
    return pair_rows, member_rows, removed_counts, pair_counts


def load_old_split_map(root: Path) -> Dict[str, str]:
    p = (root / "dataset/manifest.csv").resolve()
    if not p.exists():
        return {}
    out: Dict[str, str] = {}
    try:
        with p.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                if row.get("split"):
                    out[row.get("path_source", "")] = row["split"]
    except Exception:
        return {}
    return out


def find_sheath_review_group(
    records: List[ImgRec],
    threshold: int,
    use_transform: bool,
    burst_gap: Optional[int],
    burst_span: Optional[int],
) -> List[ImgRec]:
    recs = [
        r for r in records
        if r.source_id == "mendeley_sjkptpgv79" and r.label == 3 and r.status != "rejected"
    ]
    seeds = ["IMG_20241029_120629", "IMG_20241029_120640", "IMG_20241029_120644", "IMG_20241029_120740", "IMG_20241029_120752"]
    seed_idx = None
    for i, r in enumerate(recs):
        if any(seed in Path(r.src_rel).stem for seed in seeds):
            seed_idx = i
            break
    if seed_idx is None:
        return []
    gmap = build_transform_groups(recs, threshold, use_transform=use_transform, burst_gap=burst_gap, burst_span=burst_span)
    root_id = gmap[seed_idx]
    group = [recs[i] for i in range(len(recs)) if gmap[i] == root_id]
    group.sort(key=lambda r: r.src_rel)
    return group


def build_review_html(
    root: Path,
    html_path: Path,
    review_pairs: List[dict],
    sheath_group: List[ImgRec],
    old_splits: Dict[str, str],
) -> None:
    html_path.parent.mkdir(parents=True, exist_ok=True)

    def rel_src(r: ImgRec) -> str:
        return os.path.relpath((root / r.src_rel).resolve(), start=html_path.parent).replace("\\", "/")

    def fig(r: ImgRec, old_split: str = "") -> str:
        label = html.escape(f"label {r.label}")
        split = f"<span class='badge'>{html.escape(old_split)}</span>" if old_split else ""
        return (
            "<figure>"
            f"<img src='{html.escape(rel_src(r))}' alt='{html.escape(r.src_rel)}' loading='lazy'>"
            f"<figcaption>{label} {split}<br><code>{html.escape(r.src_rel)}</code></figcaption>"
            "</figure>"
        )

    parts = [
        "<!doctype html><html lang='id'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width, initial-scale=1'>",
        "<title>Review Konflik Dedup SIPADI</title>",
        "<style>",
        "body{font-family:system-ui,Segoe UI,Arial,sans-serif;margin:24px;background:#f7f7f8;color:#222}",
        "h1,h2{line-height:1.2}.note{background:#fff3cd;border:1px solid #ffda6a;padding:12px;border-radius:8px}",
        ".pair{background:#fff;border:1px solid #ddd;border-radius:10px;padding:14px;margin:16px 0}",
        ".pair .imgs{display:flex;gap:16px;flex-wrap:wrap}figure{margin:0;max-width:320px}",
        "img{max-width:320px;max-height:320px;object-fit:contain;border:1px solid #ddd;border-radius:6px;background:#fafafa}",
        "figcaption{font-size:12px;margin-top:6px;word-break:break-all}code{font-size:11px}",
        ".badge{background:#e7f1ff;border:1px solid #9ec5fe;border-radius:10px;padding:1px 6px}",
        ".grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}",
        "</style></head><body>",
        "<h1>Review Konflik Dedup SIPADI</h1>",
        "<p class='note'>Halaman ini hanya mereferensikan path gambar secara relatif; tidak menyalin gambar. "
        "Gunakan untuk review manual sebelum retraining.</p>",
        f"<p><b>Pasangan konflik lintas label:</b> {len(review_pairs)} &nbsp; "
        f"<b>Anggota grup Sheath review:</b> {len(sheath_group)}</p>",
    ]
    audit_pairs = [
        {"IMG_20241031_140745.jpg", "IMG_20241031_140742.jpg"},
        {"IMG_20241031_141307.jpg", "IMG_20241031_141309.jpg"},
        {"IMG_20241031_133911.jpg", "IMG_20241031_133910.jpg"},
        {"IMG_20241031_135802.jpg", "IMG_20241031_135803.jpg"},
    ]

    def pair_key(p: dict) -> set:
        return {Path(p["path_a"]).name, Path(p["path_b"]).name}

    featured = [p for p in review_pairs if pair_key(p) in audit_pairs]
    others = [p for p in review_pairs if pair_key(p) not in audit_pairs]

    def render_pair(n: int, p: dict) -> List[str]:
        a = ImgRec(Path(p["path_a"]), p["path_a"], p["label_a"], p["source_a"], "", "", "", "", "", 0)
        b = ImgRec(Path(p["path_b"]), p["path_b"], p["label_b"], p["source_b"], "", "", "", "", "", 0)
        return [
            "<section class='pair'>",
            f"<h2>#{n} label {p['label_a']} vs {p['label_b']} - distance {p['distance']} "
            f"({html.escape(p['transform_a'])} vs {html.escape(p['transform_b'])})</h2>",
            "<div class='imgs'>",
            fig(a),
            fig(b),
            "</div></section>",
        ]

    if not review_pairs:
        parts.append("<p>Tidak ada pasangan konflik lintas label pada ambang yang dipakai.</p>")
    parts.append("<h2>4 pasangan audit NBS vs Normal</h2>")
    if featured:
        for n, p in enumerate(featured, 1):
            parts.extend(render_pair(n, p))
    else:
        parts.append("<p>Tidak ada pasangan audit yang terdeteksi pada run ini.</p>")
    if others:
        parts.append("<h2>Pasangan konflik lintas label lain</h2>")
        for n, p in enumerate(others, len(featured) + 1):
            parts.extend(render_pair(n, p))
    parts.append("<h2>Grup Sheath Blight yang sebelumnya terindikasi bocor train/val</h2>")
    if sheath_group:
        parts.append("<p>Grup ditampilkan lengkap agar konteks burst/transform terlihat. Badge adalah split di dataset lama.</p>")
        parts.append("<div class='grid'>")
        for r in sheath_group:
            parts.append(fig(r, old_splits.get(r.src_rel, "")))
        parts.append("</div>")
    else:
        parts.append("<p>Grup Sheath tidak ditemukan pada data kandidat saat ini.</p>")
    parts.append("</body></html>")
    html_path.write_text("\n".join(parts), encoding="utf-8")


def write_integrity_check(
    root: Path,
    report_dir: Path,
    out_dataset: str,
    manifest_path: Path,
    selected: List[ImgRec],
    leakage_pairs: List[dict],
) -> bool:
    out_dir = (root / out_dataset).resolve()
    actual_images = [p for p in out_dir.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXTS] if out_dir.exists() else []
    expected = len(selected)
    missing = [r.dst_rel for r in selected if not (root / r.dst_rel).exists()]
    duplicate_dst = [p for p, c in Counter(r.dst_rel for r in selected).items() if c > 1]
    md5_mismatch: List[str] = []
    md5_split: Dict[Tuple[int, str], set] = defaultdict(set)
    for r in selected:
        if r.md5:
            md5_split[(r.label, r.md5)].add(r.split)
        dst = (root / r.dst_rel).resolve()
        if dst.exists() and dst.is_file():
            try:
                if md5_file(dst) != r.md5:
                    md5_mismatch.append(r.dst_rel)
            except Exception:
                md5_mismatch.append(r.dst_rel)
    md5_cross_split = [k for k, splits in md5_split.items() if len(splits) > 1]
    ok = (
        len(actual_images) == expected
        and not missing
        and not duplicate_dst
        and not md5_mismatch
        and not md5_cross_split
        and not leakage_pairs
    )
    lines = [
        "# Integrity Check Dataset V2\n",
        f"- Status: **{'PASS' if ok else 'FAIL'}**",
        f"- Manifest: `{manifest_path.relative_to(root).as_posix()}`",
        f"- Output: `{out_dataset}`",
        f"- Expected images: {expected}",
        f"- Actual image files: {len(actual_images)}",
        f"- Missing destination: {len(missing)}",
        f"- Duplicate destination paths: {len(duplicate_dst)}",
        f"- MD5 mismatch copied files: {len(md5_mismatch)}",
        f"- MD5 across split: {len(md5_cross_split)}",
        f"- Transform/burst leakage pairs: {len(leakage_pairs)}",
        "",
    ]
    if missing:
        lines.append("## Missing\n")
        lines.extend(f"- `{p}`" for p in missing[:50])
    if duplicate_dst:
        lines.append("\n## Duplicate destination\n")
        lines.extend(f"- `{p}`" for p in duplicate_dst[:50])
    if md5_mismatch:
        lines.append("\n## MD5 mismatch\n")
        lines.extend(f"- `{p}`" for p in md5_mismatch[:50])
    if md5_cross_split:
        lines.append("\n## MD5 cross-split\n")
        lines.extend(f"- label={label} md5={md5}" for label, md5 in md5_cross_split[:50])
    if leakage_pairs:
        lines.append("\n## Leakage\n")
        for p in leakage_pairs[:50]:
            lines.append(f"- label {p['label']} {p['reason']} d={p['distance']} {p['split_a']}:`{p['path_a']}` <-> {p['split_b']}:`{p['path_b']}`")
    report_path = report_dir / "integrity_check.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return ok


def main() -> int:
    args = parse_args()
    root = Path.cwd().resolve()
    mapping = load_mapping((root / args.mapping).resolve())
    report_dir = (root / args.report_dir).resolve()
    report_dir.mkdir(parents=True, exist_ok=True)
    report_md = (root / (args.report_md or str(Path(args.report_dir) / "dataset_report.md"))).resolve()
    report_csv = (root / (args.report_csv or str(Path(args.report_dir) / "dataset_report.csv"))).resolve()
    review_html = (root / (args.review_html or str(Path(args.report_dir) / "review_konflik.html"))).resolve()
    use_transform = (not args.no_transform_dedup) and HAS_IMAGEHASH
    with_variants = use_transform
    burst_gap = None if args.no_burst_grouping else args.burst_gap_seconds
    burst_span = None if args.no_burst_grouping else args.burst_max_span_seconds

    if args.include_augmented:
        print("ERROR: --include-augmented belum aman di mode otomatis tanpa verifikasi asal-asal augmentasi.", file=sys.stderr)
        print("       Tolak sesuai aturan: bila asal tidak bisa dipastikan, jangan pecah kelompok augmentasi.", file=sys.stderr)
        return 3

    all_rows: List[ImgRec] = []
    mapping_warnings: List[str] = []
    mapping_stats: List[dict] = []

    # Collect candidates from mapping
    for src_entry in mapping.get("sources", []):
        sid = src_entry.get("id", "unknown")
        sname = src_entry.get("name", sid)
        lic = src_entry.get("license_status", "TBD")
        for m in src_entry.get("mapping", []):
            mpath = m.get("path")
            status = m.get("status", "TBD")
            mtype = m.get("type", "unknown")
            label = m.get("label")
            files = iter_source_files(root, mpath)
            pth = (root / mpath)
            direct = 0
            if pth.exists() and pth.is_dir():
                direct = len([x for x in pth.iterdir() if x.is_file()])
            elif pth.exists() and pth.is_file():
                direct = 1
            stat = {"path": mpath, "label": label, "status": status, "type": mtype, "source_id": sid,
                    "direct_files": direct, "recursive_files": len(files), "candidates_before_dedup": 0}
            if status in {"TBD", "EXCLUDE"}:
                if status == "TBD":
                    mapping_warnings.append(f"TBD dilewati: {mpath} ({sname})")
                mapping_stats.append(stat)
                continue
            if mtype == "augmented" and not args.include_augmented:
                mapping_stats.append(stat)
                continue
            if not isinstance(label, int) or label not in LABEL_IDS:
                mapping_warnings.append(f"Mapping label invalid dilewati: {mpath} label={label}")
                mapping_stats.append(stat)
                continue
            before = len(all_rows)
            for f in files:
                if not f.is_file():
                    continue
                rel = str(f.resolve().relative_to(root)).replace("\\", "/")
                if not args.include_augmented:
                    low = rel.lower()
                    if "/augmented/" in low or "/aug/" in low or low.endswith("/aug"):
                        mapping_warnings.append(f"DILEWATI (augmented path guard): {rel}")
                        continue
                all_rows.append(ImgRec(
                    src=f.resolve(), src_rel=rel, label=label, source_id=sid, source_name=sname,
                    license_status=lic, mapping_status=status, mapping_path=mpath,
                    ext=f.suffix.lower(), size_bytes=f.stat().st_size
                ))
            stat["candidates_before_dedup"] = len(all_rows) - before
            mapping_stats.append(stat)

    # Validate
    for r in all_rows:
        ok, reason, w, h, md5, ph, variants = validate_image(r.src, args.min_size, with_variants=with_variants)
        r.width, r.height, r.md5, r.phash, r.phash_variants = w, h, md5, ph, variants
        if not ok:
            r.status, r.reason = "rejected", reason

    cross_label_rows: List[dict] = []
    cross_label_pair_counts: Counter = Counter()
    cross_label_removed_per_label: Counter = Counter()

    # Cross-label duplicates: same content hash appearing in >1 label => reject from ALL labels
    md5_labels: Dict[str, set] = defaultdict(set)
    for r in all_rows:
        if r.status != "rejected" and r.md5:
            md5_labels[r.md5].add(r.label)
    cross_md5 = {h for h, lbls in md5_labels.items() if len(lbls) > 1}
    for r in all_rows:
        if r.status != "rejected" and r.md5 in cross_md5:
            r.status, r.reason = "rejected", f"cross_label_duplicate_md5:{r.md5}"
            cross_label_removed_per_label[r.label] += 1
    for h in sorted(cross_md5):
        members = [r for r in all_rows if r.md5 == h]
        labels = sorted({r.label for r in members})
        for i in range(len(labels)):
            for j in range(i + 1, len(labels)):
                cross_label_pair_counts[(labels[i], labels[j])] += 1
        for r in members:
            cross_label_rows.append({
                "hash_type": "md5", "hash": h, "distance": "", "transform_a": "", "transform_b": "",
                "path": r.src_rel, "label": r.label,
                "source": r.source_name, "folder": str(Path(r.src_rel).parent).replace('\\','/'),
                "action": "rejected_from_all_labels",
            })

    # Within-label exact dedup by md5: keep one
    seen_md5_by_label: Dict[Tuple[int, str], ImgRec] = {}
    for r in all_rows:
        if r.status == "rejected" or not r.md5:
            continue
        k = (r.label, r.md5)
        if k in seen_md5_by_label:
            r.status, r.reason = "rejected", f"duplicate_md5_within_label_of:{seen_md5_by_label[k].src_rel}"
        else:
            seen_md5_by_label[k] = r

    cross_label_review_pairs: List[dict] = []
    # Perceptual dedup if available
    if HAS_IMAGEHASH:
        # cross-label transform-aware: reject all involved from all labels
        cross_thr = args.cross_transform_threshold if use_transform else args.phash_threshold
        tf_pairs, tf_members, tf_removed, tf_counts = apply_cross_label_transform_conflicts(
            all_rows, cross_thr, use_transform=use_transform
        )
        cross_label_review_pairs.extend(tf_pairs)
        cross_label_rows.extend(tf_members)
        cross_label_removed_per_label.update(tf_removed)
        cross_label_pair_counts.update(tf_counts)

        # within-label exact perceptual dedup keep one (identity only)
        kept2 = [r for r in all_rows if r.status != "rejected" and r.phash]
        for i, r in enumerate(kept2):
            if r.status == "rejected":
                continue
            for j in range(i + 1, len(kept2)):
                o = kept2[j]
                if o.status == "rejected" or o.label != r.label or not o.phash:
                    continue
                d, _ta, _tb = pair_distance(r, o, use_transform=False)
                if d is not None and d <= args.phash_threshold:
                    o.status, o.reason = "rejected", f"duplicate_phash_within_label_of:{r.src_rel}"

    clean = [r for r in all_rows if r.status != "rejected"]
    available = {l: 0 for l in LABEL_IDS}
    for r in clean:
        available[r.label] += 1

    # Safety check: clean count per label must not exceed raw candidate files for that label
    raw_by_label = Counter(r.label for r in all_rows)
    for l in LABEL_IDS:
        if available.get(l,0) > raw_by_label.get(l,0):
            raise RuntimeError(f"BUG: clean label {l} ({available[l]}) > raw candidates ({raw_by_label[l]})")

    excluded_labels = set()
    if args.exclude_labels.strip():
        for part in args.exclude_labels.split(','):
            part = part.strip()
            if part == '':
                continue
            try:
                li = int(part)
            except ValueError:
                raise SystemExit(f"Nilai --exclude-labels tidak valid: {part}")
            if li not in LABEL_IDS:
                raise SystemExit(f"Label --exclude-labels di luar 0-7: {li}")
            excluded_labels.add(li)

    # Allocation
    try:
        targets, alloc_warnings = allocate_targets(available, args.total_samples, args.seed, args.allow_empty_labels, excluded_labels)
    except RuntimeError as e:
        # Still write a report for diagnosis
        targets = {l: 0 for l in LABEL_IDS}
        alloc_warnings = [str(e)]
        fatal_alloc = True
    else:
        fatal_alloc = False

    # Sampling, balanced across sources within label; optional per-label source_weights in mapping
    rng = random.Random(args.seed)
    selected: List[ImgRec] = []
    source_weights_cfg = mapping.get("source_weights", {})
    for label in LABEL_IDS:
        label_clean = [r for r in clean if r.label == label]
        t = targets.get(label, 0)
        if t <= 0 or not label_clean:
            continue
        by_source: Dict[str, List[ImgRec]] = defaultdict(list)
        for r in label_clean:
            by_source[r.source_id].append(r)
        for sv in by_source.values():
            rng.shuffle(sv)
        source_ids = sorted(by_source.keys())
        weights = source_weights_cfg.get(str(label))
        pick: List[ImgRec] = []
        if isinstance(weights, dict) and weights:
            # weighted allocation by configured source id; unknown sources get remaining share equally
            norm = {sid: float(weights.get(sid, 0.0)) for sid in source_ids}
            if sum(norm.values()) <= 0:
                norm = {sid: 1.0 for sid in source_ids}
            total_w = sum(norm.values())
            raw = {sid: t * (norm[sid] / total_w) for sid in source_ids}
            alloc = {sid: int(raw[sid]) for sid in source_ids}
            # cap by availability
            for sid in source_ids:
                alloc[sid] = min(alloc[sid], len(by_source[sid]))
            rem = t - sum(alloc.values())
            # distribute remainder to sources with capacity by largest fractional part then capacity
            frac_order = sorted(source_ids, key=lambda sid: (raw[sid] - int(raw[sid]), len(by_source[sid]) - alloc[sid], sid), reverse=True)
            i = 0
            guard = 0
            while rem > 0 and guard < 100000:
                sid = frac_order[i % len(frac_order)]
                if alloc[sid] < len(by_source[sid]):
                    alloc[sid] += 1
                    rem -= 1
                i += 1; guard += 1
                if all(alloc[s] >= len(by_source[s]) for s in source_ids):
                    break
            for sid in source_ids:
                take = min(alloc.get(sid, 0), len(by_source[sid]))
                pick.extend(by_source[sid][:take])
                by_source[sid] = by_source[sid][take:]
            # if still short due to caps, fill round-robin from remaining
            if len(pick) < t:
                rem_ids = [sid for sid in source_ids if by_source[sid]]
                while len(pick) < t and rem_ids:
                    progressed = False
                    for sid in list(rem_ids):
                        if len(pick) >= t: break
                        if by_source[sid]:
                            pick.append(by_source[sid].pop()); progressed = True
                        if not by_source[sid]:
                            rem_ids.remove(sid)
                    if not progressed: break
        else:
            # round-robin across sources for balance
            while len(pick) < t and source_ids:
                progressed = False
                for sid in list(source_ids):
                    if len(pick) >= t:
                        break
                    if by_source[sid]:
                        pick.append(by_source[sid].pop())
                        progressed = True
                    if not by_source[sid]:
                        source_ids.remove(sid)
                if not progressed:
                    break
        for r in pick:
            r.status = "selected"
        selected.extend(pick)

    selected_set = set(id(r) for r in selected)
    for r in clean:
        if id(r) not in selected_set:
            r.status, r.reason = "not_selected", "not_selected_in_sampling"

    stratified_split(
        selected,
        args.seed,
        group_split=args.group_split,
        near_thr=args.near_dup_threshold,
        use_transform=use_transform,
        burst_gap=burst_gap,
        burst_span=burst_span,
    )

    # assign destination paths
    for r in selected:
        ext = r.ext.lower()
        if ext not in {".jpg", ".jpeg", ".png"}:
            ext = ".jpg"
        name = f"{Path(r.src_rel).stem}__{r.md5[:10]}{ext}"
        r.dst_rel = f"{args.out_dataset}/{r.split}/{r.label}/{name}".replace("\\", "/")

    # --- Additional safeguards / analyses ---
    savar_pattern_report = analyze_savar_filenames(mapping, root)
    near_dup_report, near_dup_summary = analyze_near_duplicates(
        clean, args.near_dup_threshold, use_transform=use_transform, burst_gap=burst_gap, burst_span=burst_span
    )
    leakage_pairs = check_split_leakage(
        selected, args.near_dup_threshold, use_transform=use_transform, burst_gap=burst_gap, burst_span=burst_span
    )
    leakage_warning = ""
    if leakage_pairs:
        leakage_warning = (
            f"PERINGATAN KERAS: {len(leakage_pairs)} pasangan near-duplicate/burst lintas split terdeteksi "
            f"(transform-aware <= {args.near_dup_threshold}; burst gap {burst_gap}s, span {burst_span}s). "
            "Penyalinan HARUS dihentikan."
        )
        alloc_warnings.append(leakage_warning)

    # Group summary for selected data (used for before/after comparison).
    group_rows: List[dict] = []
    for label in LABEL_IDS:
        recs = [r for r in selected if r.label == label]
        if not recs:
            continue
        gmap = build_transform_groups(
            recs, args.near_dup_threshold, use_transform=use_transform, burst_gap=burst_gap, burst_span=burst_span
        )
        clusters: Dict[int, List[ImgRec]] = defaultdict(list)
        for i, r in enumerate(recs):
            clusters[gmap[i]].append(r)
        sizes = sorted((len(v) for v in clusters.values()), reverse=True)
        split_sets = [sorted({r.split for r in v}) for v in clusters.values()]
        group_rows.append({
            "label": label,
            "selected": len(recs),
            "groups": len(clusters),
            "largest_group": sizes[0] if sizes else 0,
            "groups_multi_split": sum(1 for s in split_sets if len(s) > 1),
            "groups_detail": " | ".join(f"{len(v)}:{'/'.join(sorted({r.split for r in v}))}" for v in sorted(clusters.values(), key=len, reverse=True)[:10]),
        })

    # Extra reports
    report_dir.mkdir(parents=True, exist_ok=True)
    near_csv = report_dir / "near_duplicates.csv"
    with near_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["label", "group_size", "sources", "paths", "span_sec"])
        w.writeheader()
        for row in near_dup_report:
            w.writerow({**row, "sources": json.dumps(row["sources"], ensure_ascii=False)})
    leak_csv = report_dir / "split_leakage.csv"
    with leak_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["label", "distance", "reason", "transform_a", "transform_b", "split_a", "split_b", "path_a", "path_b", "source_a", "source_b"])
        w.writeheader()
        for row in leakage_pairs:
            w.writerow(row)
    groups_csv = report_dir / "groups.csv"
    with groups_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["label", "selected", "groups", "largest_group", "groups_multi_split", "groups_detail"])
        w.writeheader()
        for row in group_rows:
            w.writerow(row)
    pairs_csv = report_dir / "cross_label_transform_pairs.csv"
    with pairs_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["label_a", "label_b", "distance", "transform_a", "transform_b", "split_a", "split_b", "path_a", "path_b", "source_a", "source_b"])
        w.writeheader()
        for row in cross_label_review_pairs:
            w.writerow(row)
    savar_json = report_dir / "savar_name_patterns.json"
    savar_json.write_text(json.dumps(savar_pattern_report, indent=2, ensure_ascii=False), encoding="utf-8")

    # Write manifest
    manifest_path = (root / args.manifest).resolve()
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["path_new", "path_source", "label", "split", "source_dataset", "source_id", "license_status", "hash_md5", "phash", "width", "height", "status", "reason"]
    with manifest_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in all_rows:
            w.writerow({
                "path_new": r.dst_rel, "path_source": r.src_rel, "label": r.label, "split": r.split,
                "source_dataset": r.source_name, "source_id": r.source_id, "license_status": r.license_status,
                "hash_md5": r.md5, "phash": r.phash, "width": r.width, "height": r.height,
                "status": r.status, "reason": r.reason,
            })

    # Cross-label duplicates report
    cross_path = report_dir / "cross_label_duplicates.csv"
    with cross_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["hash_type", "hash", "distance", "transform_a", "transform_b", "path", "label", "source", "folder", "action"])
        w.writeheader()
        for row in cross_label_rows:
            w.writerow(row)

    old_splits = load_old_split_map(root)
    sheath_group = find_sheath_review_group(all_rows, args.near_dup_threshold, use_transform, burst_gap, burst_span)
    build_review_html(root, review_html, cross_label_review_pairs, sheath_group, old_splits)

    # Copy if not dry-run
    copied = 0
    integrity_ok = True
    if not args.dry_run and not fatal_alloc:
        if leakage_pairs:
            print(f"ERROR: Penyalinan dibatalkan karena kebocoran lintas split terdeteksi: {len(leakage_pairs)} pasangan.", file=sys.stderr)
            fatal_alloc = True
        else:
            out_dir = (root / args.out_dataset).resolve()
            existing_images = [p for p in out_dir.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXTS] if out_dir.exists() else []
            if existing_images:
                print(f"ERROR: {args.out_dataset} sudah berisi {len(existing_images)} gambar. Gunakan folder kosong/baru.", file=sys.stderr)
                fatal_alloc = True
            else:
                for r in selected:
                    dst = (root / r.dst_rel).resolve()
                    safe_copy(r.src, dst)
                    copied += 1
                integrity_ok = write_integrity_check(root, report_dir, args.out_dataset, manifest_path, selected, leakage_pairs)
                if not integrity_ok:
                    print(f"ERROR: Integrity check GAGAL. Lihat {report_dir / 'integrity_check.md'}", file=sys.stderr)
                    fatal_alloc = True

    # Verify sampling composition for labels with >1 source
    composition_warnings: List[str] = []
    for label in LABEL_IDS:
        sel_label = [r for r in selected if r.label == label]
        if not sel_label:
            continue
        by_src = Counter(r.source_id for r in sel_label)
        if len(by_src) < 2:
            continue
        t = len(sel_label)
        weights = mapping.get("source_weights", {}).get(str(label))
        if isinstance(weights, dict) and weights:
            total_w = sum(float(weights.get(s, 0.0)) for s in by_src.keys())
            for sid, got in by_src.items():
                w = float(weights.get(sid, 0.0)) / total_w if total_w > 0 else 1.0 / len(by_src)
                expected = t * w
                if abs(got - expected) > max(2, t * 0.15):
                    composition_warnings.append(
                        f"Label {label} komposisi sumber menyimpang: {sid} got={got}, expected~{expected:.1f}, actual={dict(by_src)}"
                    )
        else:
            # round-robin: counts should differ by at most 1
            vals = list(by_src.values())
            if vals and (max(vals) - min(vals) > 1):
                composition_warnings.append(
                    f"Label {label} round-robin tidak seimbang: actual={dict(by_src)}"
                )
    for wmsg in composition_warnings:
        print(f"WARNING: {wmsg}", file=sys.stderr)

    # Reports
    report_md.parent.mkdir(parents=True, exist_ok=True)
    report_csv.parent.mkdir(parents=True, exist_ok=True)

    # scenario b: ideal 8 labels
    ideal_targets = compute_base_targets(args.total_samples, LABEL_IDS, args.seed)

    # CSV report per label/split
    with report_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["label", "name", "available_clean", "target_scenario_a", "selected", "train", "val", "test", "target_scenario_b_ideal"])
        names = mapping.get("labels", {})
        for l in LABEL_IDS:
            sel = [r for r in selected if r.label == l]
            w.writerow([
                l, names.get(str(l), {}).get("name", ""),
                available.get(l, 0), targets.get(l, 0), len(sel),
                sum(1 for r in sel if r.split == "train"),
                sum(1 for r in sel if r.split == "val"),
                sum(1 for r in sel if r.split == "test"),
                ideal_targets.get(l, 0),
            ])

    rej_reasons = Counter(r.reason.split(":")[0] for r in all_rows if r.status == "rejected")
    lines = []
    lines.append("# Laporan Dataset SIPADI\n")
    lines.append(f"- Mode: {'DRY-RUN (tidak menyalin)' if args.dry_run else 'COPY'}")
    lines.append(f"- Seed: {args.seed}")
    lines.append(f"- TOTAL_SAMPLES target: {args.total_samples}")
    lines.append(f"- include_augmented: {args.include_augmented}")
    lines.append(f"- allow_empty_labels: {args.allow_empty_labels}")
    lines.append(f"- imagehash tersedia: {HAS_IMAGEHASH}")
    lines.append(f"- transform-aware dedup: {use_transform} (flip H/V + rotasi 90/180/270 + transpose/transverse)")
    lines.append("- praproses pHash: grayscale resize 256x256 (sama dengan audit Savar)")
    lines.append(f"- near-dup threshold: {args.near_dup_threshold}; cross-label transform threshold: {args.cross_transform_threshold}")
    lines.append(f"- burst grouping: {burst_gap is not None}; gap={burst_gap}s; max span={burst_span}s")
    lines.append(f"- File kandidat mapping: {len(all_rows)}; bersih: {len(clean)}; terpilih: {len(selected)}; ditolak: {sum(1 for r in all_rows if r.status=='rejected')}")
    lines.append("")
    lines.append("## Alokasi per label\n")
    lines.append("| Label | Nama | Tersedia bersih | Target skenario A (sekarang) | Terpilih | Train | Val | Test | Target skenario B (ideal 8 kelas) |")
    lines.append("|---:|---|---:|---:|---:|---:|---:|---:|---:|")
    names = mapping.get("labels", {})
    for l in LABEL_IDS:
        sel = [r for r in selected if r.label == l]
        lines.append(f"| {l} | {names.get(str(l),{}).get('name','')} | {available.get(l,0)} | {targets.get(l,0)} | {len(sel)} | {sum(1 for r in sel if r.split=='train')} | {sum(1 for r in sel if r.split=='val')} | {sum(1 for r in sel if r.split=='test')} | {ideal_targets.get(l,0)} |")
    lines.append("")
    lines.append("## Komposisi sumber per label (terpilih)\n")
    for l in LABEL_IDS:
        sel = [r for r in selected if r.label == l]
        c = Counter(r.source_name for r in sel)
        if l in excluded_labels:
            lines.append(f"- Label {l}: DITUNDA (--exclude-labels)")
        elif not c:
            lines.append(f"- Label {l}: KOSONG/TIDAK TERPILIH")
        else:
            comp = ", ".join(f"{k}={v}" for k, v in c.items())
            lines.append(f"- Label {l}: {comp}")
    lines.append("")
    lines.append("## Tabel kelas x sumber (terpilih)\n")
    src_names = sorted({r.source_name for r in selected})
    if src_names:
        header = "| Label | " + " | ".join(src_names) + " | Total |"
        sep = "|---:|" + "|".join(["---:"] * len(src_names)) + "|---:|"
        lines.append(header); lines.append(sep)
        for l in LABEL_IDS:
            sel = [r for r in selected if r.label == l]
            row = [str(sum(1 for r in sel if r.source_name == sn)) for sn in src_names]
            lines.append(f"| {l} | " + " | ".join(row) + f" | {len(sel)} |")
    else:
        lines.append("Tidak ada data terpilih.")
    lines.append("")
    lines.append("## Peringatan dominasi sumber\n")
    dom_warn = []
    for l in LABEL_IDS:
        sel = [r for r in selected if r.label == l]
        if not sel: continue
        c = Counter(r.source_id for r in sel)
        total = len(sel)
        if len(c) == 1:
            dom_warn.append(f"Label {l} hanya punya 1 sumber: {dict(c)}")
        for sid, cnt in c.items():
            if cnt / total > 0.70:
                dom_warn.append(f"Label {l} didominasi sumber {sid}: {cnt}/{total} ({cnt/total:.0%})")
    if dom_warn:
        for dw in dom_warn: lines.append(f"- {dw}")
    else:
        lines.append("- Tidak ada dominasi >70% dan tidak ada label terpilih bersumber tunggal.")
    lines.append("")
    lines.append("## Analisis nama file Savar (laporan, tanpa kesimpulan otomatis)\n")
    if savar_pattern_report:
        for row in savar_pattern_report:
            lines.append(f"### Label {row['label']} - {row['path']} (total {row['total']})")
            lines.append("| Pola | Jumlah |")
            lines.append("|---|---:|")
            for k,v in row['patterns'].items():
                lines.append(f"| {k} | {v} |")
            lines.append(f"- Kelompok nama dasar dengan >1 varian: {row['multi_variant_groups']}")
            for g in row['top_groups'][:5]:
                ex = '; '.join(g['examples'][:3])
                lines.append(f"  - base `{g['base']}`: {g['count']} file, contoh: {ex}")
            lines.append("")
    else:
        lines.append("- Tidak ada folder Savar yang dipetakan.")
        lines.append("")
    lines.append("## Near-duplicate dalam label (phash jarak <= ambang, laporan saja)\n")
    lines.append(f"- Ambang: {args.near_dup_threshold}")
    lines.append("| Label | Total bersih | Kelompok near-dup | Overlap sumber dalam kelompok |")
    lines.append("|---:|---:|---:|---|")
    for srow in near_dup_summary:
        lines.append(f"| {srow['label']} | {srow['total_clean']} | {srow['near_dup_groups']} | {srow['groups_by_source_overlap']} |")
    lines.append("")
    for label in LABEL_IDS:
        examples = [r for r in near_dup_report if r['label']==label][:5]
        if examples:
            lines.append(f"- Contoh label {label}:")
            for ex in examples:
                lines.append(f"  - size={ex['group_size']} sources={ex['sources']} span={ex['span_sec']}s paths={ex['paths']}")
    lines.append("")
    lines.append("## Grup hasil transform-aware + burst pada data terpilih\n")
    lines.append("| Label | Terpilih | Grup | Grup terbesar | Grup lintas split |")
    lines.append("|---:|---:|---:|---:|---:|")
    for gr in group_rows:
        lines.append(f"| {gr['label']} | {gr['selected']} | {gr['groups']} | {gr['largest_group']} | {gr['groups_multi_split']} |")
    lines.append("")
    lines.append(f"Detail: `{groups_csv.relative_to(root).as_posix()}`.")
    lines.append("")
    lines.append("## Pemeriksaan kebocoran lintas split (transform-aware + burst)\n")
    if leakage_pairs:
        lines.append(f"- PERINGATAN KERAS: {len(leakage_pairs)} pasangan lintas split terdeteksi. Penyalinan harus dihentikan.")
        for lp in leakage_pairs[:20]:
            lines.append(f"  - label {lp['label']} {lp['reason']} dist={lp['distance']} {lp['split_a']}:{lp['path_a']} <-> {lp['split_b']}:{lp['path_b']}")
    else:
        lines.append(f"- Tidak ada pasangan lintas split pada transform-aware <= {args.near_dup_threshold}, burst gap {burst_gap}s/span {burst_span}s, atau MD5.")
    lines.append("")
    lines.append("## Duplikat/konflik lintas label\n")
    lines.append(
        f"Kebijakan: MD5 sama atau transform-aware pHash <= {args.cross_transform_threshold if use_transform else args.phash_threshold} "
        "yang muncul di >1 label dihapus dari SEMUA label. Duplikat persis dalam satu label: pertahankan satu. "
        "Near-duplicate/burst dalam satu label tetap dipertahankan tetapi tidak boleh terpecah lintas split."
    )
    lines.append("")
    lines.append("| Pasangan label | Jumlah kejadian hash lintas label |")
    lines.append("|---|---:|")
    if cross_label_pair_counts:
        for (a,b), c in sorted(cross_label_pair_counts.items()):
            lines.append(f"| {a} - {b} | {c} |")
    else:
        lines.append("| (tidak ada) | 0 |")
    lines.append("")
    lines.append("| Label | Dihapus karena lintas label | Tersedia bersih setelah dedup |")
    lines.append("|---:|---:|---:|")
    for l in LABEL_IDS:
        lines.append(f"| {l} | {cross_label_removed_per_label.get(l,0)} | {available.get(l,0)} |")
    lines.append(f"\nDetail: `{cross_path.relative_to(root).as_posix()}` ({len(cross_label_rows)} baris).")
    lines.append(f"\nPasangan transform lintas label: `{pairs_csv.relative_to(root).as_posix()}` ({len(cross_label_review_pairs)} pasangan).")
    lines.append(f"Review manual HTML: `{review_html.relative_to(root).as_posix()}`.")
    lines.append("")
    lines.append("## Statistik Mapping (sebelum dedup)\n")
    lines.append("| Path | Label | Status | Type | Direct | Recursive | Kandidat sebelum dedup |")
    lines.append("|---|---:|---|---|---:|---:|---:|")
    for ms in mapping_stats:
        lines.append(f"| {ms['path']} | {ms['label']} | {ms['status']} | {ms['type']} | {ms['direct_files']} | {ms['recursive_files']} | {ms['candidates_before_dedup']} |")
    lines.append("")
    lines.append("## Peringatan\n")
    for wmsg in mapping_warnings + alloc_warnings + composition_warnings:
        lines.append(f"- {wmsg}")
    for l in LABEL_IDS:
        if l in excluded_labels:
            lines.append(f"- Label {l} DITUNDA oleh --exclude-labels: tidak dihitung sebagai kosong operasional; kuota tidak dibagikan.")
        elif available.get(l, 0) == 0:
            lines.append(f"- Label {l} KOSONG: tidak ada data bersih tersedia.")
        elif targets.get(l, 0) < ideal_targets.get(l, 0):
            lines.append(f"- Label {l} kurang dari target ideal ({targets.get(l,0)} < {ideal_targets.get(l,0)}).")
    lines.append("- Data uji sangat kecil (sekitar 9 gambar per label pada kondisi ideal) sehingga evaluasi model nanti bersifat awal dan tidak stabil.")
    if not HAS_IMAGEHASH:
        lines.append("- imagehash tidak terpasang: deduplikasi hanya MD5 (duplikat persis). Perceptual hash belum dijalankan.")
    else:
        lines.append("- imagehash terpasang: dedup MD5 + perceptual hash (phash) aktif.")
    lines.append("")
    lines.append("## Alasan penolakan\n")
    for k, v in rej_reasons.most_common():
        lines.append(f"- {k}: {v}")
    if not rej_reasons:
        lines.append("- Tidak ada penolakan.")
    lines.append("")
    lines.append("## Sumber dan lisensi\n")
    lines.append("| Sumber | URL/DOI | Lisensi | Catatan |")
    lines.append("|---|---|---|---|")
    for s in mapping.get("sources", []):
        lines.append(f"| {s.get('name','')} | {s.get('url_or_doi','TBD')} | {s.get('license_status','TBD')} | {s.get('license_note','')} |")
    lines.append("")
    report_md.write_text("\n".join(lines), encoding="utf-8")

    print(f"Manifest: {manifest_path}")
    print(f"Report MD: {report_md}")
    print(f"Report CSV: {report_csv}")
    print(f"Cross-label CSV: {cross_path}")
    print(f"Cross-label transform pairs CSV: {pairs_csv}")
    print(f"Near-dup CSV: {near_csv}")
    print(f"Groups CSV: {groups_csv}")
    print(f"Leakage CSV: {leak_csv}")
    print(f"Savar pattern JSON: {savar_json}")
    print(f"Review HTML: {review_html}")
    print(f"Selected: {len(selected)}; Copied: {copied}; Fatal: {fatal_alloc}; LeakagePairs: {len(leakage_pairs)}; IntegrityOK: {integrity_ok}")
    if fatal_alloc:
        print("STATUS: GAGAL. Lihat laporan untuk label kosong/kebocoran/integrity.", file=sys.stderr)
        return 4
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
