"""Huấn luyện bộ phân loại tờ tiền (float), và tinh chỉnh kèm lượng tử hóa (QAT) int8 / int4.

Chạy (trong class2_money/):
    python model/huan_luyen/train.py                                         # M8, ảnh 64 màu, mọi nguồn -> M8_64c
    python model/huan_luyen/train.py --sources synthetic --epochs 10         # chạy thử nhanh trên dữ liệu giả
    python model/huan_luyen/train.py --arch M16 --img 64                     # biến thể để so sánh -> M16_64c
    python model/huan_luyen/train.py --gray                                  # ảnh xám -> M8_64g
    python model/huan_luyen/train.py --qat --wbits 8 --from M8_64c           # QAT int8 -> M8_64c_q8
    python model/huan_luyen/train.py --qat --wbits 4 --from M8_64c           # QAT int4 -> M8_64c_w4
    python model/huan_luyen/train.py --qat --wbits 4 --first-last 8 --from M8_64c   # int4, riêng conv1 và fc giữ int8 -> M8_64c_w4f8

Kết quả:
    model/checkpoints/<run>.pt          trọng số tốt nhất theo độ chính xác trên tập val (không commit)
    figures/huan_luyen/train_<run>.png       đồ thị loss và độ chính xác theo epoch
    model/results.md                    mục "Huấn luyện <run>"

Bước QAT (docs/thiet_ke/HUAN_LUYEN_DANH_GIA.md mục 2): gộp BN của mạng float -> hiệu chuẩn activation trên ảnh train ->
chọn thang lũy thừa của 2 cho từng tầng (cố định) -> tinh chỉnh với làm tròn giả giống hệt golden_int.py.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import sys
import time

import numpy as np
import torch
import torch.nn.functional as F

import config
import data
import evaluate
import net
import qat
import report


def run_epochs(model, loader, val_fn, epochs, lr, ck_base, ck_path, log_name):
    """Vòng huấn luyện chung cho float và QAT. Lưu checkpoint có độ chính xác val cao nhất."""
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=config.WEIGHT_DECAY)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=epochs * len(loader), pct_start=0.15)
    best, history, t0 = -1.0, [], time.time()
    for epoch in range(1, epochs + 1):
        model.train()
        tot, correct, n = 0.0, 0, 0
        for x, y in loader:
            logits = model(x)
            loss = F.cross_entropy(logits, y)
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
            tot += loss.item() * len(x)
            correct += int((logits.argmax(1) == y).sum())
            n += len(x)
        model.eval()
        acc_val = val_fn(model)
        history.append({"epoch": epoch, "loss": tot / n, "acc_train": correct / n, "acc_val": acc_val})
        mark = ""
        if acc_val > best:
            best, mark = acc_val, "  *lưu"
            torch.save({**ck_base, "state_dict": model.state_dict(), "epoch": epoch, "val_acc": acc_val}, ck_path)
        print(f"{log_name} epoch {epoch:3d}  loss {tot / n:.4f}  đúng train {correct / n:.3f}  đúng val {acc_val:.3f}{mark}",
              flush=True)
    return history, (time.time() - t0) / 60


def plot(history, run):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    config.FIG_TRAIN.mkdir(parents=True, exist_ok=True)
    ep = [h["epoch"] for h in history]
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    ax[0].plot(ep, [h["loss"] for h in history])
    ax[0].set_xlabel("epoch")
    ax[0].set_ylabel("loss train")
    ax[1].plot(ep, [h["acc_train"] for h in history], label="train (có tăng cường)")
    ax[1].plot(ep, [h["acc_val"] for h in history], label="val")
    ax[1].set_xlabel("epoch")
    ax[1].set_ylabel("độ chính xác từng khung")
    ax[1].legend()
    fig.suptitle(f"Huấn luyện {run}")
    fig.tight_layout()
    path = config.FIG_TRAIN / f"train_{run}.png"
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", default=config.DEFAULT_ARCH, choices=list(config.ARCHS))
    ap.add_argument("--img", type=int, default=config.IMG_SIZE, choices=[32, 48, 64, 96])
    ap.add_argument("--gray", action="store_true", help="dùng ảnh xám (mặc định ảnh màu)")
    ap.add_argument("--sources", default=None, help="các nguồn trong data/class2_money/, cách nhau dấu phẩy")
    ap.add_argument("--epochs", type=int, default=None, help=f"mặc định {config.EPOCHS} (float), {config.QAT_EPOCHS} (QAT)")
    ap.add_argument("--batch", type=int, default=config.BATCH_SIZE)
    ap.add_argument("--lr", type=float, default=None, help=f"mặc định {config.LR} (float), {config.QAT_LR} (QAT)")
    ap.add_argument("--qat", action="store_true", help="tinh chỉnh kèm lượng tử hóa từ một lượt float (--from)")
    ap.add_argument("--from", dest="src", default=None, help="lượt float làm điểm xuất phát cho QAT, ví dụ M8_64c")
    ap.add_argument("--wbits", type=int, default=8, choices=[8, 4])
    ap.add_argument("--first-last", type=int, default=None, choices=[8], help="giữ conv1 và fc ở int8 khi --wbits 4")
    ap.add_argument("--tag", default="", help="hậu tố tên lượt chạy")
    ap.add_argument("--seed", type=int, default=config.SEED)
    ap.add_argument("--workers", type=int, default=config.NUM_WORKERS, help="số tiến trình tăng cường song song")
    ap.add_argument("--wb", type=float, default=None, help=f"lệch cân bằng trắng khi tăng cường (mặc định {config.WB_JITTER})")
    a = ap.parse_args()
    if a.wb is not None:                               # bật tăng cường màu mạnh: --wb 0.25 (kèm độ bão hòa 0,6–1,3)
        config.WB_JITTER = a.wb
        config.SAT_JITTER = (0.6, 1.3) if a.wb > 0 else (1.0, 1.0)

    torch.manual_seed(a.seed)
    np.random.seed(a.seed)
    if a.qat:
        if not a.src:
            raise SystemExit("--qat cần --from <lượt float>, ví dụ --from M8_64c")
        base_model, base = evaluate.load_model(a.src)
        arch, img, gray, sources = base["arch"], base["img"], base["gray"], base["sources"]
        tag = a.tag or (f"q{a.wbits}" if a.wbits == 8 else f"w4{'f8' if a.first_last else ''}")
        run = f"{a.src}_{tag}"
    else:
        arch, img, gray = a.arch, a.img, a.gray
        run = config.run_name(arch, img, gray, a.tag)
    ds = data.load_sources(sources if a.qat else (a.sources.split(",") if a.sources else None))
    sources = ds["sources"]
    leaks = data.check_leak(ds)
    if leaks:
        raise SystemExit("Dữ liệu bị rò rỉ giữa các tập (xem python model/chung/data.py):\n  " + "\n  ".join(leaks[:10]))
    parts = data.split(ds)
    if len(parts["train"]) == 0 or len(parts["val"]) == 0:
        raise SystemExit("Tập train hoặc val rỗng: kiểm tra split.csv (xem python model/chung/data.py).")
    print(f"Lượt chạy {run}: nguồn {sources}, train {len(parts['train'])} / val {len(parts['val'])} / "
          f"test {len(parts['test'])} khung")

    train_set = data.FrameDataset(ds, parts["train"], img, gray, train=True, seed=a.seed)
    sampler = data.balanced_sampler(ds["label"][parts["train"]], a.seed)
    # Python 3.14 đổi cách mặc định tạo tiến trình con trên Linux từ "fork" sang "forkserver": mỗi worker phải nhận BẢN SAO
    # của cả tập ảnh qua pickle (D3: khoảng 1,4 GB/worker) -> hết RAM, lỗi "pickle data was truncated" (NHAT_KY 13/12, 21:30).
    # "fork" cho worker dùng chung bộ nhớ của tiến trình chính (copy-on-write), không phải chép dữ liệu.
    ctx = "fork" if (a.workers > 0 and sys.platform.startswith("linux")) else None
    loader = torch.utils.data.DataLoader(train_set, batch_size=a.batch, sampler=sampler, num_workers=a.workers,
                                         persistent_workers=a.workers > 0, multiprocessing_context=ctx)
    val_fn = lambda m: evaluate.evaluate_frames(ds, parts["val"], evaluate.float_predictor(m, img, gray))["acc"]
    ck_base = {"arch": arch, "img": img, "gray": gray, "run": run, "sources": sources, "seed": a.seed,
               "wb": config.WB_JITTER}
    config.CKPT_DIR.mkdir(parents=True, exist_ok=True)
    ck_path = config.CKPT_DIR / f"{run}.pt"

    if a.qat:
        layers = qat.fold_bn(base_model)
        model = qat.FoldedNet(layers)
        rng = np.random.default_rng(a.seed)
        calib_idx = rng.choice(parts["train"], min(config.CALIB_IMAGES, len(parts["train"])), replace=False)
        x = torch.stack([data.to_tensor(v, gray) for v in data.plain_batch(ds, calib_idx, img, gray)])
        model.qcfg = qat.choose_qcfg(layers, model.calib_amax(x), a.wbits, a.first_last)
        acc0 = val_fn(model)
        print(f"Trước QAT (lượng tử hóa thẳng, {a.wbits} bit): đúng val {acc0:.3f}; thang: {model.qcfg}")
        ck_base.update(kind="qat", layers=layers, qcfg=model.qcfg, wbits=a.wbits, first_last=a.first_last,
                       src=a.src, acc_before=acc0)
        epochs, lr = a.epochs or config.QAT_EPOCHS, a.lr or config.QAT_LR
    else:
        model = net.build(arch, img, gray)
        ck_base.update(kind="float")
        epochs, lr = a.epochs or config.EPOCHS, a.lr or config.LR
    history, minutes = run_epochs(model, loader, val_fn, epochs, lr, ck_base, ck_path, run)

    fig = plot(history, run)
    best = max(history, key=lambda h: h["acc_val"])
    cmd = (f"--qat --wbits {a.wbits}{f' --first-last {a.first_last}' if a.first_last else ''} --from {a.src}" if a.qat
           else f"--arch {arch} --img {img}{' --gray' if gray else ''}")
    rows = [("Ảnh vào", f"{img}×{img} {'xám' if gray else 'màu'}"),
            ("Tham số (sau gộp BN)", f"{net.deploy_params(arch, img, gray):,}"),
            ("MAC mỗi lần nhìn", f"{net.total_macs(arch, img, gray):,}")]
    if a.qat:
        rows.append(("Trọng số", f"int{a.wbits}" + (" (conv1, fc int8)" if a.first_last else "")))
        rows.append(("Đúng val trước QAT (làm tròn thẳng)", f"{ck_base['acc_before']:.3f}"))
    rows.append(("Đúng val tốt nhất", f"**{best['acc_val']:.3f}** ở epoch {best['epoch']}"))
    body = (f"> Ghi bởi `python model/huan_luyen/train.py {cmd}{f' --tag {a.tag}' if a.tag else ''}` – nguồn "
            f"{', '.join(sources)}; {epochs} epoch, lr {lr:g}, {minutes:.1f} phút; seed {a.seed}.\n\n"
            "| Mục | Giá trị |\n|---|---|\n" + "\n".join(f"| {k} | {v} |" for k, v in rows) +
            f"\n\nĐồ thị: `{fig.relative_to(config.CLASS_ROOT).as_posix()}`. Tiếp theo: "
            f"`python model/luong_tu/quantize.py --run {run}`.")
    report.update_section(f"Huấn luyện {run}", body)
    print(f"\n✓ Xong {run}: đúng val tốt nhất {best['acc_val']:.3f}. Checkpoint: model/checkpoints/{run}.pt")


if __name__ == "__main__":
    main()
