#!/usr/bin/env python3
"""Prepare SIPADI dataset sample (dry-run by default in workflow; copying requires explicit run).

This script DOES NOT train models or modify Django app/db/config.
It copies selected images into dataset/train|val|test/<label>/ when not --dry-run.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import re
import shutil
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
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
    p.add_argument("--report-md", default="reports/dataset_report.md")
    p.add_argument("--report-csv", default="reports/dataset_report.csv")
    p.add_argument("--phash-threshold", type=int, default=0, help="Max Hamming distance untuk duplikat mirip (0=persis phash).")
    p.add_argument("--near-dup-threshold", type=int, default=10, help="Ambang jarak Hamming phash untuk laporan near-duplicate (default 10, laporan saja).")
    p.add_argument("--group-split", action="store_true", help="Kelompokkan gambar mirip (jarak <= near-dup-threshold) agar tidak terpecah lintas split.")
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


def validate_image(path: Path, min_size: int) -> Tuple[bool, str, int, int, str, str]:
    ext = path.suffix.lower()
    if ext not in IMAGE_EXTS:
        return False, f"ext_not_allowed:{ext}", 0, 0, "", ""
    try:
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            im = im.convert("RGB")
            w, h = im.size
            if w < min_size or h < min_size:
                return False, f"too_small:{w}x{h}<min{min_size}", w, h, "", ""
            # compute hashes from loaded image/bytes
            md5 = md5_file(path)
            ph = str(imagehash.phash(im)) if HAS_IMAGEHASH else ""
            return True, "ok", w, h, md5, ph
    except Exception as e:
        return False, f"invalid_or_corrupt:{type(e).__name__}", 0, 0, "", ""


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


def build_near_groups(records: List[ImgRec], threshold: int) -> Dict[int, int]:
    hashes = [phash_obj(r.phash) for r in records]
    parent = list(range(len(records)))
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    def union(a,b):
        pa,pb=find(a),find(b)
        if pa!=pb: parent[pb]=pa
    for i in range(len(records)):
        hi = hashes[i]
        if hi is None: continue
        for j in range(i+1, len(records)):
            hj = hashes[j]
            if hj is None: continue
            if (hi - hj) <= threshold:
                union(i,j)
    groups: Dict[int,int] = {}
    for i in range(len(records)):
        groups[i] = find(i)
    return groups


def stratified_split(items: List[ImgRec], seed: int, group_split: bool = False, near_thr: int = 10) -> None:
    by_label: Dict[int, List[ImgRec]] = defaultdict(list)
    for r in items:
        by_label[r.label].append(r)
    rng = random.Random(seed)
    for label, recs in by_label.items():
        n = len(recs)
        if n == 0:
            continue
        if group_split and HAS_IMAGEHASH:
            gmap = build_near_groups(recs, near_thr)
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


def analyze_near_duplicates(clean: List[ImgRec], threshold: int):
    summary = []
    report_rows = []
    by_label = defaultdict(list)
    for r in clean:
        by_label[r.label].append(r)
    for label, recs in by_label.items():
        hashes = [phash_obj(r.phash) for r in recs]
        parent = list(range(len(recs)))
        def find(a):
            while parent[a]!=a: parent[a]=parent[parent[a]]; a=parent[a]
            return a
        def union(a,b):
            pa,pb=find(a),find(b)
            if pa!=pb: parent[pb]=pa
        for i in range(len(recs)):
            hi=hashes[i]
            if hi is None: continue
            for j in range(i+1,len(recs)):
                hj=hashes[j]
                if hj is None: continue
                if (hi-hj) <= threshold:
                    union(i,j)
        clusters=defaultdict(list)
        for i in range(len(recs)): clusters[find(i)].append(i)
        groups=[g for g in clusters.values() if len(g)>1]
        by_src=Counter()
        for g in groups:
            srcs=Counter(recs[i].source_id for i in g)
            for sid,c in srcs.items():
                if c>1: by_src[sid]+=1
            report_rows.append({"label":label,"group_size":len(g),"sources":dict(Counter(recs[i].source_id for i in g)),"paths":" | ".join(recs[i].src_rel for i in g[:8])})
        summary.append({"label":label,"total_clean":len(recs),"near_dup_groups":len(groups),"groups_by_source_overlap":dict(by_src)})
    return report_rows, summary


def check_split_leakage(selected: List[ImgRec], threshold: int):
    pairs = []
    by_label = defaultdict(list)
    for r in selected: by_label[r.label].append(r)
    for label, recs in by_label.items():
        hashes=[phash_obj(r.phash) for r in recs]
        for i in range(len(recs)):
            hi=hashes[i]
            if hi is None: continue
            for j in range(i+1,len(recs)):
                hj=hashes[j]
                if hj is None: continue
                if recs[i].split == recs[j].split: continue
                d = hi-hj
                if d <= threshold:
                    pairs.append({"label":label,"distance":int(d),"split_a":recs[i].split,"split_b":recs[j].split,"path_a":recs[i].src_rel,"path_b":recs[j].src_rel,"source_a":recs[i].source_id,"source_b":recs[j].source_id})
    return pairs


def main() -> int:
    args = parse_args()
    root = Path.cwd().resolve()
    mapping = load_mapping((root / args.mapping).resolve())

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
        ok, reason, w, h, md5, ph = validate_image(r.src, args.min_size)
        r.width, r.height, r.md5, r.phash = w, h, md5, ph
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
                "hash_type": "md5", "hash": h, "path": r.src_rel, "label": r.label,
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

    # Perceptual dedup if available
    if HAS_IMAGEHASH:
        # cross-label perceptual: reject all involved from all labels
        kept = [r for r in all_rows if r.status != "rejected" and r.phash]
        parent = list(range(len(kept)))
        def find(a):
            while parent[a]!=a:
                parent[a]=parent[parent[a]]; a=parent[a]
            return a
        def union(a,b):
            pa,pb=find(a),find(b)
            if pa!=pb: parent[pb]=pa
        hashes = []
        for r in kept:
            try: hashes.append(imagehash.hex_to_hash(r.phash))
            except Exception: hashes.append(None)
        for i in range(len(kept)):
            if hashes[i] is None: continue
            for j in range(i+1,len(kept)):
                if hashes[j] is None: continue
                if (hashes[i]-hashes[j]) <= args.phash_threshold:
                    union(i,j)
        clusters: Dict[int, List[int]] = defaultdict(list)
        for i in range(len(kept)):
            clusters[find(i)].append(i)
        for members_idx in clusters.values():
            if len(members_idx) < 2: continue
            labels = {kept[i].label for i in members_idx}
            if len(labels) > 1:
                lbls_sorted = sorted(labels)
                for i2 in range(len(lbls_sorted)):
                    for j2 in range(i2+1,len(lbls_sorted)):
                        cross_label_pair_counts[(lbls_sorted[i2], lbls_sorted[j2])] += 1
                rep = kept[members_idx[0]]
                for i2 in members_idx:
                    r = kept[i2]
                    if r.status != "rejected":
                        r.status, r.reason = "rejected", f"cross_label_duplicate_phash:{rep.phash}"
                        cross_label_removed_per_label[r.label] += 1
                    cross_label_rows.append({
                        "hash_type":"phash","hash":r.phash,"path":r.src_rel,"label":r.label,
                        "source":r.source_name,"folder":str(Path(r.src_rel).parent).replace('\\','/'),
                        "action":"rejected_from_all_labels",
                    })
        # within-label perceptual dedup keep one
        kept2 = [r for r in all_rows if r.status != "rejected" and r.phash]
        for i, r in enumerate(kept2):
            if r.status == "rejected": continue
            try: h1=imagehash.hex_to_hash(r.phash)
            except Exception: continue
            for j in range(i+1,len(kept2)):
                o=kept2[j]
                if o.status=="rejected" or o.label!=r.label or not o.phash: continue
                try: h2=imagehash.hex_to_hash(o.phash)
                except Exception: continue
                if (h1-h2) <= args.phash_threshold:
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

    stratified_split(selected, args.seed, group_split=args.group_split, near_thr=args.near_dup_threshold)

    # assign destination paths
    for r in selected:
        ext = r.ext.lower()
        if ext not in {".jpg", ".jpeg", ".png"}:
            ext = ".jpg"
        name = f"{Path(r.src_rel).stem}__{r.md5[:10]}{ext}"
        r.dst_rel = f"{args.out_dataset}/{r.split}/{r.label}/{name}".replace("\\", "/")

    # --- Additional safeguards / analyses ---
    savar_pattern_report = analyze_savar_filenames(mapping, root)
    near_dup_report, near_dup_summary = analyze_near_duplicates(clean, args.near_dup_threshold)
    leakage_pairs = check_split_leakage(selected, args.near_dup_threshold)
    leakage_warning = ""
    if leakage_pairs:
        leakage_warning = f"PERINGATAN KERAS: {len(leakage_pairs)} pasangan near-duplicate lintas split terdeteksi (jarak phash <= {args.near_dup_threshold}). Penyalinan HARUS dihentikan."
        alloc_warnings.append(leakage_warning)

    # Extra reports
    near_csv = (root / "reports/near_duplicates.csv").resolve()
    near_csv.parent.mkdir(parents=True, exist_ok=True)
    with near_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["label","group_size","sources","paths"])
        w.writeheader()
        for row in near_dup_report:
            w.writerow({**row, "sources": json.dumps(row["sources"], ensure_ascii=False)})
    leak_csv = (root / "reports/split_leakage.csv").resolve()
    with leak_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["label","distance","split_a","split_b","path_a","path_b","source_a","source_b"])
        w.writeheader()
        for row in leakage_pairs:
            w.writerow(row)
    savar_json = (root / "reports/savar_name_patterns.json").resolve()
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
    cross_path = (root / "reports/cross_label_duplicates.csv").resolve()
    cross_path.parent.mkdir(parents=True, exist_ok=True)
    with cross_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["hash_type","hash","path","label","source","folder","action"])
        w.writeheader()
        for row in cross_label_rows:
            w.writerow(row)

    # Copy if not dry-run
    copied = 0
    if not args.dry_run and not fatal_alloc:
        if leakage_pairs:
            print(f"ERROR: Penyalinan dibatalkan karena kebocoran lintas split terdeteksi: {len(leakage_pairs)} pasangan.", file=sys.stderr)
            fatal_alloc = True
        else:
            for r in selected:
                dst = (root / r.dst_rel).resolve()
                safe_copy(r.src, dst)
                copied += 1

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
    report_md = (root / args.report_md).resolve()
    report_csv = (root / args.report_csv).resolve()
    report_md.parent.mkdir(parents=True, exist_ok=True)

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
                lines.append(f"  - size={ex['group_size']} sources={ex['sources']} paths={ex['paths']}")
    lines.append("")
    lines.append("## Pemeriksaan kebocoran lintas split (phash jarak <= ambang)\n")
    if leakage_pairs:
        lines.append(f"- PERINGATAN KERAS: {len(leakage_pairs)} pasangan lintas split terdeteksi. Penyalinan harus dihentikan.")
        for lp in leakage_pairs[:20]:
            lines.append(f"  - label {lp['label']} dist={lp['distance']} {lp['split_a']}:{lp['path_a']} <-> {lp['split_b']}:{lp['path_b']}")
    else:
        lines.append(f"- Tidak ada pasangan lintas split dengan jarak <= {args.near_dup_threshold}.")
    lines.append("")
    lines.append("## Duplikat lintas label\n")
    lines.append("Kebijakan: jika hash sama muncul di >1 label, gambar dihapus dari SEMUA label. Duplikat dalam satu label: pertahankan satu.")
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
    lines.append(f"\nDetail: `reports/cross_label_duplicates.csv` ({len(cross_label_rows)} baris).")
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
    print(f"Near-dup CSV: {near_csv}")
    print(f"Leakage CSV: {leak_csv}")
    print(f"Savar pattern JSON: {savar_json}")
    print(f"Selected: {len(selected)}; Copied: {copied}; FatalAlloc: {fatal_alloc}; LeakagePairs: {len(leakage_pairs)}")
    if fatal_alloc:
        print("STATUS: GAGAL karena label kosong (sesuai aturan). Lihat laporan.", file=sys.stderr)
        return 4
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
