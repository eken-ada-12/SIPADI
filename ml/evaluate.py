from __future__ import annotations
import argparse, csv, json
from pathlib import Path
import numpy as np
import torch
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix

from .config import Config, INDEX_TO_LABEL_ID, LABEL_NAMES, get_device
from .dataset import build_dataloaders
from .model import build_model
from .utils import set_seed, compute_metrics, save_json


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default=None)
    p.add_argument("--split", default="test", choices=["val","test"])
    p.add_argument("--batch-size", type=int, default=16)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--bootstrap", type=int, default=1000)
    p.add_argument("--output-md", default="reports/evaluasi_model.md")
    p.add_argument("--threshold", type=float, default=None)
    return p.parse_args()


def load_checkpoint(cfg: Config, model_path: Path, device):
    ckpt = torch.load(model_path, map_location=device, weights_only=False)
    model = build_model(cfg).to(device)
    model.load_state_dict(ckpt["model_state_dict"])
    model.eval()
    return model, ckpt


@torch.no_grad()
def collect_preds(model, loader, device):
    ys, preds, probs, paths = [], [], [], []
    for x, y, pth in loader:
        x = x.to(device)
        logits = model(x)
        prob = torch.softmax(logits, dim=1).cpu().numpy()
        pred = prob.argmax(1)
        ys.extend(y.numpy().tolist())
        preds.extend(pred.tolist())
        probs.extend(prob.tolist())
        paths.extend(list(pth))
    return np.array(ys), np.array(preds), np.array(probs), paths


def bootstrap_ci(y_true, y_pred, num_classes, n=1000, seed=42):
    rng = np.random.default_rng(seed)
    n_samples = len(y_true)
    accs, f1s = [], []
    for _ in range(n):
        idx = rng.integers(0, n_samples, size=n_samples)
        m = compute_metrics(y_true[idx].tolist(), y_pred[idx].tolist(), num_classes)
        accs.append(m["accuracy"])
        f1s.append(m["macro_f1"])
    def ci(arr):
        lo, hi = np.percentile(arr, [2.5, 97.5])
        return float(lo), float(hi)
    return {"accuracy": ci(accs), "macro_f1": ci(f1s), "accuracy_mean": float(np.mean(accs)), "macro_f1_mean": float(np.mean(f1s))}


def calibrate_threshold(y_true, probs, thresholds=None):
    if thresholds is None:
        thresholds = np.round(np.arange(0.30, 0.96, 0.05), 2)
    rows = []
    pred = probs.argmax(1)
    conf = probs.max(1)
    for t in thresholds:
        mask = conf >= t
        cov = float(mask.mean())
        if mask.sum() == 0:
            rows.append({"threshold": float(t), "coverage": cov, "accuracy": None, "macro_f1": None, "n": 0})
            continue
        m = compute_metrics(y_true[mask].tolist(), pred[mask].tolist(), probs.shape[1])
        rows.append({"threshold": float(t), "coverage": cov, "accuracy": m["accuracy"], "macro_f1": m["macro_f1"], "n": int(mask.sum())})
    # pick: highest macro_f1 among thresholds with coverage>=0.5, else highest coverage with acc>=0.5
    candidates = [r for r in rows if r["coverage"] >= 0.5 and r["macro_f1"] is not None]
    if candidates:
        best = sorted(candidates, key=lambda r: (r["macro_f1"], r["coverage"]), reverse=True)[0]
    else:
        candidates = [r for r in rows if r["macro_f1"] is not None]
        best = sorted(candidates, key=lambda r: (r["macro_f1"], r["coverage"]), reverse=True)[0] if candidates else {"threshold": 0.7}
    return best["threshold"], rows


def save_confusion_matrix(cm, labels, out_png: Path, out_csv: Path):
    fig, ax = plt.subplots(figsize=(10, 8))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(len(labels))); ax.set_yticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=45, ha="right")
    ax.set_yticklabels(labels)
    ax.set_xlabel("Prediksi"); ax.set_ylabel("Aktual")
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(j, i, str(cm[i,j]), ha="center", va="center", color="black", fontsize=8)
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


def main():
    args = parse_args()
    cfg = Config()
    cfg.ensure_dirs()
    set_seed(args.seed)
    device = get_device(cfg)
    model_path = Path(args.model) if args.model else cfg.best_model_path
    model, ckpt = load_checkpoint(cfg, model_path, device)

    _, val_ds, test_ds, _, val_loader, test_loader = build_dataloaders(cfg, batch_size=args.batch_size)
    loader = test_loader if args.split == "test" else val_loader
    ds = test_ds if args.split == "test" else val_ds

    y_true, y_pred, probs, paths = collect_preds(model, loader, device)
    metrics = compute_metrics(y_true.tolist(), y_pred.tolist(), cfg.num_classes)
    ci = bootstrap_ci(y_true, y_pred, cfg.num_classes, n=args.bootstrap, seed=args.seed)

    # threshold calibration only on val; for test report we can show val-calibrated threshold if available
    val_y, val_pred, val_probs, _ = collect_preds(model, val_loader, device)
    cal_thr, cal_rows = calibrate_threshold(val_y, val_probs)
    chosen_thr = args.threshold if args.threshold is not None else cal_thr

    class_labels = [f"{INDEX_TO_LABEL_ID[i]}-{LABEL_NAMES[INDEX_TO_LABEL_ID[i]]}" for i in range(cfg.num_classes)]
    cm = np.array(metrics["confusion_matrix"])
    cm_png = cfg.report_dir / f"confusion_matrix_{args.split}.png"
    cm_csv = cfg.report_dir / f"confusion_matrix_{args.split}.csv"
    save_confusion_matrix(cm, class_labels, cm_png, cm_csv)

    # misclassifications
    mis = []
    for yt, yp, pr, pth in zip(y_true, y_pred, probs, paths):
        if yt != yp:
            top3_idx = np.argsort(-pr)[:3]
            mis.append({
                "path": pth, "true_index": int(yt), "pred_index": int(yp),
                "true_label_id": INDEX_TO_LABEL_ID[int(yt)], "pred_label_id": INDEX_TO_LABEL_ID[int(yp)],
                "true_name": LABEL_NAMES[INDEX_TO_LABEL_ID[int(yt)]], "pred_name": LABEL_NAMES[INDEX_TO_LABEL_ID[int(yp)]],
                "confidence": float(pr[yp]),
                "top3": [{"index": int(i), "label_id": INDEX_TO_LABEL_ID[int(i)], "name": LABEL_NAMES[INDEX_TO_LABEL_ID[int(i)]], "prob": float(pr[i])} for i in top3_idx]
            })
    mis_csv = cfg.report_dir / f"misclassified_{args.split}.csv"
    with mis_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["path","true_label_id","true_name","pred_label_id","pred_name","confidence","top3"])
        w.writeheader()
        for r in mis:
            row = {k: r[k] for k in ["path","true_label_id","true_name","pred_label_id","pred_name","confidence"]}
            row["top3"] = json.dumps(r["top3"], ensure_ascii=False)
            w.writerow(row)

    # per-class csv
    per_csv = cfg.report_dir / f"per_class_metrics_{args.split}.csv"
    with per_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["index","label_id","name","precision","recall","f1","support"])
        w.writeheader()
        for row in metrics["per_class"]:
            i = row["index"]
            w.writerow({"index":i, "label_id":INDEX_TO_LABEL_ID[i], "name":LABEL_NAMES[INDEX_TO_LABEL_ID[i]], **{k:row[k] for k in ["precision","recall","f1","support"]}})

    # pair analysis
    def pair(a,b):
        # a,b label_ids
        ia, ib = [i for i,l in INDEX_TO_LABEL_ID.items() if l==a][0], [i for i,l in INDEX_TO_LABEL_ID.items() if l==b][0]
        return {"pair": f"{a}<->{b}", "a_to_b": int(cm[ia,ib]), "b_to_a": int(cm[ib,ia]), "a_support": int(cm[ia].sum()), "b_support": int(cm[ib].sum())}
    pairs = [pair(2,5), pair(1,3)]

    report = {
        "split": args.split, "model_path": str(model_path), "checkpoint": {k: ckpt.get(k) for k in ["best_val_macro_f1","seed"]},
        "metrics": metrics, "bootstrap_ci": ci, "calibrated_threshold_val": cal_thr, "calibration_rows_val": cal_rows,
        "chosen_threshold": chosen_thr, "confusion_matrix_png": str(cm_png), "confusion_matrix_csv": str(cm_csv),
        "misclassified_csv": str(mis_csv), "per_class_csv": str(per_csv), "pair_analysis": pairs,
        "n_samples": int(len(y_true)),
    }
    save_json(cfg.report_dir / f"eval_{args.split}.json", report)

    # markdown
    md = []
    md.append(f"# Evaluasi Model ({args.split})\n")
    md.append(f"- Model: `{model_path}`")
    md.append(f"- Split: {args.split} (n={len(y_true)})")
    md.append(f"- Accuracy: {metrics['accuracy']:.4f} (95% bootstrap CI {ci['accuracy'][0]:.4f}-{ci['accuracy'][1]:.4f})")
    md.append(f"- Macro F1: {metrics['macro_f1']:.4f} (95% bootstrap CI {ci['macro_f1'][0]:.4f}-{ci['macro_f1'][1]:.4f})")
    md.append(f"- Weighted F1: {metrics['weighted_f1']:.4f}")
    md.append(f"- Threshold terkalibrasi (val): {cal_thr}")
    md.append("\n## Peringatan")
    md.append("- Data uji sangat kecil (10-11 gambar/kelas). Metrik per kelas tidak stabil; interval bootstrap lebar adalah sinyal ketidakpastian, bukan jaminan.")
    md.append("- Threshold confidence bukan detektor gambar non-padi; label 6 ditunda dan tidak dilatih.")
    md.append("\n## Metrik Per Kelas")
    md.append("| index | label_id | nama | precision | recall | f1 | support |")
    md.append("|---:|---:|---|---:|---:|---:|---:|")
    for row in metrics["per_class"]:
        i=row["index"]; lid=INDEX_TO_LABEL_ID[i]
        md.append(f"| {i} | {lid} | {LABEL_NAMES[lid]} | {row['precision']:.4f} | {row['recall']:.4f} | {row['f1']:.4f} | {row['support']} |")
    md.append("\n## Analisis Pasangan Rawan Tertukar")
    for p in pairs:
        md.append(f"- {p['pair']}: a->b={p['a_to_b']}/{p['a_support']}, b->a={p['b_to_a']}/{p['b_support']}")
    md.append("\n## Artefak")
    for k in ["confusion_matrix_png","confusion_matrix_csv","misclassified_csv","per_class_csv"]:
        md.append(f"- {k}: `{report[k]}`")
    out_md = Path(args.output_md)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({"accuracy":metrics['accuracy'],"macro_f1":metrics['macro_f1'],"ci":ci,"calibrated_threshold_val":cal_thr}, ensure_ascii=False))


if __name__ == "__main__":
    main()
