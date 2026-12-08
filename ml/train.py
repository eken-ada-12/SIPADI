from __future__ import annotations
import argparse, csv, time, copy
from pathlib import Path
import torch
from torch import nn
from torch.optim import AdamW
from torch.optim.lr_scheduler import ReduceLROnPlateau

from .config import Config, INDEX_TO_LABEL_ID, LABEL_NAMES, get_device
from .dataset import build_dataloaders, save_class_names
from .model import build_model, freeze_backbone, unfreeze_last_blocks, get_param_groups
from .utils import set_seed, compute_metrics, save_json


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("--epochs-phase1", type=int, default=None)
    p.add_argument("--epochs-phase2", type=int, default=None)
    p.add_argument("--batch-size", type=int, default=None)
    p.add_argument("--lr-head", type=float, default=None)
    p.add_argument("--lr-backbone", type=float, default=None)
    p.add_argument("--subset", type=int, default=0, help="Use only N train samples for smoke test")
    p.add_argument("--device", default=None)
    p.add_argument("--output-model", default=None)
    p.add_argument("--output-log", default=None)
    return p.parse_args()


def apply_overrides(cfg: Config, args):
    if args.seed is not None: cfg.seed = args.seed
    if args.epochs_phase1 is not None: cfg.epochs_phase1 = args.epochs_phase1
    if args.epochs_phase2 is not None: cfg.epochs_phase2 = args.epochs_phase2
    if args.batch_size is not None: cfg.batch_size = args.batch_size
    if args.lr_head is not None: cfg.lr_head = args.lr_head
    if args.lr_backbone is not None: cfg.lr_backbone = args.lr_backbone
    if args.device is not None: cfg.device = args.device
    if args.output_model: cfg.best_model_path = Path(args.output_model)
    if args.output_log: cfg.log_csv_path = Path(args.output_log)
    return cfg


def evaluate_loader(model, loader, criterion, device, num_classes):
    model.eval()
    total_loss = 0.0
    ys, preds = [], []
    with torch.no_grad():
        for x, y, _ in loader:
            x, y = x.to(device), y.to(device)
            logits = model(x)
            loss = criterion(logits, y)
            total_loss += loss.item() * x.size(0)
            ys.extend(y.cpu().tolist())
            preds.extend(logits.argmax(1).cpu().tolist())
    metrics = compute_metrics(ys, preds, num_classes)
    metrics["loss"] = total_loss / max(len(loader.dataset), 1)
    return metrics


def train_one_epoch(model, loader, criterion, optimizer, device):
    model.train()
    total_loss = 0.0
    ys, preds = [], []
    for x, y, _ in loader:
        x, y = x.to(device), y.to(device)
        optimizer.zero_grad(set_to_none=True)
        logits = model(x)
        loss = criterion(logits, y)
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * x.size(0)
        ys.extend(y.cpu().tolist())
        preds.extend(logits.argmax(1).cpu().tolist())
    metrics = compute_metrics(ys, preds, model.classifier[-1].out_features)
    metrics["loss"] = total_loss / max(len(loader.dataset), 1)
    return metrics


def run_phase(model, train_loader, val_loader, criterion, optimizer, scheduler, device, cfg, start_epoch, epochs, phase_name, best_f1, best_state, patience_counter, log_rows):
    for epoch in range(start_epoch, start_epoch + epochs):
        t0 = time.time()
        tr = train_one_epoch(model, train_loader, criterion, optimizer, device)
        va = evaluate_loader(model, val_loader, criterion, device, cfg.num_classes)
        scheduler.step(va["loss"])
        dt = time.time() - t0
        row = {
            "epoch": epoch + 1, "phase": phase_name, "train_loss": tr["loss"], "train_acc": tr["accuracy"], "train_macro_f1": tr["macro_f1"],
            "val_loss": va["loss"], "val_acc": va["accuracy"], "val_macro_f1": va["macro_f1"], "lr": optimizer.param_groups[0]["lr"], "seconds": dt,
        }
        log_rows.append(row)
        print(f"epoch {epoch+1} {phase_name} train_loss={tr['loss']:.4f} val_loss={va['loss']:.4f} val_acc={va['accuracy']:.4f} val_macro_f1={va['macro_f1']:.4f} {dt:.1f}s")
        if va["macro_f1"] > best_f1:
            best_f1 = va["macro_f1"]
            best_state = copy.deepcopy(model.state_dict())
            patience_counter = 0
        else:
            patience_counter += 1
        if patience_counter >= cfg.early_stopping_patience:
            print(f"early stopping at epoch {epoch+1}")
            break
    return best_f1, best_state, patience_counter


def maybe_subset(train_ds, subset):
    if subset and subset > 0 and subset < len(train_ds):
        idx = list(range(subset))
        train_ds.samples = [train_ds.samples[i] for i in idx]
    return train_ds


def main():
    args = parse_args()
    cfg = apply_overrides(Config(), args)
    cfg.ensure_dirs()
    set_seed(cfg.seed)
    device = get_device(cfg)
    print(f"device={device} cuda={torch.cuda.is_available()} seed={cfg.seed}")

    train_ds, val_ds, test_ds, train_loader, val_loader, _ = build_dataloaders(cfg)
    train_ds = maybe_subset(train_ds, args.subset)
    if args.subset and args.subset > 0:
        from torch.utils.data import DataLoader
        train_loader = DataLoader(train_ds, batch_size=cfg.batch_size, shuffle=True, num_workers=cfg.num_workers)
    print(f"samples train={len(train_ds)} val={len(val_ds)} test={len(test_ds)}")
    class_map = save_class_names(cfg)

    model = build_model(cfg).to(device)
    criterion = nn.CrossEntropyLoss(label_smoothing=cfg.label_smoothing)

    log_rows = []
    best_f1 = -1.0
    best_state = None
    patience_counter = 0

    # Phase 1: head only
    freeze_backbone(model)
    optimizer = AdamW(get_param_groups(model, cfg.lr_head, cfg.lr_head, cfg.weight_decay), lr=cfg.lr_head)
    scheduler = ReduceLROnPlateau(optimizer, mode="min", factor=cfg.scheduler_factor, patience=cfg.scheduler_patience)
    best_f1, best_state, patience_counter = run_phase(model, train_loader, val_loader, criterion, optimizer, scheduler, device, cfg, 0, cfg.epochs_phase1, "phase1_head", best_f1, best_state, patience_counter, log_rows)

    # Phase 2: fine-tune last blocks
    if best_state is not None:
        model.load_state_dict(best_state)
    unfreeze_last_blocks(model, n_blocks=4)
    optimizer = AdamW(get_param_groups(model, cfg.lr_head, cfg.lr_backbone, cfg.weight_decay), lr=cfg.lr_backbone)
    scheduler = ReduceLROnPlateau(optimizer, mode="min", factor=cfg.scheduler_factor, patience=cfg.scheduler_patience)
    start_epoch = len(log_rows)
    patience_counter = 0
    best_f1, best_state, patience_counter = run_phase(model, train_loader, val_loader, criterion, optimizer, scheduler, device, cfg, start_epoch, cfg.epochs_phase2, "phase2_finetune", best_f1, best_state, patience_counter, log_rows)

    if best_state is None:
        best_state = copy.deepcopy(model.state_dict())

    cfg.best_model_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save({
        "model_state_dict": best_state,
        "config": cfg.to_dict(),
        "class_names": class_map,
        "index_to_label_id": INDEX_TO_LABEL_ID,
        "best_val_macro_f1": best_f1,
        "seed": cfg.seed,
    }, cfg.best_model_path)

    cfg.log_csv_path.parent.mkdir(parents=True, exist_ok=True)
    with cfg.log_csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(log_rows[0].keys()))
        w.writeheader(); w.writerows(log_rows)
    print(f"saved model {cfg.best_model_path}")
    print(f"saved log {cfg.log_csv_path}")
    print(f"best_val_macro_f1={best_f1:.4f}")


if __name__ == "__main__":
    main()
