"""Chuyển các bộ ảnh tiền Việt CÔNG KHAI (tải từ GitHub, mục 1.1 của docs/quan_ly/VIEC_CUA_BAN.md) thành file .npz của đề tài.

Chạy (trong class2_money/):
    python model/du_lieu/prepare_public.py                    # cả 4 bộ, test = hoang1910
    python model/du_lieu/prepare_public.py --only anh10010    # một bộ
    python model/du_lieu/prepare_public.py --preview          # chỉ ghi ảnh xem thử figures/so_do/public_mau.jpg

Đầu vào: data/class2_money/raw_public/<bộ>/ (tải bằng lệnh `tai` ở mục 1.1):
    anh10010     DATASET/VND_Banknotes_SouthSandwhich_handmade/<mệnh giá>/*.png   khung webcam, người giơ tờ tiền
    trongdat102  data/<00000|10000|20000|50000>/*                                 khung webcam; 00000 = KHÔNG có tiền (nền)
    monhauvd     Vietnamese Currency.v1i.yolov8/{train,valid,test}/               Roboflow (CC BY 4.0), khung bao từng tờ,
                                                                                  nhiều ảnh nhiều tờ trên bàn
    hoang1910    Money-Detection-1/{train,valid,test}/                            Roboflow (CC BY 4.0), giơ một tờ bằng tay

Đầu ra: data/class2_money/pub_<bộ>.npz, cùng định dạng với prepare_single.py (xem data.py):
    images (N,96,96,3) uint8 · label · note · session · video · frame · cond · split

Cách cắt ảnh:
  - Bộ webcam: cắt ô vuông GIỮA khung rồi thu về 96x96 – đúng như Pi làm với khung camera (preprocess.to_store).
  - Bộ Roboflow: mỗi khung bao một tờ -> ô vuông quanh tờ (cạnh = 1,15 × cạnh dài của khung bao), thu về 96x96.
    Ảnh "nền": ô vuông ngẫu nhiên không đè lên tờ nào (tay, bàn, tường thật trong ảnh).

Cách chia tập (quan trọng, xem docs/thiet_ke/DU_LIEU.md mục 4): các bộ công khai không có mã tờ, mã buổi quay; nhiều ảnh là các
khung liền nhau của cùng một video hoặc các bản tăng cường của cùng một ảnh gốc. Chia ngẫu nhiên từng ảnh sẽ cho
điểm ảo. Vì vậy:
  1. Gom thành NHÓM:
     - bộ webcam: mỗi lớp xếp theo số thứ tự tên file (= thứ tự khung video), cắt thành khối BLOCK khung liền nhau;
       mỗi khối là một nhóm (giống một đoạn video). Khung nằm sát ranh giới với khối thuộc tập khác (BUFFER khung)
       bị BỎ, vì khung ngay trước và ngay sau ranh giới gần như giống hệt nhau.
     - bộ Roboflow: các ảnh cùng tên gốc (phần trước ".rf.", là các bản tăng cường của cùng một ảnh) cùng nhóm; thêm
       các ảnh gần như trùng hẳn (mã băm dHash 64 bit lệch ≤ HASH_NEAR bit).
     (Thử gom theo mã băm cho cả bộ webcam thì hỏng: nền và người giống nhau nên cả lớp dính thành một nhóm.)
     - ảnh train/val nào lệch ≤ TEST_DUP bit so với một ảnh của bộ TEST (khác bộ) thì bỏ: các bộ Roboflow hay chép lại
       ảnh của nhau (12/12: monhauvd có 2 ảnh trùng với hoang1910).
  2. Chia THEO NHÓM, khoảng 80% train / 20% val: bộ Roboflow băm mã nhóm (lặp lại được); bộ webcam lấy khối thứ 3
     trong mỗi 5 khối liên tiếp của từng lớp (lớp nào cũng có val).
  3. Bộ hoang1910 để riêng làm tập TEST (khác người quay, khác máy, khác phòng): mô hình chưa bao giờ thấy bộ này.
     Đây là phép thử "đem ra ngoài đời" trung thực nhất mà dữ liệu công khai cho phép.
Mỗi nhóm là một "video" (cột video); cột frame là thứ tự trong nhóm, nên evaluate.py mô phỏng bỏ phiếu được trên các
nhóm là chuỗi khung webcam thật (anh10010, trongdat102).

Giấy phép: hai bộ Roboflow ghi CC BY 4.0 (ghi nguồn khi dùng). Hai bộ anh10010, trongdat102 không ghi giấy phép:
chỉ dùng để thí nghiệm nội bộ, KHÔNG phân phối lại ảnh (dữ liệu không bao giờ commit lên GitHub).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import re
import zlib
from pathlib import Path

import cv2
import numpy as np

import config
import preprocess

RAW = config.DATA_DIR / "raw_public"
CROP_MARGIN = 1.15          # cạnh ô cắt = 1,15 × cạnh dài khung bao
VAL_SHARE = 0.2
HASH_NEAR = 4               # bộ Roboflow: hai ảnh lệch <= 4/64 bit -> coi là cùng một ảnh
TEST_DUP = 4                # ảnh train/val lệch <= 4/64 bit so với một ảnh TEST thì bỏ (chống rò rỉ giữa các bộ)
BLOCK = 60                  # bộ webcam: số khung liền nhau mỗi nhóm
BUFFER = 8                  # bộ webcam: bỏ chừng này khung ở mỗi bên ranh giới giữa hai khối khác tập

# Tên lớp trong data.yaml của 2 bộ Roboflow đầu (cùng thứ tự). Bộ khác: đọc từ data.yaml của chính bộ đó (rf_names).
RF_NAMES = ["1000", "10000", "100000", "2000", "20000", "200000", "5000", "50000", "500000"]


def rf_names(root):
    """Danh sách tên lớp theo chỉ số trong data.yaml (dạng `names: [...]` hoặc danh sách gạch đầu dòng)."""
    f = root / "data.yaml"
    if not f.exists():
        return RF_NAMES
    text = f.read_text(encoding="utf-8")
    m = re.search(r"names:\s*\[([^\]]*)\]", text)
    if m:
        return [t.strip().strip("'\"") for t in m.group(1).split(",") if t.strip()]
    m = re.search(r"names:\s*\n((?:\s*-.*\n?)+)", text)
    if m:
        return [ln.split("-", 1)[1].strip().strip("'\"") for ln in m.group(1).splitlines() if ln.strip().startswith("-")]
    return RF_NAMES


def denom_class(name):
    """Tên lớp của bộ nguồn ('010000', '10k', '10000') -> chỉ số lớp của mình, hoặc None nếu không phải mệnh giá."""
    t = str(name).strip().lower().replace(".", "").replace(",", "")
    if t.endswith("k") and t[:-1].isdigit():
        t = str(int(t[:-1]) * 1000)
    t = t.lstrip("0")
    return config.class_of(t) if t in config.CLASSES[1:] else None

SOURCES = {
    #  tên         kiểu        thư mục con                                             tập mặc định  điều kiện
    "anh10010":    ("folder", "DATASET/VND_Banknotes_SouthSandwhich_handmade",          "trainval", "webcam"),
    "trongdat102": ("folder", "data",                                                   "trainval", "webcam"),
    "monhauvd":    ("yolo",   "Vietnamese Currency.v1i.yolov8",                         "trainval", "ban"),
    "hoang1910":   ("yolo",   "Money-Detection-1",                                      "test",     "cam_tay"),
    # Roboflow BlindTrix "Money_VN_Regconization 2" (CC BY 4.0), tải bằng tay ở mục 1.3 (zip YOLOv8 giải nén vào blindtrix/)
    "blindtrix":   ("yolo",   ".",                                                      "trainval", "cam_tay2"),
}


# ---- Đọc ảnh, cắt ô vuông -----------------------------------------------------------------------
def read_rgb(path):
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)
    return None if im is None else cv2.cvtColor(im, cv2.COLOR_BGR2RGB)


def crop_square(img, cx, cy, side):
    """Ô vuông tâm (cx, cy), cạnh side (điểm ảnh); phần ra ngoài ảnh được lấp bằng phản chiếu mép ảnh."""
    side = max(8, int(round(side)))
    x0, y0 = int(round(cx - side / 2)), int(round(cy - side / 2))
    h, w = img.shape[:2]
    pad = max(0, -x0, -y0, x0 + side - w, y0 + side - h)
    if pad:
        img = cv2.copyMakeBorder(img, pad, pad, pad, pad, cv2.BORDER_REFLECT_101)
        x0, y0 = x0 + pad, y0 + pad
    return np.ascontiguousarray(img[y0:y0 + side, x0:x0 + side])


def to96(sq):
    """Thu về 96x96 bằng đúng hàm Pi dùng (preprocess.resize, Pillow bilinear)."""
    return preprocess.resize(sq, config.STORE_SIZE)


def dhash(img):
    """Mã băm 64 bit: so sánh độ sáng các điểm kề nhau trên ảnh xám 9x8."""
    g = cv2.resize(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY), (9, 8), interpolation=cv2.INTER_AREA)
    bits = (g[:, 1:] > g[:, :-1]).ravel()
    return int(np.packbits(bits).view(">u8")[0])


def natural_key(name):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", name)]


# ---- Chống rò rỉ giữa các bộ: ảnh của bộ test không được xuất hiện trong train/val của bộ khác ------------------
_TEST_HASHES = None


def test_hashes():
    """Mã băm mọi ảnh gốc của các bộ test (lưu đệm vào raw_public/_test_hashes.npy)."""
    global _TEST_HASHES
    if _TEST_HASHES is None:
        cache = RAW / "_test_hashes.npy"
        if cache.exists():
            _TEST_HASHES = np.load(cache)
        else:
            hs = []
            for name, (kind, sub, default_split, _) in SOURCES.items():
                root = RAW / name / sub
                if default_split != "test" or not root.exists():
                    continue
                files = [it["path"] for it in load_yolo(root)] if kind == "yolo" else [it["path"] for it in load_folder(root)]
                for f in files:
                    im = read_rgb(f)
                    if im is not None:
                        hs.append(dhash(im))
            _TEST_HASHES = np.array(hs, dtype=np.uint64)
            if len(_TEST_HASHES):
                np.save(cache, _TEST_HASHES)
    return _TEST_HASHES


def same_as_test(h):
    t = test_hashes()
    return len(t) > 0 and int(popcount64(np.bitwise_xor(t, np.uint64(h))).min()) <= TEST_DUP


# ---- Gom nhóm gần trùng (union-find) -----------------------------------------------------------
class DSU:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, a):
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def union(self, a, b):
        self.p[self.find(a)] = self.find(b)


def popcount64(x):
    x = x - ((x >> 1) & 0x5555555555555555)
    x = (x & 0x3333333333333333) + ((x >> 2) & 0x3333333333333333)
    x = (x + (x >> 4)) & 0x0F0F0F0F0F0F0F0F
    return (x * 0x0101010101010101) >> 56


def group_items(hashes, keys):
    """Bộ Roboflow. hashes: mã băm từng ảnh gốc; keys: tên ảnh gốc. Trả về mã nhóm (số nguyên) cho từng ảnh gốc."""
    n = len(hashes)
    d = DSU(n)
    h = np.array(hashes, dtype=np.uint64)
    for i in range(n):                                   # so mỗi ảnh với mọi ảnh sau nó (vài nghìn ảnh: đủ nhanh)
        x = np.bitwise_xor(h[i + 1:], h[i])
        dist = popcount64(x.astype(np.uint64)).astype(np.int64)
        for j in np.nonzero(dist <= HASH_NEAR)[0]:
            d.union(i, i + 1 + int(j))
    first = {}
    for i, k in enumerate(keys):
        if k is not None:
            if k in first:
                d.union(i, first[k])
            else:
                first[k] = i
    roots = [d.find(i) for i in range(n)]
    remap = {r: g for g, r in enumerate(dict.fromkeys(roots))}
    return [remap[r] for r in roots]


def split_of(source, group, default):
    if default == "test":
        return "test"
    u = zlib.crc32(f"{source}/{group}".encode()) / 2 ** 32
    return "val" if u < VAL_SHARE else "train"


# ---- Từng kiểu bộ dữ liệu ----------------------------------------------------------------------
def load_folder(root):
    """Bộ thư mục theo mệnh giá. Trả về list ảnh gốc: dict path, label, order (thứ tự trong lớp)."""
    items = []
    for d in sorted(p for p in root.iterdir() if p.is_dir()):
        name = d.name.lstrip("0") or "0"
        if name == "0":
            label = config.BG
        elif name in config.CLASSES:
            label = config.class_of(name)
        else:
            print(f"  bỏ thư mục {d.name} (không phải mệnh giá)")
            continue
        files = sorted((f for f in d.iterdir() if f.suffix.lower() in (".png", ".jpg", ".jpeg")),
                       key=lambda f: natural_key(f.name))
        items += [{"path": f, "label": label, "order": k, "folder": d.name} for k, f in enumerate(files)]
    return items


def read_yolo_boxes(txt, w, h):
    """Một dòng: lớp + 4 số (khung bao) hoặc lớp + nhiều cặp x y (đa giác). Trả về list (lớp, x0, y0, x1, y1) điểm ảnh."""
    boxes = []
    for line in txt.read_text().splitlines():
        t = line.split()
        if len(t) < 5:
            continue
        c, v = int(t[0]), np.array(t[1:], dtype=np.float64)
        if len(v) == 4:
            cx, cy, bw, bh = v
            x0, y0, x1, y1 = cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2
        else:
            xs, ys = v[0::2], v[1::2]
            x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max()
        boxes.append((c, x0 * w, y0 * h, x1 * w, y1 * h))
    return boxes


def load_yolo(root):
    items = []
    for sub in ("train", "valid", "test"):
        for f in sorted((root / sub / "images").glob("*")):
            stem = f.name.split(".rf.")[0]
            items.append({"path": f, "label_file": root / sub / "labels" / (f.stem + ".txt"), "key": stem})
    return items


def bg_square(rng, w, h, boxes, tries=30):
    """Ô vuông ngẫu nhiên không đè lên tờ nào (phần đè ≤ 5% diện tích ô). None nếu không tìm được."""
    for _ in range(tries):
        side = rng.uniform(0.3, 0.6) * min(w, h)
        x0, y0 = rng.uniform(0, w - side), rng.uniform(0, h - side)
        ok = True
        for _, bx0, by0, bx1, by1 in boxes:
            ix = max(0.0, min(x0 + side, bx1) - max(x0, bx0))
            iy = max(0.0, min(y0 + side, by1) - max(y0, by0))
            if ix * iy > 0.05 * side * side:
                ok = False
                break
        if ok:
            return x0 + side / 2, y0 + side / 2, side
    return None


# ---- Chuyển một bộ -----------------------------------------------------------------------------
def convert(name, preview=False):
    kind, sub, default_split, cond = SOURCES[name]
    root = RAW / name / sub
    if not root.exists():
        print(f"[{name}] chưa có {root} – bỏ qua (xem mục 1.1 của docs/quan_ly/VIEC_CUA_BAN.md)")
        return None
    rng = np.random.default_rng(config.SEED)
    out = {k: [] for k in ("images", "label", "group_of_src", "frame", "cond")}
    src_hash, src_key = [], []
    n_dup = 0                                          # ảnh bỏ vì trùng ảnh của bộ test
    if kind == "folder":
        items = load_folder(root)
        by_folder = {}
        for it in items:
            by_folder.setdefault(it["folder"], []).append(it)
        keep_groups, keep_split = [], []
        for folder, its in by_folder.items():
            n_blk = (len(its) + BLOCK - 1) // BLOCK
            # mỗi lớp: cứ 5 khối liên tiếp thì khối thứ 3 vào val (lớp nào cũng có val, và val rải đều theo thời gian)
            blk_split = ["test" if default_split == "test" else ("val" if b % 5 == 2 else "train") for b in range(n_blk)]
            for it in its:
                b, pos = divmod(it["order"], BLOCK)
                near_prev = pos < BUFFER and b > 0 and blk_split[b - 1] != blk_split[b]
                near_next = pos >= BLOCK - BUFFER and b + 1 < n_blk and blk_split[b + 1] != blk_split[b]
                if near_prev or near_next:
                    continue                                    # vùng đệm giữa hai tập: bỏ
                img = read_rgb(it["path"])
                if img is None:
                    continue
                if default_split != "test" and same_as_test(dhash(img)):
                    n_dup += 1
                    continue
                out["images"].append(to96(preprocess.crop_center_square(img)[0]))
                out["label"].append(it["label"])
                out["group_of_src"].append(len(keep_groups))
                keep_groups.append(f"{folder}_{b}")
                keep_split.append(blk_split[b])
                out["frame"].append(it["order"])
                out["cond"].append("nen" if it["label"] == config.BG else cond)
    else:
        items = load_yolo(root)
        names = rf_names(root)
        print(f"[{name}] lớp trong data.yaml: {names}")
        for it in items:
            img = read_rgb(it["path"])
            if img is None or not it["label_file"].exists():
                continue
            hsh = dhash(img)
            if default_split != "test" and same_as_test(hsh):
                n_dup += 1
                continue
            h, w = img.shape[:2]
            boxes = read_yolo_boxes(it["label_file"], w, h)
            k = len(src_hash)
            src_hash.append(hsh)
            src_key.append(it["key"])
            for c, x0, y0, x1, y1 in boxes:
                k_cls = denom_class(names[c]) if c < len(names) else None
                if k_cls is None or min(x1 - x0, y1 - y0) < 12:
                    continue
                side = CROP_MARGIN * max(x1 - x0, y1 - y0)
                out["images"].append(to96(crop_square(img, (x0 + x1) / 2, (y0 + y1) / 2, side)))
                out["label"].append(k_cls)
                out["group_of_src"].append(k)
                out["frame"].append(0)
                out["cond"].append(cond if len(boxes) == 1 else f"{cond}_nhieu_to")
            sq = bg_square(rng, w, h, boxes)
            if sq is not None:
                out["images"].append(to96(crop_square(img, *sq)))
                out["label"].append(config.BG)
                out["group_of_src"].append(k)
                out["frame"].append(0)
                out["cond"].append("nen")
    if not out["images"]:
        print(f"[{name}] không đọc được ảnh nào")
        return None
    if kind == "folder":
        names_g = list(dict.fromkeys(keep_groups))
        groups = [names_g.index(x) for x in keep_groups]
        split = np.array(keep_split)
        n_src = len(keep_groups)
    else:
        groups = group_items(src_hash, src_key)
        n_src = len(src_hash)
    g = np.array([groups[k] for k in out["group_of_src"]])
    if kind != "folder":
        split = np.array([split_of(name, int(gi), default_split) for gi in g])
    # Trong mỗi nhóm, nhãn có thể khác nhau (ảnh nhiều tờ, ảnh nền cắt từ cùng ảnh): "video" = nhóm + nhãn,
    # để mỗi chuỗi bỏ phiếu chỉ có một nhãn. Tập (split) vẫn tính theo nhóm nên không rò rỉ.
    label = np.array(out["label"])
    video = np.array([f"{name}_g{gi:05d}_c{li}" for gi, li in zip(g, label)])
    note = np.array([f"{name}_g{gi:05d}" for gi in g])
    frame = np.array(out["frame"])
    for v in np.unique(video):                       # thứ tự khung trong mỗi chuỗi: 0, 1, 2, ...
        m = np.nonzero(video == v)[0]
        frame[m[np.argsort(frame[m], kind="stable")]] = np.arange(len(m))
    ds = {"images": np.stack(out["images"]).astype(np.uint8), "label": label.astype(np.int64), "note": note,
          "session": np.full(len(label), name), "video": video, "frame": frame.astype(np.int64),
          "cond": np.array(out["cond"]), "split": split}
    if preview:
        return ds
    path = config.DATA_DIR / f"pub_{name}.npz"
    np.savez(path, **ds)
    n_grp = len(set(groups))
    if n_dup:
        print(f"[{name}] bỏ {n_dup} ảnh gốc trùng (gần như hẳn) với ảnh của bộ test")
    print(f"[{name}] {n_src} ảnh gốc -> {n_grp} nhóm gần trùng -> {len(label)} ảnh 96x96 -> {path.name}")
    for s in ("train", "val", "test"):
        m = split == s
        if m.any():
            cnt = np.bincount(label[m], minlength=config.NUM_CLASSES)
            print(f"   {s:5s} {int(m.sum()):6d} ảnh: " + " ".join(f"{config.CLASS_VI[c]}={cnt[c]}" for c in range(config.NUM_CLASSES) if cnt[c]))
    return ds


def save_preview(dss):
    rng = np.random.default_rng(0)
    rows = []
    for name, ds in dss.items():
        for c in range(config.NUM_CLASSES):
            idx = np.nonzero(ds["label"] == c)[0]
            if len(idx) == 0:
                continue
            pick = rng.choice(idx, min(10, len(idx)), replace=False)
            row = np.concatenate([ds["images"][j] for j in pick], axis=1)
            row = np.pad(row, ((0, 0), (0, 960 - row.shape[1]), (0, 0)), constant_values=255)
            cv2.putText(row, f"{name} {config.CLASS_VI[c]}", (2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)
            rows.append(row)
    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    out = config.FIG_DIR / "public_mau.jpg"
    cv2.imwrite(str(out), cv2.cvtColor(np.concatenate(rows, axis=0), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 80])
    print(f"Ảnh xem thử: {out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None, help="tên bộ, cách nhau dấu phẩy: " + ",".join(SOURCES))
    ap.add_argument("--preview", action="store_true", help="không ghi .npz, chỉ ghi ảnh xem thử")
    a = ap.parse_args()
    names = a.only.split(",") if a.only else [n for n in SOURCES if (RAW / n).exists()]
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    dss = {}
    for n in names:
        if n not in SOURCES:
            raise SystemExit(f"Không biết bộ {n}; có: {', '.join(SOURCES)}")
        ds = convert(n, preview=a.preview)
        if ds is not None:
            dss[n] = ds
    if dss:
        save_preview(dss)
    print("\nTiếp theo: python model/chung/data.py   (thống kê, kiểm tra rò rỉ)")


if __name__ == "__main__":
    main()
