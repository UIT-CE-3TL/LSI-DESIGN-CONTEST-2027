"""Bộ tìm tờ L8 cho chế độ 2 (nhiều tờ): cả khung 96x96 -> lưới 12x12, mỗi ô 3 lớp: 0 nền, 1 thân tờ, 2 tâm tờ.

Kiểu FOMO: conv 8P-16P-32P-32 rồi conv 1x1 (head) cho từng ô. Bộ tìm tờ KHÔNG đọc mệnh giá:
nó chỉ chỉ ra tâm và cỡ từng tờ; Pi cắt từng tờ từ khung gốc rồi đưa bộ phân loại (M8, D8, ...) đọc (doc_tong.py).

Chạy (trong class2_money/):
    python model/che_do_2/finder.py train                       # L8_96g (ảnh xám), 30 epoch
    python model/che_do_2/finder.py train --color               # L8_96c (ảnh màu)
    python model/che_do_2/finder.py eval --run L8_96g           # P/R/F1 tâm tờ, đếm đúng số tờ (val; --split test)
    python model/che_do_2/finder.py quantize --run L8_96g       # số nguyên int8 + kiểm tra khớp từng bit -> export_L8_96g/
    python model/che_do_2/finder.py show --run L8_96g           # vẽ kết quả lên vài ảnh val -> model/out/finder_*.jpg

Dữ liệu: data/class2_money/multi/*.npz (prepare_multi.py) và ảnh ghép multi/composite.npz (make_composite.py, chỉ train).
Nhãn lưới (tạo ngay lúc huấn luyện từ khung bao):
    ô "thân" (1): tâm ô nằm trong khung bao đã thu nhỏ còn 80% mỗi chiều (tránh lấn sang tờ bên cạnh);
    ô "tâm"  (2): ô chứa tâm khung bao (ghi đè lên "thân").
Hậu xử lý (dùng chung cho Pi):
    các ô "tâm" kề nhau (8 hướng) gộp thành một tờ; cạnh tờ ước lượng từ số ô thân+tâm gần tâm đó nhất;
    hai tâm quá gần nhau (< MERGE × cạnh) gộp làm một (tờ lớn cầm sát camera hay bị tách đôi).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import time

import numpy as np

import config
import qat
import report

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
except ImportError:
    torch = nn = F = None

SIZE = 96
STRIDE = 8                                   # 96 / 8 = 12 ô mỗi chiều
GRID = SIZE // STRIDE
SPEC = ((8, True), (16, True), (32, True), (32, False))
N_OUT = 3
CLASS_W = (1.0, 1.5, 6.0)                    # trọng số loss: ô tâm hiếm nên nặng hơn
BODY_SHRINK = 0.8
SIDE_K = 1.0                                 # hệ số đổi diện tích vùng tờ -> cạnh ô cắt; chọn lại trên val (eval in ra)
MERGE = 0.5                                  # hai tâm cách nhau < 0,5 × cạnh tờ lớn hơn -> cùng một tờ (detect)


def run_name(color, tag=""):
    return f"L8_{SIZE}{'c' if color else 'g'}" + (f"_{tag}" if tag else "")


# ---- Dữ liệu và nhãn lưới ----------------------------------------------------------------------
def load_multi(split, with_composite=True):
    import prepare_multi
    d = prepare_multi.load()
    keep = np.nonzero(d["split"] == split)[0]
    images = d["images"][keep]
    remap = -np.ones(len(d["images"]), np.int64)
    remap[keep] = np.arange(len(keep))
    b = d["boxes"][np.isin(d["boxes"][:, 0].astype(int), keep)].copy()
    b[:, 0] = remap[b[:, 0].astype(int)]
    out = {"images": images, "boxes": b, "path": d["path"][keep], "roi": d["roi"][keep], "group": d["group"][keep],
           "source": d["source"][keep]}
    comp = prepare_multi.MULTI_DIR / "composite.npz"
    if split == "train" and with_composite and comp.exists():
        c = np.load(comp)
        cb = c["boxes"].copy()
        cb[:, 0] += len(out["images"])
        out["images"] = np.concatenate([out["images"], c["images"]])
        out["boxes"] = np.concatenate([out["boxes"], cb])
        for k in ("path", "group", "source"):
            out[k] = np.concatenate([out[k], np.full(len(c["images"]), "composite")])
        out["roi"] = np.concatenate([out["roi"], np.zeros((len(c["images"]), 3), np.float32)])
    return out


def boxes_of(d, i):
    return d["boxes"][d["boxes"][:, 0] == i][:, 1:]


def grid_label(boxes):
    """boxes (k, 5) [cx, cy, w, h, lớp] theo điểm ảnh 96 -> nhãn lưới (12, 12) int64."""
    g = np.zeros((GRID, GRID), np.int64)
    cc = (np.arange(GRID) + 0.5) * STRIDE                     # tọa độ tâm các ô
    for cx, cy, w, h, _ in boxes:
        hx, hy = BODY_SHRINK * w / 2, BODY_SHRINK * h / 2
        mx = (cc >= cx - hx) & (cc <= cx + hx)
        my = (cc >= cy - hy) & (cc <= cy + hy)
        g[np.ix_(my, mx)] = np.maximum(g[np.ix_(my, mx)], 1)
    for cx, cy, w, h, _ in boxes:
        gx, gy = int(np.clip(cx // STRIDE, 0, GRID - 1)), int(np.clip(cy // STRIDE, 0, GRID - 1))
        g[gy, gx] = 2
    return g


def augment(img, boxes, rng):
    """Xoay 0/90/180/270 độ (tờ tiền nằm hướng nào cũng được), ánh sáng, mờ, nhiễu. Không lật gương."""
    import cv2
    k = int(rng.integers(4))
    b = boxes.copy()
    for _ in range(k):                                         # xoay 90° ngược chiều kim đồng hồ
        img = np.rot90(img)
        cx, cy, w, h = b[:, 0].copy(), b[:, 1].copy(), b[:, 2].copy(), b[:, 3].copy()
        b[:, 0], b[:, 1], b[:, 2], b[:, 3] = cy, SIZE - cx, h, w
    x = img.astype(np.float32) * rng.uniform(0.5, 1.35) + rng.uniform(-25, 25)
    m = x.mean()
    x = (x - m) * rng.uniform(0.7, 1.3) + m
    x *= rng.uniform(0.95, 1.05, 3)
    x = np.clip(x, 0, 255).astype(np.uint8)
    if rng.random() < 0.3:
        x = cv2.GaussianBlur(x, (3, 3), 0)
    if rng.random() < 0.4:
        x = np.clip(x.astype(np.float32) + rng.normal(0, rng.uniform(2, 8), x.shape), 0, 255).astype(np.uint8)
    return np.ascontiguousarray(x), b


def to_input(img_u8, color):
    """uint8 (96,96,3) -> ảnh vào mạng uint8: (96,96,3) màu hoặc (96,96) xám (cùng công thức với preprocess.to_gray)."""
    import preprocess
    return img_u8 if color else preprocess.to_gray(img_u8)


def to_tensor(x_u8):
    a = x_u8.astype(np.float32) / 256.0
    return torch.from_numpy(a.transpose(2, 0, 1) if a.ndim == 3 else a[None])


if torch is not None:
    class FinderNet(nn.Module):
        def __init__(self, in_ch=1, spec=SPEC):
            super().__init__()
            layers, c_in = [], in_ch
            for c, pool in spec:
                layers += [nn.Conv2d(c_in, c, 3, padding=1, bias=False), nn.BatchNorm2d(c), nn.ReLU(inplace=True)]
                if pool:
                    layers.append(nn.MaxPool2d(2))
                c_in = c
            self.features = nn.Sequential(*layers)
            self.head = nn.Conv2d(c_in, N_OUT, 1)

        def forward(self, x):
            return self.head(self.features(x))

    class GridSet(torch.utils.data.Dataset):
        def __init__(self, d, color, train, seed=config.SEED):
            self.d, self.color, self.train = d, color, train
            self.rng = np.random.default_rng(seed)

        def __len__(self):
            return len(self.d["images"])

        def __getitem__(self, i):
            img, b = self.d["images"][i], boxes_of(self.d, i)
            if self.train:
                img, b = augment(img, b, self.rng)
            return to_tensor(to_input(img, self.color)), torch.from_numpy(grid_label(b))


# ---- Hậu xử lý: lưới -> danh sách tờ ------------------------------------------------------------
def detect(cls_map):
    """cls_map (12,12) mã 0/1/2 -> list (cx, cy, cạnh) theo điểm ảnh 96. Dùng chung cho Pi (chỉ cần NumPy)."""
    centers = np.argwhere(cls_map == 2)
    if len(centers) == 0:
        return []
    lab = -np.ones(len(centers), np.int64)                     # gộp các ô tâm kề nhau (8 hướng)
    n = 0
    for i in range(len(centers)):
        if lab[i] >= 0:
            continue
        stack, lab[i] = [i], n
        while stack:
            j = stack.pop()
            near = np.nonzero((np.abs(centers - centers[j]).max(1) <= 1) & (lab < 0))[0]
            lab[near] = n
            stack += list(near)
        n += 1
    cents = np.array([centers[lab == k].mean(0) for k in range(n)])          # (hàng, cột)
    area = np.ones(n)
    cells = np.argwhere(cls_map > 0)
    if len(cells):
        d2 = ((cells[:, None, :] - cents[None]) ** 2).sum(-1)
        owner = d2.argmin(1)
        area = np.bincount(owner, minlength=n).astype(np.float64)
    out = []
    for k in range(n):
        side = SIDE_K * np.sqrt(area[k]) * STRIDE / BODY_SHRINK
        out.append([(cents[k, 1] + 0.5) * STRIDE, (cents[k, 0] + 0.5) * STRIDE, float(np.clip(side, 16, SIZE)), area[k]])
    # Gộp tâm trùng: một tờ LỚN (cầm sát camera) hay bị tách thành 2 vùng tâm. Hai tâm cách nhau < MERGE × cạnh lớn hơn
    # thì là một tờ: tâm mới = trung bình theo diện tích, cạnh tính lại từ tổng diện tích.
    merged = True
    while merged and len(out) > 1:
        merged = False
        for i in range(len(out)):
            for j in range(i + 1, len(out)):
                a, b = out[i], out[j]
                if np.hypot(a[0] - b[0], a[1] - b[1]) < MERGE * max(a[2], b[2]):
                    s_ = a[3] + b[3]
                    side = float(np.clip(SIDE_K * np.sqrt(s_) * STRIDE / BODY_SHRINK, 16, SIZE))
                    out[i] = [(a[0] * a[3] + b[0] * b[3]) / s_, (a[1] * a[3] + b[1] * b[3]) / s_, side, s_]
                    del out[j]
                    merged = True
                    break
            if merged:
                break
    return [(cx, cy, side) for cx, cy, side, _ in out]


def match(dets, gt, tol=1.5 * STRIDE, rel=0.3):
    """Ghép tâm dự đoán với tâm thật, tham lam theo khoảng cách. Ngưỡng cho tờ j: max(tol, rel × cạnh dài tờ j) điểm ảnh
    (tờ lớn chiếm cả khung thì lệch 12 điểm ảnh vẫn cắt trúng tờ). Trả về (tp, fp, fn, cặp)."""
    pairs, used = [], set()
    cand = sorted(((np.hypot(d[0] - g[0], d[1] - g[1]), i, j) for i, d in enumerate(dets) for j, g in enumerate(gt)))
    taken_d = set()
    for dist, i, j in cand:
        if dist <= max(tol, rel * max(gt[j][2], gt[j][3])) and i not in taken_d and j not in used:
            pairs.append((i, j))
            taken_d.add(i)
            used.add(j)
    return len(pairs), len(dets) - len(pairs), len(gt) - len(pairs), pairs


# ---- Huấn luyện, chấm --------------------------------------------------------------------------
def predict_maps(model, images, color, batch=256):
    out = []
    with torch.no_grad():
        for i in range(0, len(images), batch):
            x = torch.stack([to_tensor(to_input(v, color)) for v in images[i:i + batch]])
            out.append(model(x).argmax(1).numpy())
    return np.concatenate(out) if out else np.zeros((0, GRID, GRID), np.int64)


def score(d, maps):
    tp = fp = fn = 0
    exact, ratios = 0, []
    for i in range(len(d["images"])):
        gt = boxes_of(d, i)
        dets = detect(maps[i])
        a, b_, c, pairs = match(dets, gt)
        tp, fp, fn = tp + a, fp + b_, fn + c
        exact += int(len(dets) == len(gt))
        for di, gi in pairs:                                   # cạnh ước lượng so với cạnh dài khung bao thật
            ratios.append(max(gt[gi][2], gt[gi][3]) / dets[di][2])
    p, r = tp / max(tp + fp, 1), tp / max(tp + fn, 1)
    return {"P": p, "R": r, "F1": 2 * p * r / max(p + r, 1e-9), "dem_dung": exact / max(len(d["images"]), 1),
            "ti_le_canh": float(np.median(ratios)) if ratios else float("nan"), "n": len(d["images"])}


def train(a):
    torch.manual_seed(a.seed)
    run = run_name(a.color, a.tag)
    tr, va = load_multi("train"), load_multi("val")
    print(f"{run}: train {len(tr['images'])} ảnh ({len(tr['boxes'])} tờ), val {len(va['images'])} ảnh")
    model = FinderNet(3 if a.color else 1)
    loader = torch.utils.data.DataLoader(GridSet(tr, a.color, True, a.seed), batch_size=64, shuffle=True)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=config.WEIGHT_DECAY)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=a.lr, total_steps=a.epochs * len(loader), pct_start=0.15)
    wts = torch.tensor(CLASS_W)
    best, t0 = -1.0, time.time()
    config.CKPT_DIR.mkdir(parents=True, exist_ok=True)
    for ep in range(1, a.epochs + 1):
        model.train()
        tot = n = 0
        for x, y in loader:
            loss = F.cross_entropy(model(x), y, weight=wts)
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
            tot, n = tot + loss.item() * len(x), n + len(x)
        model.eval()
        s = score(va, predict_maps(model, va["images"], a.color))
        mark = ""
        if s["F1"] > best:
            best, mark = s["F1"], "  *lưu"
            torch.save({"state_dict": model.state_dict(), "color": a.color, "run": run, "epoch": ep, "val": s},
                       config.CKPT_DIR / f"{run}.pt")
        print(f"{run} epoch {ep:3d} loss {tot / n:.4f}  val F1 {s['F1']:.3f} (P {s['P']:.3f} R {s['R']:.3f}) "
              f"đếm đúng {s['dem_dung']:.3f}{mark}", flush=True)
    minutes = (time.time() - t0) / 60
    report.update_section(f"Bộ tìm tờ {run}", f"> Ghi bởi `python model/che_do_2/finder.py train{' --color' if a.color else ''}` – "
                          f"{a.epochs} epoch, {minutes:.1f} phút, seed {a.seed}. Dữ liệu: multi/monhauvd (train/val)"
                          f"{' + composite' if (len(tr['images']) > 1870) else ''}.\n\nF1 tâm tờ tốt nhất trên val: **{best:.3f}**. "
                          f"Tiếp theo: `python model/che_do_2/finder.py eval --run {run}`.")
    print(f"✓ {run}: F1 val tốt nhất {best:.3f}, {minutes:.1f} phút")


def load_finder(run):
    ck = torch.load(config.CKPT_DIR / f"{run}.pt", map_location="cpu", weights_only=False)
    m = FinderNet(3 if ck["color"] else 1)
    m.load_state_dict(ck["state_dict"])
    return m.eval(), ck


def evaluate(a):
    model, ck = load_finder(a.run)
    d = load_multi(a.split)
    s = score(d, predict_maps(model, d["images"], ck["color"]))
    n_gt = np.bincount(d["boxes"][:, 0].astype(int), minlength=len(d["images"]))
    print(f"{a.run} – tập {a.split}: {s['n']} ảnh. Tâm tờ P {s['P']:.3f} R {s['R']:.3f} F1 {s['F1']:.3f}; "
          f"đếm đúng số tờ {s['dem_dung']:.3f}; cạnh thật / cạnh ước lượng (trung vị) {s['ti_le_canh']:.2f}")
    maps = predict_maps(model, d["images"], ck["color"])
    for k in sorted(set(np.minimum(n_gt, 5))):
        m = np.minimum(n_gt, 5) == k
        sub = {"images": d["images"][m], "boxes": d["boxes"][np.isin(d["boxes"][:, 0], np.nonzero(m)[0])].copy()}
        remap = -np.ones(len(d["images"]), np.int64)
        remap[np.nonzero(m)[0]] = np.arange(m.sum())
        sub["boxes"][:, 0] = remap[sub["boxes"][:, 0].astype(int)]
        ss = score(sub, maps[m])
        print(f"   ảnh có {k}{'+' if k == 5 else ''} tờ: {int(m.sum()):4d} ảnh, F1 {ss['F1']:.3f}, đếm đúng {ss['dem_dung']:.3f}")
    report.update_section(f"Chấm bộ tìm tờ {a.run} (tập {a.split})",
                          f"> Ghi bởi `python model/che_do_2/finder.py eval --run {a.run} --split {a.split}`.\n\n"
                          f"| Chỉ số | Giá trị |\n|---|---|\n| Số ảnh | {s['n']} |\n| Tâm tờ P / R / F1 | "
                          f"{s['P']:.3f} / {s['R']:.3f} / **{s['F1']:.3f}** |\n| Đếm đúng số tờ | {s['dem_dung']:.3f} |\n"
                          f"| Cạnh thật ÷ cạnh ước lượng (trung vị) | {s['ti_le_canh']:.2f} |")


def quantize(a):
    """Gộp BN -> hiệu chuẩn -> int8 -> kiểm tra golden_int khớp từng bit với PyTorch -> export_<run>/qparams.npz."""
    import golden_int
    import quantize as qz
    model, ck = load_finder(a.run)
    color = ck["color"]
    tr, va = load_multi("train", with_composite=False), load_multi("val")
    layers = qat.fold_bn(model)
    rng = np.random.default_rng(config.SEED)
    pick = rng.choice(len(tr["images"]), min(500, len(tr["images"])), replace=False)
    x = torch.stack([to_tensor(to_input(tr["images"][i], color)) for i in pick])
    qcfg = qat.choose_qcfg(layers, qat.FoldedNet(layers).calib_amax(x), 8)
    q_layers = qat.quantize_layers(layers, qcfg)
    meta = {"run": a.run, "how": "PTQ int8", "arch": "L8", "img": SIZE, "gray": not color, "classes": ["nen", "than", "tam"],
            "grid": GRID, "f_logit": q_layers[-1]["f_acc"], "sources": ["multi/monhauvd"],
            "input": f"pixel uint8, f=8, {'R,G,B xen kẽ' if color else 'ảnh xám Y=(77R+150G+29B)>>8'}"}
    out_dir = config.export_dir_for(a.run)
    qz.save_qparams(q_layers, meta, out_dir)
    ql = golden_int.load_qparams(out_dir / "qparams.npz")
    imgs = np.stack([to_input(v, color) for v in va["images"]])
    g = np.concatenate([golden_int.infer(imgs[i:i + 256], ql, not color) for i in range(0, len(imgs), 256)])
    t = qz.torch_int_forward(q_layers, golden_int.to_nchw(imgs[:64], not color))
    same = bool((g[:64] == t).all())
    s_f = score(va, predict_maps(model, va["images"], color))
    s_i = score(va, g.argmax(1))
    print(f"F1 val: float {s_f['F1']:.3f}  số nguyên {s_i['F1']:.3f}; golden khớp từng bit với PyTorch: {'CÓ' if same else 'KHÔNG'}")
    for q in q_layers:
        print(f"   {q['name']:6s} int{q['wbits']} f_in {q['f_in']} fw {q['fw']} " +
              (f"f_out {q['f_out']} shift {q['shift']} {'+pool' if q['pool'] else ''}" if q["type"] == "conv" else "(logit int32)"))
    report.update_section(f"Lượng tử hóa bộ tìm tờ {a.run}",
                          f"> Ghi bởi `python model/che_do_2/finder.py quantize --run {a.run}` – PTQ int8.\n\n"
                          f"F1 tâm tờ trên val: float {s_f['F1']:.3f}, số nguyên {s_i['F1']:.3f}. golden_int khớp từng bit "
                          f"với cách tính PyTorch: {'có' if same else 'KHÔNG'}. Tham số ở `model/exports/export_{a.run}/qparams.npz`.")


def show(a):
    import cv2
    model, ck = load_finder(a.run)
    d = load_multi(a.split)
    maps = predict_maps(model, d["images"], ck["color"])
    rng = np.random.default_rng(1)
    tiles = []
    for i in rng.choice(len(d["images"]), min(16, len(d["images"])), replace=False):
        im = cv2.resize(d["images"][i], (288, 288), interpolation=cv2.INTER_NEAREST).copy()
        k = 288 / SIZE
        for cx, cy, w, h, c in boxes_of(d, i):
            cv2.rectangle(im, (int((cx - w / 2) * k), int((cy - h / 2) * k)), (int((cx + w / 2) * k), int((cy + h / 2) * k)),
                          (0, 255, 0), 1)
        for cx, cy, side in detect(maps[i]):
            cv2.circle(im, (int(cx * k), int(cy * k)), 6, (255, 0, 0), -1)
            cv2.rectangle(im, (int((cx - side / 2) * k), int((cy - side / 2) * k)),
                          (int((cx + side / 2) * k), int((cy + side / 2) * k)), (255, 0, 0), 1)
        tiles.append(im)
    rows = [np.concatenate(tiles[r:r + 4], 1) for r in range(0, len(tiles) - len(tiles) % 4, 4)]
    out = config.OUT_DIR / f"finder_{a.run}_{a.split}.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(np.concatenate(rows, 0), cv2.COLOR_RGB2BGR))
    print(f"Xanh lá: khung bao thật; đỏ: tâm và ô cắt dự đoán -> {out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["train", "eval", "quantize", "show"])
    ap.add_argument("--run", default=None)
    ap.add_argument("--color", action="store_true")
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--lr", type=float, default=3e-3)
    ap.add_argument("--tag", default="")
    ap.add_argument("--seed", type=int, default=config.SEED)
    ap.add_argument("--split", default="val", choices=["val", "test"])
    a = ap.parse_args()
    if a.cmd != "train" and not a.run:
        a.run = run_name(a.color, a.tag)
    {"train": train, "eval": evaluate, "quantize": quantize, "show": show}[a.cmd](a)


if __name__ == "__main__":
    main()
