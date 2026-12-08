"""Đọc dữ liệu Class 2, chia train/val/test theo nhóm ảnh, tăng cường dữ liệu và tạo nhãn lưới.

Chạy riêng file này để xem thống kê dữ liệu (số ảnh, số xe mỗi lớp, kích thước xe, tỉ lệ trùng ô):
    python model/data.py                       # mọi nguồn có trong data/class2/
    python model/data.py --sources coco --img 128

Vì sao chia theo NHÓM chứ không theo từng ảnh: các khung liên tiếp của cùng một video gần như giống nhau.
Nếu chia ngẫu nhiên từng ảnh, khung gần giống nhau rơi vào cả train lẫn test và kết quả test bị đẹp giả
(bài học từ kiểm tra rò rỉ CINIC ở Class 1).
"""

import argparse
import zlib

import numpy as np
import torch

import config
import labels


# ---- Đọc và chia dữ liệu -----------------------------------------------------------------------
def available_sources():
    return sorted(p.stem for p in config.DATA_DIR.glob("*.npz"))


def load_sources(names=None):
    """Gộp các nguồn thành một bộ. Trả về dict images, objs (list mảng (k,5) mỗi ảnh), view, group, source."""
    names = names or available_sources()
    if not names:
        raise FileNotFoundError(f"Chưa có file .npz nào trong {config.DATA_DIR}. "
                                "Chạy một trong: prepare_coco.py, prepare_boxes.py, make_synthetic.py")
    imgs, objs, views, groups, srcs = [], [], [], [], []
    for name in names:
        d = np.load(config.DATA_DIR / f"{name}.npz")
        n = len(d["images"])
        o = d["objects"]
        idx = o[:, 0].astype(np.int64)
        per = [o[idx == i, 1:6] for i in range(n)]
        imgs.append(d["images"])
        objs += per
        views.append(d["view"])
        groups += [f"{name}:{g}" for g in d["group"]]
        srcs += [name] * n
    return {"images": np.concatenate(imgs), "objs": objs, "view": np.concatenate(views),
            "group": np.array(groups), "source": np.array(srcs)}


def split_of(group, seed=config.SEED):
    """Gán nhóm ảnh vào train / val / test bằng hàm băm (ổn định: thêm dữ liệu mới không xáo trộn nhóm cũ)."""
    u = (zlib.crc32(f"{seed}:{group}".encode()) % 10_000) / 10_000
    if u < config.TEST_FRACTION:
        return "test"
    if u < config.TEST_FRACTION + config.VAL_FRACTION:
        return "val"
    return "train"


TEST_ONLY_PREFIX = "test_"     # nguồn có tên bắt đầu bằng test_ chỉ dùng để chấm, không bao giờ để huấn luyện


def split(ds):
    """Trả về dict 'train'/'val'/'test' -> mảng chỉ số ảnh.
    Ảnh của nguồn tên bắt đầu bằng "test_" (ví dụ test_cauvuot, tập test giống cảnh demo) luôn vào 'test'."""
    tags = np.array(["test" if str(s).startswith(TEST_ONLY_PREFIX) else split_of(g)
                     for g, s in zip(ds["group"], ds["source"])])
    return {k: np.flatnonzero(tags == k) for k in ("train", "val", "test")}


# ---- Biến đổi một ảnh --------------------------------------------------------------------------
def crop_resize(img, objs, x0, y0, c, size):
    """Cắt ô vuông (x0, y0, cạnh c) từ ảnh lưu, thu về size x size; biến đổi tâm và kích thước xe theo."""
    from PIL import Image
    pil = Image.fromarray(img).resize((size, size), Image.BILINEAR,
                                      box=(float(x0), float(y0), float(x0 + c), float(y0 + c)))
    k = size / c
    o = objs.copy()
    o[:, 0] = (o[:, 0] - x0) * k
    o[:, 1] = (o[:, 1] - y0) * k
    o[:, 2:4] *= k
    keep = (o[:, 0] >= 0) & (o[:, 0] < size) & (o[:, 1] >= 0) & (o[:, 1] < size)
    return np.asarray(pil, dtype=np.uint8), o[keep]


def augment(img, objs, size, rng):
    """Tăng cường dữ liệu. Mọi phép biến đổi hình học đều biến đổi cả tâm xe, nếu không nhãn sẽ lệch khỏi xe.
    - Cắt ngẫu nhiên một ô vuông 75–100% cạnh ảnh lưu rồi thu về size (đổi tỉ lệ + dịch).
    - Lật ngang (không lật dọc: cảnh ngang tầm mắt lộn ngược không xảy ra ngoài đời).
    - Đổi độ sáng, độ tương phản; thêm nhiễu Gauss nhỏ."""
    s = img.shape[0]
    c = rng.uniform(0.75, 1.0) * s
    x0, y0 = rng.uniform(0, s - c), rng.uniform(0, s - c)
    out, o = crop_resize(img, objs, x0, y0, c, size)
    if rng.random() < 0.5:
        out = out[:, ::-1]
        o[:, 0] = size - o[:, 0]
    x = out.astype(np.float32)
    x = (x - x.mean()) * rng.uniform(0.7, 1.3) + x.mean() + rng.uniform(-25, 25)
    x += rng.normal(0, rng.uniform(0, 4), x.shape)
    return np.clip(np.round(x), 0, 255).astype(np.uint8), o


def plain(img, objs, size):
    """Không tăng cường (val/test): lấy cả ảnh lưu, thu về size."""
    return crop_resize(img, objs, 0, 0, img.shape[0], size)


def to_tensor(img_u8, gray):
    """uint8 (S,S,3) -> tensor float (C,S,S) = pixel/256 (cùng thang với golden model: f = 8 bit phần lẻ)."""
    from preprocess import to_gray
    x = to_gray(img_u8)[None] if gray else img_u8.transpose(2, 0, 1)
    return torch.from_numpy(np.ascontiguousarray(x)).float() / 256.0


class GridDataset(torch.utils.data.Dataset):
    """Mỗi phần tử: (ảnh tensor (C,S,S), nhãn lưới (G,G) int64, chỉ số ảnh)."""

    def __init__(self, ds, idx, size=config.IMG_SIZE, gray=config.GRAYSCALE, train=False, seed=config.SEED):
        self.ds, self.idx, self.size, self.gray, self.train = ds, np.asarray(idx), size, gray, train
        self.rng = np.random.default_rng(seed)

    def __len__(self):
        return len(self.idx)

    def item(self, i):
        """Ảnh uint8 đã biến đổi + danh sách xe (k,5) theo điểm ảnh của ảnh vào mạng."""
        j = self.idx[i]
        img, objs = self.ds["images"][j], self.ds["objs"][j]
        if self.train:
            return augment(img, objs, self.size, self.rng)
        return plain(img, objs, self.size)

    def __getitem__(self, i):
        img, objs = self.item(i)
        grid, _, _ = labels.centers_to_grid(objs, self.size)
        return to_tensor(img, self.gray), torch.from_numpy(grid), int(self.idx[i])


# ---- Thống kê ----------------------------------------------------------------------------------
def stats(ds, idx, size):
    n_img = len(idx)
    cls_count = np.zeros(config.NUM_CLASSES, dtype=np.int64)
    n_valid = n_collide = n_small = 0
    sizes = []
    for j in idx:
        _, o = plain(ds["images"][j], ds["objs"][j], size)
        for c in o[:, 4].astype(int):
            cls_count[c] += 1
        sizes += list(np.maximum(o[:, 2], o[:, 3]))
        _, v, col = labels.centers_to_grid(o, size)
        n_valid += v
        n_collide += col
        n_small += int((np.maximum(o[:, 2], o[:, 3]) < config.MIN_OBJ_PX).sum())
    return n_img, cls_count, n_valid, n_collide, n_small, np.array(sizes)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources", default=None, help="danh sách nguồn, cách nhau dấu phẩy (mặc định: tất cả)")
    ap.add_argument("--img", type=int, default=config.IMG_SIZE, help="cạnh ảnh vào mạng (96 hoặc 128)")
    args = ap.parse_args()
    ds = load_sources(args.sources.split(",") if args.sources else None)
    parts = split(ds)
    print(f"Ảnh vào mạng {args.img}x{args.img}, lưới {args.img // config.STRIDE}x{args.img // config.STRIDE}")
    for name, idx in parts.items():
        n_img, cc, nv, ncol, nsm, sz = stats(ds, idx, args.img)
        tot = int(cc.sum())
        print(f"\n[{name}] {n_img} ảnh, {tot} xe "
              + ", ".join(f"{config.CLASS_VI[c]} {cc[c]}" for c in range(1, config.NUM_CLASSES)))
        if tot:
            print(f"  cạnh lớn nhất của xe (điểm ảnh): trung vị {np.median(sz):.1f}, "
                  f"10% nhỏ nhất < {np.percentile(sz, 10):.1f}, 10% lớn nhất > {np.percentile(sz, 90):.1f}")
            print(f"  xe quá nhỏ (< {config.MIN_OBJ_PX} px, bị bỏ qua): {nsm} ({nsm / tot:.1%})")
            print(f"  xe bị trùng ô với xe khác: {ncol} ({ncol / max(nv + ncol, 1):.1%} số xe đủ lớn)")
        for v, vn in config.VIEW_VI.items():
            k = int((ds["view"][idx] == v).sum())
            if k:
                print(f"  góc {vn}: {k} ảnh")


if __name__ == "__main__":
    main()
