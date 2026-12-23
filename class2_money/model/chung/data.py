"""Đọc dữ liệu chế độ 1, chia train/val/test theo cột `split`, tăng cường dữ liệu, bốc cân bằng lớp.

Chạy riêng file này để xem thống kê (số khung mỗi lớp, mỗi tập, mỗi điều kiện; kiểm tra rò rỉ tờ/buổi):
    python model/chung/data.py                       # mọi nguồn trong data/class2_money/*.npz
    python model/chung/data.py --sources synthetic

Định dạng một nguồn .npz (do prepare_single.py hoặc make_synthetic.py ghi):
    images  (N, 96, 96, 3) uint8   khung đã cắt vuông và thu về STORE_SIZE
    label   (N,)  int              0 nền, 1..9 mệnh giá (config.CLASSES)
    note    (N,)  str              mã tờ, ví dụ "20000_t03"; video nền là "nen_x"
    session (N,)  str              mã buổi quay, ví dụ "b02"
    video   (N,)  str              tên video (không đuôi) – khung của một video luôn cùng một tập
    frame   (N,)  int              số thứ tự khung trong video (để mô phỏng bỏ phiếu theo thời gian)
    cond    (N,)  str              điều kiện ghi trong tên video (phang, gap, che, toi, choi, mo, ...)
    split   (N,)  str              train / val / test – đã chia THEO TỜ VÀ THEO BUỔI ở bước chuẩn bị

Vì sao không chia ngẫu nhiên từng khung: khung liên tiếp của một video gần như giống nhau, và cùng một tờ tiền
quay ở hai buổi vẫn là cùng một tờ. Chia ngẫu nhiên thì ảnh gần giống nhau rơi vào cả train lẫn test, điểm test
đẹp giả. Ở đây tập test chỉ gồm tờ và buổi quay mà mô hình chưa từng thấy.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse

import cv2
import numpy as np

try:                                   # PyTorch chỉ cần khi huấn luyện; xem thống kê thì không cần
    import torch
    _DatasetBase = torch.utils.data.Dataset
except ImportError:
    torch, _DatasetBase = None, object

import config
import preprocess

FIELDS = ("label", "note", "session", "video", "frame", "cond", "split")


# ---- Đọc và chia dữ liệu -----------------------------------------------------------------------
def available_sources():
    """Mọi file .npz trong data/class2_money/. Dữ liệu GIẢ (synthetic) chỉ được dùng khi chưa có nguồn nào khác,
    để không vô tình trộn tờ tiền vẽ bằng hình khối vào dữ liệu thật. Muốn dùng thì ghi rõ --sources synthetic."""
    names = sorted(p.stem for p in config.DATA_DIR.glob("*.npz"))
    real = [n for n in names if n != "synthetic"]
    return real or names


def load_sources(names=None):
    """Gộp các nguồn thành một dict mảng. Thêm cột 'source' để biết khung đến từ nguồn nào."""
    names = names or available_sources()
    if not names:
        raise FileNotFoundError(f"Chưa có file .npz nào trong {config.DATA_DIR}. "
                                "Chạy: python model/du_lieu/make_synthetic.py (dữ liệu giả) hoặc prepare_single.py")
    parts = {k: [] for k in ("images", "source") + FIELDS}
    for name in names:
        d = np.load(config.DATA_DIR / f"{name}.npz")
        for k in ("images",) + FIELDS:
            parts[k].append(d[k])
        parts["source"].append(np.full(len(d["label"]), name))
    ds = {k: np.concatenate(v) for k, v in parts.items()}
    ds["sources"] = list(names)
    return ds


def split(ds):
    """Trả về dict train/val/test -> mảng chỉ số khung."""
    return {s: np.where(ds["split"] == s)[0] for s in ("train", "val", "test")}


def check_leak(ds):
    """Một tờ tiền (trừ 'nen_x') hoặc một video không được xuất hiện ở hai tập. Trả về list lỗi."""
    errors = []
    for key in ("note", "video"):
        for v in np.unique(ds[key]):
            if key == "note" and v.startswith("nen"):
                continue
            sets = set(ds["split"][ds[key] == v])
            if len(sets) > 1:
                errors.append(f"{key} {v} nằm ở {sorted(sets)}")
    return errors


# ---- Tăng cường dữ liệu (chỉ khi huấn luyện) ---------------------------------------------------
def augment(img, rng, out_size):
    """Ảnh lưu 96x96x3 uint8 -> ảnh out_size x out_size uint8 sau tăng cường (xem HUAN_LUYEN_DANH_GIA.md mục 1).
    Không lật gương: camera thật không bao giờ thấy chữ ngược."""
    s = img.shape[0]
    # 1) Một phép biến đổi phối cảnh gộp: xoay bất kỳ, co giãn (cắt 55–100%), dịch, nghiêng nhẹ
    ang = rng.uniform(0, 2 * np.pi)
    scale = rng.uniform(0.55, 1.0)                     # tỉ lệ cạnh vùng cắt so với ảnh lưu
    c = s / 2 + rng.uniform(-0.12, 0.12, 2) * s
    half = scale * s / 2
    corners = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], np.float32) * half
    corners += rng.uniform(-0.10, 0.10, (4, 2)).astype(np.float32) * half       # nghiêng phối cảnh
    rot = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]], np.float32)
    src = (corners @ rot.T + c).astype(np.float32)
    big = 2 * out_size                                 # biến đổi ở 2x rồi thu về: ít răng cưa hơn
    dst = np.array([[0, 0], [big, 0], [big, big], [0, big]], np.float32)
    m = cv2.getPerspectiveTransform(src, dst)
    x = cv2.warpPerspective(img, m, (big, big), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    x = x.astype(np.float32)
    # 2) Ánh sáng: độ sáng, tương phản, gamma mạnh; lệch màu RẤT nhẹ (±3%) để không đổi mệnh giá
    x = x * rng.uniform(0.45, 1.4) + rng.uniform(-25, 25)
    mean = x.mean()
    x = (x - mean) * rng.uniform(0.7, 1.3) + mean
    x = 255 * (np.clip(x, 0, 255) / 255) ** rng.uniform(0.7, 1.4)
    if config.WB_JITTER > 0:                           # lệch cân bằng trắng: mỗi kênh nhân một hệ số riêng
        x *= np.exp(rng.uniform(-config.WB_JITTER, config.WB_JITTER, 3))
        lo, hi = config.SAT_JITTER                     # độ bão hòa: trộn với ảnh xám
        g = x.mean(axis=2, keepdims=True)
        x = g + (x - g) * rng.uniform(lo, hi)
    else:
        x *= rng.uniform(0.97, 1.03, 3)
    # 3) Vệt chói (tiền polymer phản sáng)
    if rng.random() < 0.25:
        yy, xx = np.mgrid[0:big, 0:big]
        gx, gy = rng.uniform(0, big, 2)
        rx, ry = rng.uniform(0.1, 0.3, 2) * big
        x += rng.uniform(80, 200) * np.exp(-(((xx - gx) / rx) ** 2 + ((yy - gy) / ry) ** 2))[..., None]
    # 4) Che một phần bằng khối màu da hoặc màu tối (ngón tay)
    if rng.random() < 0.3:
        col = rng.choice([np.array([200, 150, 120]), np.array([40, 35, 30])]) * rng.uniform(0.7, 1.2)
        cx_, cy_ = rng.uniform(0, big, 2)
        ax = (int(rng.uniform(0.1, 0.3) * big), int(rng.uniform(0.08, 0.2) * big))
        mask = np.zeros((big, big), np.uint8)
        cv2.ellipse(mask, (int(cx_), int(cy_)), ax, rng.uniform(0, 180), 0, 360, 1, -1)
        x[mask > 0] = col
    x = np.clip(x, 0, 255).astype(np.uint8)
    # 5) Mờ (tay rung), nhiễu, nén JPEG
    if rng.random() < 0.3:
        k = int(rng.integers(3, 8)) | 1
        if rng.random() < 0.5:
            x = cv2.GaussianBlur(x, (k, k), 0)
        else:
            kern = np.zeros((k, k), np.float32)
            kern[k // 2, :] = 1.0 / k
            m2 = cv2.getRotationMatrix2D((k / 2 - 0.5, k / 2 - 0.5), rng.uniform(0, 180), 1.0)
            x = cv2.filter2D(x, -1, cv2.warpAffine(kern, m2, (k, k)))
    if rng.random() < 0.5:
        x = np.clip(x.astype(np.float32) + rng.normal(0, rng.uniform(2, 10), x.shape), 0, 255).astype(np.uint8)
    if rng.random() < 0.3:
        ok, buf = cv2.imencode(".jpg", x, [cv2.IMWRITE_JPEG_QUALITY, int(rng.integers(30, 80))])
        x = cv2.imdecode(buf, cv2.IMREAD_UNCHANGED)
    return preprocess.resize(np.ascontiguousarray(x), out_size)


def to_tensor(img_u8, gray):
    """uint8 (S,S,3) -> tensor float32 (C,S,S) với x = pixel/256 (đúng quy ước số của phần cứng)."""
    if gray:
        g = preprocess.to_gray(img_u8) if img_u8.ndim == 3 else img_u8
        return torch.from_numpy(g.astype(np.float32) / 256.0)[None]
    return torch.from_numpy(img_u8.astype(np.float32).transpose(2, 0, 1) / 256.0)


def plain_batch(ds, idx, img_size, gray):
    """Ảnh KHÔNG tăng cường (đánh giá, lượng tử hóa): uint8 (N,S,S,3) hoặc (N,S,S) đúng như Pi gửi sang FPGA."""
    return np.stack([preprocess.to_net(ds["images"][j], img_size, gray) for j in idx])


class FrameDataset(_DatasetBase):
    def __init__(self, ds, idx, img_size, gray, train, seed=config.SEED):
        self.ds, self.idx, self.size, self.gray, self.train = ds, np.asarray(idx), img_size, gray, train
        self.rng = np.random.default_rng(seed)

    def __len__(self):
        return len(self.idx)

    def __getitem__(self, i):
        if self.train and torch is not None:            # chạy song song (num_workers > 0): mỗi worker, mỗi epoch một seed riêng
            info = torch.utils.data.get_worker_info()  # (info.seed đổi theo epoch, tính từ torch.manual_seed -> vẫn lặp lại được)
            if info is not None and getattr(self, "_seed", None) != info.seed:
                self._seed = info.seed
                self.rng = np.random.default_rng(info.seed)
        j = self.idx[i]
        img = self.ds["images"][j]
        img = augment(img, self.rng, self.size) if self.train else preprocess.resize(img, self.size)
        return to_tensor(img, self.gray), int(self.ds["label"][j])


def balanced_sampler(labels, seed, n=None):
    """Bốc mẫu sao cho mỗi batch có khoảng BG_SHARE là nền và 9 mệnh giá chia đều phần còn lại."""
    labels = np.asarray(labels)
    cnt = np.bincount(labels, minlength=config.NUM_CLASSES).astype(np.float64)
    share = np.full(config.NUM_CLASSES, (1 - config.BG_SHARE) / (config.NUM_CLASSES - 1))
    share[config.BG] = config.BG_SHARE
    w = share[labels] / np.maximum(cnt[labels], 1)
    return torch.utils.data.WeightedRandomSampler(torch.as_tensor(w, dtype=torch.double), num_samples=n or len(labels),
                                                  replacement=True, generator=torch.Generator().manual_seed(seed))


# ---- Thống kê ----------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources", default=None, help="các nguồn trong data/class2_money/, cách nhau dấu phẩy")
    ap.add_argument("--save-aug", action="store_true", help="ghi ảnh mẫu sau tăng cường vào figures/")
    a = ap.parse_args()
    ds = load_sources(a.sources.split(",") if a.sources else None)
    parts = split(ds)
    print(f"Nguồn: {ds['sources']}  –  tổng {len(ds['label'])} khung, {len(np.unique(ds['video']))} video")
    print("\nSố khung theo lớp và tập:")
    print(f"  {'lớp':>8s} " + " ".join(f"{s:>7s}" for s in parts) + "   số tờ (train/val/test)")
    for c in range(config.NUM_CLASSES):
        row = [int((ds["label"][idx] == c).sum()) for idx in parts.values()]
        notes = [len(np.unique(ds["note"][idx][ds["label"][idx] == c])) for idx in parts.values()]
        print(f"  {config.CLASS_VI[c]:>8s} " + " ".join(f"{v:7d}" for v in row) + f"   {notes}")
    print("\nSố khung theo điều kiện (cột cond):")
    for cnd in np.unique(ds["cond"]):
        print(f"  {cnd:10s} " + " ".join(f"{int((ds['cond'][idx] == cnd).sum()):7d}" for idx in parts.values()))
    print("\nBuổi quay của từng tập:", {s: sorted(map(str, set(ds['session'][idx]))) for s, idx in parts.items()})
    errs = check_leak(ds)
    print("Kiểm tra rò rỉ (một tờ / một video ở hai tập):", "KHÔNG CÓ" if not errs else "\n  " + "\n  ".join(errs))
    missing = [config.CLASS_VI[c] for c in range(config.NUM_CLASSES)
               if any((ds["label"][idx] == c).sum() == 0 for idx in parts.values())]
    if missing:
        print("CẢNH BÁO: các lớp thiếu ở ít nhất một tập:", missing)
    if a.save_aug:
        from PIL import Image
        rng = np.random.default_rng(0)
        j = parts["train"][rng.choice(len(parts["train"]), 8, replace=False)]
        tiles = [np.concatenate([preprocess.resize(ds["images"][k], 64)] +
                                [augment(ds["images"][k], rng, 64) for _ in range(5)], axis=1) for k in j]
        config.FIG_DIR.mkdir(parents=True, exist_ok=True)
        out = config.FIG_DIR / "tang_cuong_mau.png"
        Image.fromarray(np.concatenate(tiles, axis=0)).resize((6 * 128, 8 * 128), Image.NEAREST).save(out)
        print(f"Ảnh mẫu tăng cường (cột đầu là ảnh gốc): {out}")


if __name__ == "__main__":
    main()
