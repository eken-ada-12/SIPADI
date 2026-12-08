from __future__ import annotations

import csv
import json
import statistics
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
TRAIN_DIR = ROOT / "reports" / "v2" / "training"
SEEDS = [42, 43, 44]
LABELS = [
    "0-Padi sehat",
    "1-Hawar daun bakteri (Bacterial Leaf Blight)",
    "2-Bercak cokelat (Brown Spot)",
    "3-Hawar pelepah (Sheath Blight)",
    "4-Tungro",
    "5-Bercak cokelat sempit (Narrow Brown Leaf Spot)",
    "7-Blas (Leaf Blast)",
]


def load_eval(seed: int, split: str) -> dict:
    p = TRAIN_DIR / f"seed{seed}" / f"eval_{split}.json"
    return json.loads(p.read_text(encoding="utf-8"))


def fmt(x: float) -> str:
    return f"{x:.4f}"


def mean_std(values):
    return statistics.mean(values), (statistics.stdev(values) if len(values) > 1 else 0.0)


def save_cm(cm: np.ndarray, labels, out_png: Path, out_csv: Path):
    fig, ax = plt.subplots(figsize=(10, 8))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(len(labels)))
    ax.set_yticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=45, ha="right")
    ax.set_yticklabels(labels)
    ax.set_xlabel("Prediksi")
    ax.set_ylabel("Aktual")
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(j, i, str(int(cm[i, j])), ha="center", va="center", color="black", fontsize=8)
    fig.colorbar(im, ax=ax)
    fig.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=180)
    plt.close(fig)
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["actual\\pred"] + labels)
        for i, row in enumerate(cm):
            w.writerow([labels[i]] + row.tolist())


def main() -> None:
    evals = {seed: {split: load_eval(seed, split) for split in ("val", "test")} for seed in SEEDS}

    lines = ["# Ringkasan Metrik Retraining dataset_v2", ""]
    lines.append("Model: MobileNetV3-Small, 7 kelas (label 0,1,2,3,4,5,7). Seed 42/43/44.")
    lines.append("Metrik dihitung pada checkpoint terbaik tiap seed (dipilih dari val macro-F1).")
    lines.append("")

    for split in ("val", "test"):
        lines.append(f"## {split.upper()}")
        lines.append("")
        lines.append("| Seed | Accuracy | Macro-F1 | Macro-Precision | Macro-Recall | Weighted-F1 |")
        lines.append("|---:|---:|---:|---:|---:|---:|")
        for seed in SEEDS:
            m = evals[seed][split]["metrics"]
            lines.append(
                f"| {seed} | {fmt(m['accuracy'])} | {fmt(m['macro_f1'])} | "
                f"{fmt(m['macro_precision'])} | {fmt(m['macro_recall'])} | {fmt(m['weighted_f1'])} |"
            )
        accs = [evals[s][split]["metrics"]["accuracy"] for s in SEEDS]
        f1s = [evals[s][split]["metrics"]["macro_f1"] for s in SEEDS]
        ps = [evals[s][split]["metrics"]["macro_precision"] for s in SEEDS]
        rs = [evals[s][split]["metrics"]["macro_recall"] for s in SEEDS]
        wf = [evals[s][split]["metrics"]["weighted_f1"] for s in SEEDS]
        a_m, a_s = mean_std(accs)
        f_m, f_s = mean_std(f1s)
        p_m, p_s = mean_std(ps)
        r_m, r_s = mean_std(rs)
        w_m, w_s = mean_std(wf)
        lines.append(
            f"| **Mean ± SD** | {fmt(a_m)} ± {fmt(a_s)} | {fmt(f_m)} ± {fmt(f_s)} | "
            f"{fmt(p_m)} ± {fmt(p_s)} | {fmt(r_m)} ± {fmt(r_s)} | {fmt(w_m)} ± {fmt(w_s)} |"
        )
        lines.append("")

        # per-class mean/std
        lines.append(f"### Metrik per kelas {split.upper()} (mean ± SD antar seed)")
        lines.append("")
        lines.append("| index | label_id | nama | precision | recall | f1 | support/seed |")
        lines.append("|---:|---:|---|---:|---:|---:|---:|")
        for idx in range(len(LABELS)):
            rows = [evals[s][split]["metrics"]["per_class"][idx] for s in SEEDS]
            pc = [r["precision"] for r in rows]
            rc = [r["recall"] for r in rows]
            f1 = [r["f1"] for r in rows]
            sup = rows[0]["support"]
            label_id, label_name = LABELS[idx].split("-", 1)
            line = f"| {idx} | {label_id} | {label_name} |"
            for vals in (pc, rc, f1):
                m, s = mean_std(vals)
                line += f" {fmt(m)} ± {fmt(s)} |"
            line += f" {sup} |"
            lines.append(line)
        lines.append("")

    # Aggregate confusion matrices across seeds
    cm_sum = None
    for seed in SEEDS:
        with (TRAIN_DIR / f"seed{seed}" / "confusion_matrix_test.csv").open(encoding="utf-8") as f:
            rows = list(csv.reader(f))
        cm = np.array([[int(v) for v in row[1:]] for row in rows[1:]])
        cm_sum = cm if cm_sum is None else cm_sum + cm
    save_cm(cm_sum, LABELS, TRAIN_DIR / "confusion_matrix_test_aggregate.png", TRAIN_DIR / "confusion_matrix_test_aggregate.csv")
    lines.append("## Confusion matrix agregat test (jumlah 3 seed)")
    lines.append("")
    lines.append("Artefak: `confusion_matrix_test_aggregate.csv` dan `.png` di folder ini (nilai = jumlah prediksi 3 seed).")
    lines.append("")

    (TRAIN_DIR / "ringkasan_metrik.md").write_text("\n".join(lines), encoding="utf-8")

    # Error analysis from misclassified_test.csv
    pair_counter = Counter()
    examples = {}
    per_seed_counts = {}
    for seed in SEEDS:
        p = TRAIN_DIR / f"seed{seed}" / "misclassified_test.csv"
        with p.open(encoding="utf-8") as f:
            reader = csv.DictReader(f)
            n = 0
            for row in reader:
                n += 1
                pair = (int(row["true_label_id"]), int(row["pred_label_id"]))
                pair_counter[pair] += 1
                examples.setdefault(pair, []).append({
                    "seed": seed,
                    "path": row["path"],
                    "true_label_id": row["true_label_id"],
                    "true_name": row["true_name"],
                    "pred_label_id": row["pred_label_id"],
                    "pred_name": row["pred_name"],
                    "confidence": float(row["confidence"]),
                })
            per_seed_counts[seed] = n

    name_by_id = {int(lbl.split("-")[0]): lbl.split("-", 1)[1] for lbl in LABELS}
    err = ["# Analisis Kesalahan Klasifikasi (test, dataset_v2)", ""]
    err.append("Sumber: `misclassified_test.csv` tiap seed. Total salah klasifikasi per seed:")
    err.append("")
    for seed in SEEDS:
        err.append(f"- seed {seed}: {per_seed_counts[seed]} dari 73 gambar")
    err.append("")
    err.append("## Pasangan kelas paling sering tertukar (agregat 3 seed)")
    err.append("")
    err.append("| Peringkat | Aktual -> Prediksi | Jumlah |")
    err.append("|---:|---|---:|")
    for rank, (pair, count) in enumerate(pair_counter.most_common(10), 1):
        a, b = pair
        err.append(f"| {rank} | {a}-{name_by_id[a]} -> {b}-{name_by_id[b]} | {count} |")
    err.append("")

    # top 5 pairs examples up to 10 each
    for pair, count in pair_counter.most_common(5):
        a, b = pair
        err.append(f"## Contoh: {a}-{name_by_id[a]} -> {b}-{name_by_id[b]} (total {count})")
        err.append("")
        err.append("| # | Seed | Path | Confidence |")
        err.append("|---:|---:|---|---:|")
        for i, ex in enumerate(examples[pair][:10], 1):
            err.append(f"| {i} | {ex['seed']} | `{ex['path']}` | {ex['confidence']:.4f} |")
        err.append("")

    (TRAIN_DIR / "analisis_kesalahan.md").write_text("\n".join(err), encoding="utf-8")

    # Selection by val macro-F1
    selection = {"criterion": "val_macro_f1", "seeds": {}}
    for seed in SEEDS:
        selection["seeds"][str(seed)] = {
            "model": str(ROOT / "models" / "v2" / f"seed{seed}_best.pth"),
            "val": {
                "accuracy": evals[seed]["val"]["metrics"]["accuracy"],
                "macro_f1": evals[seed]["val"]["metrics"]["macro_f1"],
                "weighted_f1": evals[seed]["val"]["metrics"]["weighted_f1"],
            },
            "test": {
                "accuracy": evals[seed]["test"]["metrics"]["accuracy"],
                "macro_f1": evals[seed]["test"]["metrics"]["macro_f1"],
                "weighted_f1": evals[seed]["test"]["metrics"]["weighted_f1"],
            },
            "calibrated_threshold_val": evals[seed]["val"]["calibrated_threshold_val"],
        }
    best_seed = max(SEEDS, key=lambda s: evals[s]["val"]["metrics"]["macro_f1"])
    selection["best_seed"] = best_seed
    selection["best_val_macro_f1"] = evals[best_seed]["val"]["metrics"]["macro_f1"]
    selection["best_test_macro_f1"] = evals[best_seed]["test"]["metrics"]["macro_f1"]
    (TRAIN_DIR / "selection.json").write_text(json.dumps(selection, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"best_seed": best_seed, "best_val_macro_f1": selection["best_val_macro_f1"]}))


if __name__ == "__main__":
    main()
