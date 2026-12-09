"""Huấn luyện mạng FOMO đếm xe.

Chạy (trong thư mục class2_vehicle/):
    python model/train.py                                   # F8, ảnh 96 xám, mọi nguồn trong data/class2/
    python model/train.py --arch F16 --img 128 --rgb        # biến thể để so sánh
    python model/train.py --sources synthetic --epochs 5    # chạy thử nhanh trên dữ liệu giả
    python model/train.py --oversample 3 --tag os3          # bốc ảnh có xe buýt/xe tải gấp 3 lần, lưu F8_96g_os3

Kết quả:
    model/checkpoints/<run>.pt          trọng số float tốt nhất theo F1 trên tập val (không commit)
    model/figures/train_<run>.png       đồ thị loss và F1 theo epoch
    model/results.md                    mục "Huấn luyện <run>"
với <run> = <arch>_<img><g|c>, ví dụ F8_96g; thêm --tag X thì thành F8_96g_X (không ghi đè lượt gốc).

Hàm mất mát: cross-entropy tính trên TỪNG Ô của lưới, có trọng số lớp. Ô nền chiếm phần lớn lưới
(thường > 95%), nên nếu không tăng trọng số cho ô có xe, mạng sẽ học cách trả "nền" ở mọi ô.
"""

import argparse
import time

import numpy as np
import torch
import torch.nn.functional as F

import config
import data
import evaluate
import net
import report


def class_weights(ds, idx, obj_weight, balance):
    """Trọng số loss mỗi lớp: nền = 1, xe = obj_weight. balance=True: lớp hiếm (xe buýt, xe tải) được nhân
    thêm sqrt(số xe của lớp nhiều nhất / số xe của lớp đó), tối đa 4 lần."""
    w = np.ones(config.NUM_CLASSES, dtype=np.float32)
    w[1:] = obj_weight
    if balance:
        cnt = np.zeros(config.NUM_CLASSES)
        for j in idx:
            cnt += np.bincount(ds["objs"][j][:, 4].astype(int), minlength=config.NUM_CLASSES)
        top = cnt[1:].max()
        for c in range(1, config.NUM_CLASSES):
            if cnt[c] > 0:
                w[c] *= min(4.0, float(np.sqrt(top / cnt[c])))
    return torch.tensor(w)


def sample_weights(ds, idx, factor):
    """Trọng số bốc mẫu cho từng ảnh train: ảnh có ít nhất một xe thuộc config.OVERSAMPLE_CLASSES (xe buýt,
    xe tải) nặng gấp `factor` lần ảnh khác. Trả về (trọng số, tỉ lệ ảnh có xe hiếm)."""
    rare = np.array([np.isin(ds["objs"][j][:, 4].astype(int), config.OVERSAMPLE_CLASSES).any() for j in idx])
    return torch.as_tensor(np.where(rare, factor, 1.0), dtype=torch.double), float(rare.mean())


def plot(history, run):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    ep = [h["epoch"] for h in history]
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    ax[0].plot(ep, [h["loss"] for h in history])
    ax[0].set_xlabel("epoch")
    ax[0].set_ylabel("loss train")
    ax[1].plot(ep, [h["f1"] for h in history], label="F1 val (tất cả)")
    ax[1].plot(ep, [h["f1_loc"] for h in history], "--", label="F1 val (chỉ vị trí)")
    ax[1].set_xlabel("epoch")
    ax[1].legend()
    fig.suptitle(f"Huấn luyện {run}")
    fig.tight_layout()
    path = config.FIG_DIR / f"train_{run}.png"
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", default=config.DEFAULT_ARCH, choices=list(config.ARCHS))
    ap.add_argument("--img", type=int, default=config.IMG_SIZE, choices=[96, 128])
    ap.add_argument("--rgb", action="store_true", help="dùng ảnh màu (mặc định ảnh xám)")
    ap.add_argument("--sources", default=None, help="các nguồn trong data/class2/, cách nhau dấu phẩy")
    ap.add_argument("--epochs", type=int, default=config.EPOCHS)
    ap.add_argument("--batch", type=int, default=config.BATCH_SIZE)
    ap.add_argument("--lr", type=float, default=config.LR)
    ap.add_argument("--obj-weight", type=float, default=config.OBJ_WEIGHT)
    ap.add_argument("--balance", action="store_true", help="tăng trọng số cho lớp hiếm")
    ap.add_argument("--oversample", type=float, default=1.0,
                    help="ảnh có xe buýt/xe tải được bốc nhiều gấp K lần mỗi epoch (1 = tắt)")
    ap.add_argument("--tag", default="", help="hậu tố tên lượt chạy, ví dụ os3 -> F8_96g_os3")
    ap.add_argument("--seed", type=int, default=config.SEED)
    a = ap.parse_args()

    torch.manual_seed(a.seed)
    np.random.seed(a.seed)
    gray = not a.rgb
    run = config.run_name(a.arch, a.img, gray) + (f"_{a.tag}" if a.tag else "")
    ds = data.load_sources(a.sources.split(",") if a.sources else None)
    sources = sorted(set(map(str, ds["source"])))
    parts = data.split(ds)
    if len(parts["train"]) == 0 or len(parts["val"]) == 0:
        raise SystemExit("Tập train hoặc val rỗng: cần nhiều nhóm ảnh hơn (xem: python model/data.py).")
    print(f"Lượt chạy {run}: nguồn {sources}, train {len(parts['train'])} / val {len(parts['val'])} / "
          f"test {len(parts['test'])} ảnh")

    train_set = data.GridDataset(ds, parts["train"], a.img, gray, train=True, seed=a.seed)
    if a.oversample > 1:
        # Mỗi epoch vẫn bốc đúng len(train_set) ảnh (có lặp lại), nên thời gian một epoch không đổi;
        # chỉ tỉ lệ ảnh có xe buýt/xe tải trong mỗi epoch tăng lên.
        w, frac = sample_weights(ds, parts["train"], a.oversample)
        sampler = torch.utils.data.WeightedRandomSampler(w, num_samples=len(train_set), replacement=True,
                                                         generator=torch.Generator().manual_seed(a.seed))
        loader = torch.utils.data.DataLoader(train_set, batch_size=a.batch, sampler=sampler, num_workers=0)
        share = frac * a.oversample / (frac * a.oversample + 1 - frac)
        print(f"--oversample {a.oversample:g}: ảnh có xe buýt/xe tải chiếm {frac:.1%} tập train, "
              f"mỗi epoch được bốc khoảng {share:.1%}")
    else:
        loader = torch.utils.data.DataLoader(train_set, batch_size=a.batch, shuffle=True, num_workers=0)
    model = net.build(a.arch, gray)
    weights = class_weights(ds, parts["train"], a.obj_weight, a.balance)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=config.WEIGHT_DECAY)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=a.lr, total_steps=a.epochs * len(loader),
                                                pct_start=0.1)
    print(f"Trọng số loss mỗi lớp: {weights.numpy().round(2).tolist()}")

    config.CKPT_DIR.mkdir(parents=True, exist_ok=True)
    best, history, t0 = -1.0, [], time.time()
    for epoch in range(1, a.epochs + 1):
        model.train()
        tot, n = 0.0, 0
        for x, y, _ in loader:
            logits = model(x)
            loss = F.cross_entropy(logits, y, weight=weights, ignore_index=config.IGNORE)
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
            tot += loss.item() * len(x)
            n += len(x)
        model.eval()
        res = evaluate.evaluate(ds, parts["val"], evaluate.float_predictor(model), a.img, gray)
        f1 = evaluate.prf(*res["agg"]["all"][:, 1:].sum(1))[2]
        f1_loc = evaluate.prf(*res["loc"])[2]
        history.append({"epoch": epoch, "loss": tot / n, "f1": f1, "f1_loc": f1_loc})
        mark = ""
        if f1 > best:
            best, mark = f1, "  *lưu"
            torch.save({"state_dict": model.state_dict(), "arch": a.arch, "img": a.img, "gray": gray,
                        "run": run, "sources": sources, "epoch": epoch, "val_f1": f1,
                        "obj_weight": a.obj_weight, "balance": a.balance, "oversample": a.oversample,
                        "seed": a.seed},
                       config.CKPT_DIR / f"{run}.pt")
        print(f"epoch {epoch:3d}  loss {tot / n:.4f}  F1 val {f1:.3f} (vị trí {f1_loc:.3f})  "
              f"MAE {res['mae']:.2f}{mark}")

    minutes = (time.time() - t0) / 60
    fig = plot(history, run)
    best_ep = max(history, key=lambda h: h["f1"])
    macs = sum(v for _, v in net.mac_per_layer(a.arch, a.img, gray))
    flags = (f"{' --rgb' if a.rgb else ''}{' --balance' if a.balance else ''}"
             f"{f' --oversample {a.oversample:g}' if a.oversample > 1 else ''}{f' --tag {a.tag}' if a.tag else ''}")
    body = (f"> Ghi bởi `python model/train.py --arch {a.arch} --img {a.img}{flags}` – "
            f"nguồn {', '.join(sources)}; {a.epochs} epoch, {minutes:.1f} phút; seed {a.seed}.\n\n"
            f"| Mục | Giá trị |\n|---|---|\n"
            f"| Ảnh vào | {a.img}×{a.img} {'xám' if gray else 'RGB'}, lưới {a.img // config.STRIDE}×"
            f"{a.img // config.STRIDE} |\n"
            f"| Tham số (sau gộp BN) | {net.deploy_params(a.arch, gray):,} |\n"
            f"| MAC mỗi ảnh | {macs:,} |\n"
            f"| Trọng số loss | {weights.numpy().round(2).tolist()} |\n"
            f"| F1 val tốt nhất | **{best_ep['f1']:.3f}** ở epoch {best_ep['epoch']} "
            f"(chỉ vị trí {best_ep['f1_loc']:.3f}) |\n\n"
            f"Đồ thị: `{fig.relative_to(config.CLASS_ROOT).as_posix()}`. Điểm trên tập test: chạy "
            f"`python model/evaluate.py --run {run} --write`.")
    report.update_section(f"Huấn luyện {run}", body)
    print(f"\n✓ Xong {run}: F1 val tốt nhất {best:.3f}. Checkpoint: model/checkpoints/{run}.pt")


if __name__ == "__main__":
    main()
