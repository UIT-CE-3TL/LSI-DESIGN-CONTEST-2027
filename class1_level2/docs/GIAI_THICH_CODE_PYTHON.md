# Giải thích code Python từ A đến Z

Tài liệu này đi qua **toàn bộ code Python của mô hình** trong repo, theo đúng thứ tự một ảnh đi từ dữ liệu thô đến file `.mem` cho phần cứng. Với mỗi file `.py`:

1. **File này làm gì** – vai trò trong quy trình, đầu vào, đầu ra, lệnh chạy.
2. **Code** – chép nguyên văn từ repo (nhánh `main`), cắt thành từng đoạn theo hàm.
3. **Phân tích** – từng đoạn làm gì, vì sao viết như vậy, liên quan gì tới phần cứng.

Code trong tài liệu được chép tự động từ commit `3e4be86`. Nếu sau này code đổi, số dòng có thể lệch nhưng ý vẫn đúng.

## Mục lục

| # | File | Vai trò |
|---|---|---|
| 0 | [`config.py`](#0-modelconfigpy) | Hằng số dùng chung: đường dẫn, 4 lớp, seed, siêu tham số, tên mô hình đi thi |
| 0 | [`report.py`](#0b-modelreportpy) | Tiện ích ghi một mục vào `model/results.md` |
| 1 | [`prepare_cifar4.py`](#1-modelprepare_cifar4py) | Tải CIFAR-10, tách 4 lớp |
| 2 | [`prepare_cinic4.py`](#2-modelprepare_cinic4py) | Lấy ảnh ImageNet của 4 lớp từ CINIC-10 |
| 3 | [`data.py`](#3-modeldatapy) | Nạp dữ liệu, chia train/val, tăng cường dữ liệu |
| 4 | [`net.py`](#4-modelnetpy) | Định nghĩa các kiến trúc, đếm tham số và MAC |
| 5 | [`train.py`](#5-modeltrainpy) | Huấn luyện (vòng lặp forward → loss → backward → step) |
| 6 | [`evaluate.py`](#6-modelevaluatepy) | Đánh giá mô hình số thực: accuracy, ma trận nhầm lẫn |
| 7 | [`quantize.py`](#7-modelquantizepy) | Gộp BN, chọn thang 2^-f, lượng tử hóa sang số nguyên |
| 8 | [`golden_int.py`](#8-modelgolden_intpy) | Suy luận chỉ bằng số nguyên (chuẩn để RTL so khớp từng bit) |
| 9 | [`export.py`](#9-modelexportpy) | Xuất trọng số `.mem` và vector kiểm thử |
| 10 | [`predict_image.py`](#10-modelpredict_imagepy) | Dự đoán một ảnh bất kỳ |
| 11 | [`anh_that.py`](#11-modelanh_thatpy) | Đo accuracy trên 108 ảnh thật |
| 12 | [`nhieu_seed.py`](#12-modelnhieu_seedpy) | Huấn luyện lại với seed khác, đo độ dao động |
| 13 | [`kiem_chung.py`](#13-modelkiem_chungpy) | Một lệnh chạy lại toàn bộ cho 5 mô hình chính |
| – | [Công cụ tài liệu](#14-công-cụ-trong-documentationtools) | `check_cinic_leak.py`, `verify_numbers.py`, `make_figures.py` |
| – | [Tổng kết](#15-tổng-kết-một-ảnh-đi-qua-toàn-bộ-code) | Một ảnh đi qua toàn bộ code, B3c được tạo ra bằng những lệnh nào |

## Bức tranh chung

```
prepare_cifar4.py ──► data/cifar4.npz ─┐
prepare_cinic4.py ──► data/cinic4_extra.npz ─┤
                                        ▼
                    data.py (DataLoader, augment)
                                        ▼
            net.py (kiến trúc) ──► train.py ──► model/checkpoints/<arch>.pt  (số thực)
                                        ▼
                    evaluate.py (accuracy số thực, ma trận nhầm lẫn)
                                        ▼
                    quantize.py ──► model/exports/export_<arch>/qparams.npz/.json  (số nguyên)
                                        ▼
                    golden_int.py (accuracy số nguyên = kết quả phần cứng sẽ cho)
                                        ▼
                    export.py ──► weights/*.mem, testvec/*.mem  (cho RTL)
```

`config.py` được mọi file import. `kiem_chung.py` gọi lần lượt các bước trên bằng một lệnh.

**Quy ước chạy:** mọi lệnh chạy từ thư mục gốc repo, ví dụ `python model/train.py`. Các file trong `model/` import lẫn nhau bằng tên trần (`import config`, `import net`) vì Python tự thêm thư mục chứa script đang chạy (`model/`) vào đường dẫn tìm module.

---

## 0. `model/config.py`

**Làm gì:** nơi duy nhất chứa các hằng số dùng chung. Muốn đổi seed, số epoch, đường dẫn hay tên mô hình đi thi thì chỉ sửa ở đây, mọi script khác tự nhận. File này không chạy riêng, chỉ được `import`.

`model/config.py` (dòng 1–14):

```python
"""Cấu hình chung cho toàn bộ mô hình (đường dẫn, lớp, siêu tham số).

Mọi script trong model/ import file này, nên muốn đổi gì chung thì sửa ở đây.
"""

from pathlib import Path

# ---- Đường dẫn -------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = REPO_ROOT / "data" / "cifar4.npz"          # tạo bởi prepare_cifar4.py
CKPT_DIR = REPO_ROOT / "model" / "checkpoints"          # trọng số float (không commit)
EXPORT_DIR = REPO_ROOT / "model" / "export"             # tham số số nguyên + file .mem (commit)
FIG_DIR = REPO_ROOT / "model" / "figures"               # hình cho báo cáo (commit)
RESULTS_FILE = REPO_ROOT / "model" / "results.md"       # bảng kết quả thí nghiệm
```

- `Path(__file__).resolve().parents[1]`: `__file__` là đường dẫn của chính `config.py` (`.../model/config.py`). `parents[0]` là `model/`, `parents[1]` là thư mục gốc repo. Nhờ vậy đường dẫn đúng dù chạy từ đâu, và dùng được cả trên Windows lẫn Linux (`pathlib` tự xử lý dấu `/` và `\`).
- Toán tử `/` của `Path` ghép đường dẫn: `REPO_ROOT / "data" / "cifar4.npz"`.
- `checkpoints/` chứa trọng số số thực, không commit lên GitHub vì nặng và có thể tạo lại. `export*/` chứa tham số số nguyên và file `.mem`, có commit vì RTL cần.

`model/config.py` (dòng 16–26):

```python
# ---- Bài toán ----------------------------------------------------------------
CLASSES = ["cat", "dog", "deer", "horse"]               # chỉ số 0, 1, 2, 3
IMG_SIZE = 32

# ---- Huấn luyện ----------------------------------------------------------------
SEED = 2027                 # hạt giống ngẫu nhiên (random seed) để kết quả lặp lại được
VAL_FRACTION = 0.1          # 10% ảnh train dùng làm validation
BATCH_SIZE = 64             # số ảnh mỗi lần cập nhật trọng số
EPOCHS = 30                 # số lần duyệt hết tập train
LR = 1e-3                   # tốc độ học (learning rate) ban đầu
WEIGHT_DECAY = 5e-4         # phạt trọng số lớn (L2 regularization)
```

- `CLASSES`: thứ tự này **là quy ước của cả dự án**: chỉ số 0 = cat, 1 = dog, 2 = deer, 3 = horse. Phần cứng xuất argmax là một số 0–3, Raspberry Pi tra bảng này để hiện tên lớp.
- `SEED = 2027`: hạt giống ngẫu nhiên. Cùng seed thì xáo dữ liệu, khởi tạo trọng số, augment đều giống nhau, nên chạy lại ra cùng kết quả.
- `VAL_FRACTION = 0.1`: lấy 10% ảnh train (2.000 ảnh) làm tập validation để chọn checkpoint, tập test chỉ dùng một lần ở cuối.
- `BATCH_SIZE`, `EPOCHS`, `LR`, `WEIGHT_DECAY`: siêu tham số của **công thức gốc** (`--recipe base`), dùng cho mô hình B học theo file hướng dẫn.

`model/config.py` (dòng 28–38):

```python
# ---- Mô hình mặc định của các script (dùng khi KHÔNG ghi --arch) ----------------------
# Giữ B_16_32_64 – mô hình học theo file hướng dẫn (công thức gốc, 30 epoch). Không đổi sang B3c vì
# `python model/train.py` không --arch sẽ huấn luyện sai công thức (B3c cần --recipe opt + CINIC + tinh chỉnh).
CHOSEN_ARCH = "B_16_32_64"

# ---- ★ MÔ HÌNH CHỌN ĐI THI (chốt 26/11/2026) --------------------------------------------
# Đưa xuống FPGA: tham số + file .mem ở model/exports/export_B3c_c4x4_128+cinic_ft/ ; conv1 dùng trọng số int16.
# Kết quả trên laptop nhóm: test số nguyên 87,06% ± 0,51 (3 seed), ảnh thật 91,7% (108 ảnh), 4,0 triệu MAC/ảnh.
# Huấn luyện lại: python model/kiem_chung.py B3c   (xem docs/KIEM_CHUNG.md)
CONTEST_ARCH = "B3c_c4x4_128+cinic_ft"
CONTEST_CONV1_BITS = 16
```

- `CHOSEN_ARCH`: mô hình mặc định khi chạy script **không** ghi `--arch`. Cố ý giữ là B, vì B3c cần công thức khác (xem chú thích trong code).
- `CONTEST_ARCH = "B3c_c4x4_128+cinic_ft"`: **mô hình đi thi**. Cách đọc tên: kiến trúc `B3c_c4x4_128` (thân B, thêm conv 128 kênh ở 4×4), phần sau dấu `+` là nhãn lượt huấn luyện: `cinic` = có dữ liệu CINIC, `ft` = đã tinh chỉnh (fine-tune) lại trên CIFAR.
- `CONTEST_CONV1_BITS = 16`: conv1 của B3c dùng trọng số int16 (lý do xem phần `quantize.py`).

`model/config.py` (dòng 40–50):

```python
# ---- Công thức huấn luyện opt (B3c, E, E2, E3d; ban đầu thử ở nhánh exp/opt-acc-90) -----------
# Chỉ dùng khi chạy  train.py --recipe opt ; công thức gốc ở trên không đổi.
OPT_EPOCHS = 100            # số epoch mặc định của công thức opt
OPT_BATCH_SIZE = 128
OPT_LR = 0.05               # SGD momentum (nesterov) – thường tốt hơn AdamW cho CNN trên CIFAR
OPT_MOMENTUM = 0.9
OPT_WEIGHT_DECAY = 5e-4
OPT_WARMUP_EPOCHS = 5       # tăng tuyến tính LR trong 5 epoch đầu, sau đó giảm theo cosine
OPT_LABEL_SMOOTHING = 0.1
OPT_CUTOUT = 12             # cạnh ô vuông bị xoá (Cutout) trên ảnh 32x32
OPT_JITTER = 0.2            # biên độ đổi độ sáng / độ tương phản ngẫu nhiên (±20%)
```

Siêu tham số của **công thức opt** (`--recipe opt`), dùng cho B3c, E, E2, E3d:
- SGD có momentum Nesterov, lr 0,05, batch 128.
- Warmup 5 epoch: lr tăng dần từ nhỏ lên 0,05 để những bước đầu (khi trọng số còn ngẫu nhiên) không làm mạng "nổ". Sau đó giảm theo hình cosine về 0.
- Label smoothing 0,1, Cutout 12×12, đổi sáng/tương phản ±20%: các kỹ thuật chống quá khớp, chỉ có tác dụng lúc huấn luyện.

`model/config.py` (dòng 52–58):

```python
# Kiến trúc gốc ghi kết quả vào model/exports/export/; kiến trúc mới ghi vào model/exports/export_<tên>/
# để không đè lên bộ .mem baseline.
BASELINE_ARCHS = ("A_8_16_32", "B_16_32_64", "C_32_64_128", "D_16_32_64_noBN")


def export_dir_for(arch):
    return EXPORT_DIR if arch in BASELINE_ARCHS else REPO_ROOT / "model" / f"export_{arch}"
```

- 4 kiến trúc gốc (A, B, C, D) ghi kết quả vào `model/exports/export/`. Mọi kiến trúc khác ghi vào thư mục riêng `model/exports/export_<tên>/` để không đè lên nhau. Vì vậy tham số của B3c nằm ở `model/exports/export_B3c_c4x4_128+cinic_ft/`.

---

## 0b. `model/report.py`

**Làm gì:** hàm tiện ích để thay (hoặc thêm) một mục `## <tiêu đề>` trong `model/results.md`. Các script như `quantize.py`, `anh_that.py`, `nhieu_seed.py` dùng nó để ghi kết quả mà không làm hỏng phần khác của file.

`model/report.py` (dòng 1–18):

```python
"""Tiện ích nhỏ: ghi/thay một mục (section) trong model/results.md."""

import config


def update_section(title, body):
    """Thay nội dung mục '## <title>' trong results.md (thêm mới nếu chưa có)."""
    f = config.RESULTS_FILE
    text = f.read_text() if f.exists() else "# Kết quả thí nghiệm\n"
    head = f"## {title}\n"
    if head in text:
        start = text.index(head)
        nxt = text.find("\n## ", start + len(head))
        end = len(text) if nxt == -1 else nxt + 1
        text = text[:start] + head + "\n" + body.strip() + "\n\n" + text[end:]
    else:
        text = text.rstrip() + "\n\n" + head + "\n" + body.strip() + "\n"
    f.write_text(text.rstrip() + "\n")
```

- Đọc toàn bộ `results.md` thành chuỗi (nếu chưa có file thì bắt đầu bằng tiêu đề `# Kết quả thí nghiệm`).
- Nếu đã có dòng `## <title>`: tìm vị trí bắt đầu (`start`) và vị trí mục `## ` kế tiếp (`nxt`), cắt bỏ phần ở giữa và chèn nội dung mới vào. Chạy lại script nhiều lần thì mục đó được **cập nhật**, không bị nhân bản.
- Nếu chưa có: nối mục mới vào cuối file.

---

## 1. `model/prepare_cifar4.py`

**Làm gì:** tải bộ CIFAR-10 (60.000 ảnh 32×32, 10 lớp), giữ lại 4 lớp của cuộc thi và đánh lại nhãn thành 0–3.

**Chạy:** `python model/prepare_cifar4.py` (một lần). **Đầu ra:** `data/cifar4.npz` với 20.000 ảnh train (5.000 mỗi lớp) và 4.000 ảnh test (1.000 mỗi lớp).

<details><summary>Phần đầu file <code>model/prepare_cifar4.py</code>: docstring và import (dòng 1–10), bấm để xem</summary>

```python
"""Tải CIFAR-10 và tách 4 lớp của cuộc thi: cat, dog, deer, horse.

Đầu ra: data/cifar4.npz gồm
    x_train (N, 32, 32, 3) uint8, y_train (N,) uint8
    x_test  (M, 32, 32, 3) uint8, y_test  (M,) uint8
Nhãn mới: 0 cat, 1 dog, 2 deer, 3 horse.

Chạy từ thư mục gốc repo:
    python model/prepare_cifar4.py
"""
```

</details>

`model/prepare_cifar4.py` (dòng 12–32):

```python
from pathlib import Path

import numpy as np
from torchvision.datasets import CIFAR10

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data"

CLASSES = ["cat", "dog", "deer", "horse"]


def extract(train: bool) -> tuple[np.ndarray, np.ndarray]:
    ds = CIFAR10(root=DATA_DIR, train=train, download=True)
    name_to_cifar = {name: i for i, name in enumerate(ds.classes)}
    cifar_ids = [name_to_cifar[name] for name in CLASSES]

    targets = np.asarray(ds.targets)
    mask = np.isin(targets, cifar_ids)
    remap = {cid: new for new, cid in enumerate(cifar_ids)}
    labels = np.array([remap[t] for t in targets[mask]], dtype=np.uint8)
    return ds.data[mask], labels
```

- `CIFAR10(root=..., train=train, download=True)`: hàm của torchvision, tự tải về nếu chưa có. `ds.data` là mảng NumPy `(N, 32, 32, 3)` kiểu `uint8` (giá trị pixel 0–255, thứ tự kênh R, G, B). `ds.targets` là danh sách nhãn 0–9 theo thứ tự lớp của CIFAR-10.
- `name_to_cifar`: tra tên lớp → chỉ số gốc trong CIFAR-10. Trong CIFAR-10: cat = 3, deer = 4, dog = 5, horse = 7.
- `np.isin(targets, cifar_ids)`: tạo mặt nạ (mask) True/False cho những ảnh thuộc 4 lớp cần lấy.
- `remap`: đổi nhãn gốc sang nhãn mới theo thứ tự trong `CLASSES` (3→0 cat, 5→1 dog, 4→2 deer, 7→3 horse). Nhờ vậy nhãn của dự án luôn là 0–3, khớp với 4 đầu ra của mạng.

`model/prepare_cifar4.py` (dòng 35–51):

```python
def main() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    x_train, y_train = extract(train=True)
    x_test, y_test = extract(train=False)

    out = DATA_DIR / "cifar4.npz"
    np.savez_compressed(out, x_train=x_train, y_train=y_train,
                        x_test=x_test, y_test=y_test, classes=np.array(CLASSES))

    print(f"Đã lưu {out}")
    print(f"  train: {x_train.shape}, test: {x_test.shape}")
    for i, name in enumerate(CLASSES):
        print(f"  {i} {name:5s}: train {np.sum(y_train == i)}, test {np.sum(y_test == i)}")


if __name__ == "__main__":
    main()
```

- `np.savez_compressed`: lưu nhiều mảng vào một file `.npz` (định dạng zip của NumPy). Mở lại bằng `np.load(file)["x_train"]`.
- Phần `print` cuối kiểm tra nhanh: mỗi lớp phải có 5.000 ảnh train và 1.000 ảnh test.
- Dòng `if __name__ == "__main__": main()` (có ở mọi file): chỉ chạy `main()` khi file được chạy trực tiếp, còn khi file khác `import` nó thì không chạy.

---

## 2. `model/prepare_cinic4.py`

**Làm gì:** lấy thêm ảnh huấn luyện từ CINIC-10. CINIC-10 gồm ảnh CIFAR-10 cộng với ảnh ImageNet đã thu nhỏ về 32×32, cùng 10 lớp. Script chỉ lấy **ảnh ImageNet** của 4 lớp (84.000 ảnh, gấp khoảng 4,7 lần CIFAR-4), bỏ toàn bộ ảnh gốc CIFAR để không lộ tập test.

**Chạy:** `python model/prepare_cinic4.py --tar đường/dẫn/CINIC-10.tar.gz`. **Đầu ra:** `data/cinic4_extra.npz`.

<details><summary>Phần đầu file <code>model/prepare_cinic4.py</code>: docstring và import (dòng 1–16), bấm để xem</summary>

```python
"""Dữ liệu bổ sung (tuỳ chọn): ảnh ImageNet 32x32 của 4 lớp cat/dog/deer/horse lấy từ CINIC-10.

CINIC-10 (Darlow và cộng sự, 2018) = CIFAR-10 + ảnh ImageNet đã thu về 32x32, cùng 10 lớp với CIFAR-10.
Mỗi lớp có 21.000 ảnh ImageNet (7.000 trong mỗi thư mục train/valid/test của CINIC) -> 84.000 ảnh cho 4 lớp,
gấp ~4,7 lần 18.000 ảnh train CIFAR-4 hiện có. Đề thi cho phép tự chọn dataset.

QUAN TRỌNG – không để lộ tập test:
  CINIC-10 có chứa cả ảnh gốc CIFAR-10 (kể cả ảnh thuộc tập TEST của CIFAR, tên file "cifar10-...").
  Script này CHỈ lấy ảnh ImageNet (tên file bắt đầu bằng mã synset "n0..."), rồi còn so khớp từng pixel
  với 4.000 ảnh test CIFAR-4 để chắc chắn không có ảnh trùng.

Chạy (từ thư mục gốc repo):
    python model/prepare_cinic4.py --tar đường/dẫn/CINIC-10.tar.gz
File CINIC-10.tar.gz (687 MB): https://datashare.ed.ac.uk/handle/10283/3192
Đầu ra: data/cinic4_extra.npz  gồm x (N, 32, 32, 3) uint8, y (N,) uint8 (0 cat, 1 dog, 2 deer, 3 horse)
"""
```

</details>

`model/prepare_cinic4.py` (dòng 18–35):

```python
import argparse
import io
import tarfile

import numpy as np
from PIL import Image

import config

OUT_FILE = config.REPO_ROOT / "data" / "cinic4_extra.npz"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tar", required=True, help="đường dẫn tới CINIC-10.tar.gz")
    tar_path = ap.parse_args().tar

    cls_id = {c: i for i, c in enumerate(config.CLASSES)}
```

- `argparse`: đọc tham số dòng lệnh. `--tar` bắt buộc, là đường dẫn file nén 687 MB.
- `cls_id`: tra tên thư mục lớp (`cat`, `dog`...) → nhãn 0–3.

`model/prepare_cinic4.py` (dòng 36–51):

```python
    xs, ys, skipped_cifar = [], [], 0
    with tarfile.open(tar_path, "r:gz") as tf:
        for m in tf:
            if not m.isfile() or not m.name.endswith(".png"):
                continue
            split, cls, fname = m.name.split("/")[-3:]
            if cls not in cls_id:
                continue
            if not fname.startswith("n"):           # "cifar10-train-..." / "cifar10-test-..." -> bỏ
                skipped_cifar += 1
                continue
            img = Image.open(io.BytesIO(tf.extractfile(m).read())).convert("RGB")
            assert img.size == (32, 32), m.name
            xs.append(np.asarray(img, dtype=np.uint8))
            ys.append(cls_id[cls])
    x, y = np.stack(xs), np.array(ys, dtype=np.uint8)
```

- `tarfile.open(..., "r:gz")`: đọc thẳng file `.tar.gz` mà **không giải nén ra đĩa**. Vòng `for m in tf` duyệt từng file bên trong.
- Đường dẫn trong file nén có dạng `train/cat/n02123045_123.png`. `split("/")[-3:]` tách ra (tập, lớp, tên file).
- `if not fname.startswith("n")`: ảnh ImageNet có tên bắt đầu bằng mã synset `n0...` (ví dụ `n02123045` = một loài mèo). Ảnh gốc CIFAR có tên `cifar10-train-...` hoặc `cifar10-test-...` nên bị bỏ. **Đây là chốt chặn thứ nhất chống rò rỉ tập test.**
- `Image.open(io.BytesIO(...))`: mở ảnh PNG từ bộ nhớ, `.convert("RGB")` đảm bảo luôn có 3 kênh.

`model/prepare_cinic4.py` (dòng 53–67):

```python
    # Kiểm tra trùng tuyệt đối (từng pixel) với tập test CIFAR-4
    d = np.load(config.DATA_FILE)
    test_hashes = {hash(t.tobytes()) for t in d["x_test"]}
    dup = np.array([hash(t.tobytes()) in test_hashes for t in x])
    x, y = x[~dup], y[~dup]

    np.savez_compressed(OUT_FILE, x=x, y=y)
    print(f"Đã lưu {OUT_FILE}: {len(x)} ảnh ImageNet; bỏ {skipped_cifar} ảnh gốc CIFAR, "
          f"bỏ {dup.sum()} ảnh trùng pixel với tập test")
    for i, c in enumerate(config.CLASSES):
        print(f"  {i} {c:5s}: {np.sum(y == i)}")


if __name__ == "__main__":
    main()
```

- **Chốt chặn thứ hai:** băm (hash) từng ảnh test CIFAR-4 thành một số, rồi kiểm tra ảnh CINIC nào có hash trùng (tức trùng từng pixel) thì bỏ. `x[~dup]` giữ lại những ảnh không trùng (`~` là phép phủ định trên mảng True/False).
- Lưu ý: cách này chỉ bắt ảnh **trùng tuyệt đối**. Ảnh gần giống (lệch vài pixel) được kiểm tra riêng bằng `documentation/tools/check_cinic_leak.py` (mục 14).

---

## 3. `model/data.py`

**Làm gì:** biến mảng ảnh trong file `.npz` thành `DataLoader` của PyTorch, tức là "băng chuyền" đưa từng batch ảnh vào mạng. Đồng thời chia train/validation và làm tăng cường dữ liệu (data augmentation).

**Chạy thử:** `python model/data.py` → in kích thước một batch, lưu `model/figures/samples.png`.

`model/data.py` (dòng 1–16):

```python
"""Ngày 2 – Nạp dữ liệu CIFAR-4 thành DataLoader cho PyTorch.

Chạy thử:  python model/data.py
  -> in kích thước 1 batch và lưu model/figures/samples.png (16 ảnh kèm nhãn).

Quy ước đầu vào (quan trọng cho phần cứng):
  pixel uint8 0..255  ->  x = pixel / 256  (float trong [0, 1))
  Chia cho 256 = dịch phải 8 bit, phần cứng làm "miễn phí".
  Không trừ trung bình / chia độ lệch chuẩn: BatchNorm ở tầng đầu sẽ tự học việc đó.
"""

import numpy as np
import torch
from torch.utils.data import DataLoader, Dataset

import config
```

Docstring đầu file ghi một quy ước **rất quan trọng cho phần cứng**: ảnh vào mạng là `x = pixel / 256`. Chia cho 256 = dịch phải 8 bit, nên với phần cứng, pixel uint8 chính là số fixed-point có 8 bit phân số (f = 8), không cần phép tính nào. Code không chuẩn hóa theo trung bình/độ lệch chuẩn như nhiều ví dụ trên mạng, vì BatchNorm ở tầng đầu tự học việc đó và sau đó được gộp vào conv1.

`model/data.py` (dòng 19–38):

```python
def load_arrays():
    """Đọc cifar4.npz -> (x_train, y_train, x_test, y_test), ảnh dạng (N, 32, 32, 3) uint8."""
    if not config.DATA_FILE.exists():
        raise FileNotFoundError(f"Chưa có {config.DATA_FILE}. Chạy: python model/prepare_cifar4.py")
    d = np.load(config.DATA_FILE)
    return d["x_train"], d["y_train"], d["x_test"], d["y_test"]


def split_train_val(x, y, fraction=config.VAL_FRACTION, seed=config.SEED):
    """Tách ngẫu nhiên (nhưng cố định theo seed) một phần train làm validation."""
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(x))
    n_val = int(len(x) * fraction)
    val_idx, train_idx = idx[:n_val], idx[n_val:]
    return x[train_idx], y[train_idx], x[val_idx], y[val_idx]


def to_tensor(img_uint8):
    """(32, 32, 3) uint8 -> tensor (3, 32, 32) float = pixel / 256."""
    return torch.from_numpy(img_uint8).permute(2, 0, 1).float() / 256.0
```

- `load_arrays`: đọc 4 mảng từ `cifar4.npz`, báo lỗi rõ ràng nếu chưa chạy bước 1.
- `split_train_val`: `rng.permutation(len(x))` tạo một hoán vị ngẫu nhiên của các chỉ số 0..N-1 (cố định theo seed). 10% đầu làm validation, phần còn lại làm train: 18.000 train, 2.000 validation (20.000 × 0,1).
- `to_tensor`: đổi một ảnh `(32, 32, 3)` uint8 sang tensor `(3, 32, 32)` float. `permute(2, 0, 1)` đưa kênh lên đầu vì PyTorch dùng thứ tự `[kênh, cao, rộng]`. Sau đó chia 256.

`model/data.py` (dòng 41–68):

```python
class Cifar4(Dataset):
    """Bộ dữ liệu: trả về (ảnh tensor 3x32x32, nhãn 0..3).

    augment=True: tăng cường dữ liệu (data augmentation) cho tập train:
      - random crop: đệm 4 pixel 0 quanh ảnh rồi cắt ngẫu nhiên 32x32 (ảnh dịch lệch tối đa 4 pixel)
      - horizontal flip: lật ngang với xác suất 50%
    Mục đích: mô hình thấy nhiều biến thể -> bớt "học thuộc" (overfitting).
    """

    def __init__(self, x, y, augment=False, strong=False):
        # strong=True (chỉ công thức opt): thêm đổi sáng/tương phản và Cutout sau crop + flip.
        self.x, self.y, self.augment, self.strong = x, y, augment, strong

    def __len__(self):
        return len(self.x)

    def __getitem__(self, i):
        img = self.x[i]
        if self.augment:
            padded = np.pad(img, ((4, 4), (4, 4), (0, 0)))
            r, c = np.random.randint(0, 9, size=2)
            img = padded[r:r + 32, c:c + 32]
            if np.random.rand() < 0.5:
                img = img[:, ::-1]
            img = np.ascontiguousarray(img)
            if self.strong:
                img = strong_augment(img)
        return to_tensor(img), int(self.y[i])
```

Lớp `Cifar4` kế thừa `Dataset` của PyTorch, chỉ cần 2 hàm: `__len__` (có bao nhiêu ảnh) và `__getitem__` (lấy ảnh thứ i). `DataLoader` gọi `__getitem__` nhiều lần rồi gom thành batch.

Khi `augment=True` (chỉ cho tập train), mỗi lần lấy ảnh sẽ biến đổi ngẫu nhiên:
- **Random crop:** `np.pad` đệm 4 pixel 0 quanh ảnh thành 40×40, rồi cắt ngẫu nhiên một ô 32×32 (`r, c` từ 0 đến 8). Kết quả là ảnh bị dịch lệch tối đa 4 pixel, mạng học được rằng con vật ở lệch một chút vẫn là con vật đó.
- **Lật ngang** với xác suất 50%: `img[:, ::-1]` đảo thứ tự cột.
- `np.ascontiguousarray`: sau khi cắt và lật, mảng NumPy chỉ là một "cửa sổ nhìn" vào mảng cũ. Hàm này sao chép thành mảng liền mạch để `torch.from_numpy` dùng được.
- `strong=True` (công thức opt): thêm `strong_augment`.

Vì mỗi epoch ảnh lại bị biến đổi khác đi, mạng gần như không bao giờ thấy lại đúng một ảnh, nên khó "học thuộc" (overfitting).

`model/data.py` (dòng 71–88):

```python
def strong_augment(img):
    """Tăng cường mạnh cho công thức opt. Kết quả vẫn là ảnh uint8 0..255 (đúng dạng phần cứng nhận).
      - đổi độ sáng và độ tương phản ngẫu nhiên ±OPT_JITTER (giả lập điều kiện chụp khác nhau)
      - Cutout: tô đen một ô vuông OPT_CUTOUT x OPT_CUTOUT ở vị trí ngẫu nhiên
        (buộc mạng nhìn nhiều phần của con vật, không chỉ dựa vào một chi tiết)"""
    j = config.OPT_JITTER
    f = img.astype(np.float32)
    bright = np.random.uniform(1 - j, 1 + j)
    contrast = np.random.uniform(1 - j, 1 + j)
    mean = f.mean()
    f = (f - mean) * contrast + mean * bright
    img = np.clip(np.round(f), 0, 255).astype(np.uint8)
    s = config.OPT_CUTOUT
    cy, cx = np.random.randint(0, 32, size=2)
    y0, y1 = max(cy - s // 2, 0), min(cy + s // 2, 32)
    x0, x1 = max(cx - s // 2, 0), min(cx + s // 2, 32)
    img[y0:y1, x0:x1] = 0
    return img
```

Tăng cường mạnh cho công thức opt:
- **Đổi sáng và tương phản:** `f = (f - mean) * contrast + mean * bright`. Trừ trung bình rồi nhân `contrast` làm các pixel xa trung bình hơn hoặc gần hơn (tăng/giảm tương phản), cộng lại `mean * bright` làm cả ảnh sáng hoặc tối hơn. Hệ số ngẫu nhiên trong khoảng 0,8–1,2. `np.clip(..., 0, 255)` giữ kết quả vẫn là pixel hợp lệ.
- **Cutout:** tô đen một ô 12×12 ở vị trí ngẫu nhiên (`max/min` để ô không tràn ra ngoài ảnh). Mạng bị buộc nhận dạng từ nhiều bộ phận của con vật, không dựa vào một chi tiết duy nhất.
- Kết quả vẫn là ảnh uint8, đúng dạng phần cứng nhận.

`model/data.py` (dòng 91–108):

```python
def get_loaders(batch_size=config.BATCH_SIZE, strong_aug=False, extra=False, cifar_repeat=1, seed=config.SEED):
    """Trả về 3 DataLoader: train (có augment, xáo trộn), val, test.
    strong_aug=True chỉ dùng cho công thức opt (train.py --recipe opt).
    extra=True: ghép thêm ảnh ImageNet của CINIC-10 (data/cinic4_extra.npz) vào tập TRAIN;
      val và test vẫn chỉ là ảnh CIFAR như cũ. cifar_repeat=k: lặp ảnh train CIFAR k lần
      để mô hình vẫn thấy đủ ảnh đúng "kiểu CIFAR"."""
    x_tr, y_tr, x_te, y_te = load_arrays()
    x_tr, y_tr, x_va, y_va = split_train_val(x_tr, y_tr)
    if extra:
        d = np.load(config.REPO_ROOT / "data" / "cinic4_extra.npz")
        x_tr = np.concatenate([x_tr] * cifar_repeat + [d["x"]])
        y_tr = np.concatenate([y_tr] * cifar_repeat + [d["y"]])
    g = torch.Generator().manual_seed(seed)     # thứ tự xáo theo --seed; tập val luôn tách theo config.SEED
    train = DataLoader(Cifar4(x_tr, y_tr, augment=True, strong=strong_aug), batch_size,
                       shuffle=True, generator=g, worker_init_fn=seed_worker)
    val = DataLoader(Cifar4(x_va, y_va), 256)
    test = DataLoader(Cifar4(x_te, y_te), 256)
    return train, val, test
```

- Tải dữ liệu, tách train/val.
- `extra=True` (lượt 1 của B3c): ghép ảnh CINIC **chỉ vào tập train**. `[x_tr] * cifar_repeat` lặp ảnh CIFAR k lần (B3c dùng k = 2) để trong tập train trộn, ảnh "kiểu CIFAR" không bị ảnh ImageNet lấn át. Tập val và test vẫn chỉ là ảnh CIFAR, nên số đo vẫn so sánh được với các mô hình không dùng CINIC.
- `torch.Generator().manual_seed(seed)`: bộ sinh ngẫu nhiên riêng cho việc xáo trộn train, theo `--seed`. Tập val luôn tách theo `config.SEED`, nên khi chạy nhiều seed, tập val và test vẫn y hệt nhau.
- `shuffle=True` cho train (mỗi epoch thứ tự khác), val và test không xáo, batch 256 vì không cần tính gradient nên dùng batch lớn cho nhanh.

`model/data.py` (dòng 111–115):

```python
def seed_worker(worker_id):
    """Chỉ có tác dụng khi DataLoader chạy nhiều tiến trình (num_workers > 0; hiện dùng 0 nên không đổi gì).
    Tăng cường dữ liệu dùng np.random; không có hàm này thì mọi worker mang cùng trạng thái np.random
    và sinh ra cùng một chuỗi crop/lật/Cutout. PyTorch cho mỗi worker một torch.initial_seed() khác nhau."""
    np.random.seed(torch.initial_seed() % 2**32)
```

Chỉ có tác dụng khi DataLoader chạy nhiều tiến trình song song. Hiện code dùng 1 tiến trình nên hàm này không đổi gì, được giữ để an toàn nếu sau này bật song song.

`model/data.py` (dòng 118–140):

```python
def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    torch.manual_seed(config.SEED)
    np.random.seed(config.SEED)
    train, val, test = get_loaders()
    print(f"Số ảnh: train {len(train.dataset)}, val {len(val.dataset)}, test {len(test.dataset)}")
    xb, yb = next(iter(train))
    print(f"1 batch: x {tuple(xb.shape)} (batch, kênh, cao, rộng), y {tuple(yb.shape)}")
    print(f"Giá trị x trong [{xb.min():.3f}, {xb.max():.3f}]")

    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(2, 8, figsize=(12, 3.4))
    for ax, img, lab in zip(axes.flat, xb, yb):
        ax.imshow(img.permute(1, 2, 0).numpy())
        ax.set_title(config.CLASSES[lab], fontsize=9)
        ax.axis("off")
    fig.tight_layout()
    out = config.FIG_DIR / "samples.png"
    fig.savefig(out, dpi=120)
    print(f"Đã lưu {out}")
```

Chạy thử: in số ảnh (18.000 / 2.000 / 4.000), kích thước một batch `(64, 3, 32, 32)`, khoảng giá trị (phải nằm trong [0, 1)), rồi vẽ 16 ảnh đầu kèm nhãn ra `samples.png` để kiểm tra bằng mắt rằng nhãn đúng với ảnh.

---

## 4. `model/net.py`

**Làm gì:** định nghĩa kiến trúc mạng (các tầng xếp theo thứ tự nào) và đếm số tham số, số phép nhân–cộng (MAC). File này không huấn luyện gì, chỉ mô tả "hình dạng" mạng.

**Chạy thử:** `python model/net.py` → in bảng tham số, MAC, dung lượng của mọi kiến trúc.

<details><summary>Phần đầu file <code>model/net.py</code>: docstring và import (dòng 1–16), bấm để xem</summary>

```python
"""Ngày 3 – Định nghĩa các kiến trúc CNN.

Mỗi khối (block) = Conv 3x3 (padding 1) -> BatchNorm -> ReLU -> MaxPool 2x2.
Sau 3 khối, ảnh 32x32 thu nhỏ còn 4x4; duỗi phẳng (flatten) rồi qua 1 tầng Linear ra 4 logit.

    ảnh 3x32x32
      -> khối 1 -> C1 x 16 x 16
      -> khối 2 -> C2 x  8 x  8
      -> khối 3 -> C3 x  4 x  4
      -> flatten (C3*16) -> Linear -> 4 logit (cat, dog, deer, horse)

Chạy thử:  python model/net.py   -> in bảng số tham số, số MAC, dung lượng int8 của từng kiến trúc.
"""

import torch
from torch import nn
```

</details>

`model/net.py` (dòng 18–24):

```python
# Tên kiến trúc -> (số kênh của 3 khối, có BatchNorm hay không)
ARCHS = {
    "A_8_16_32": ((8, 16, 32), True),
    "B_16_32_64": ((16, 32, 64), True),
    "C_32_64_128": ((32, 64, 128), True),
    "D_16_32_64_noBN": ((16, 32, 64), False),
}
```

Bốn kiến trúc gốc (vòng 1 của Mục 4.1 trong báo cáo): A, B, C khác nhau ở số kênh, D giống B nhưng bỏ BatchNorm để thấy BN quan trọng thế nào.

`model/net.py` (dòng 27–47):

```python
class SmallCNN(nn.Module):
    def __init__(self, channels=(16, 32, 64), use_bn=True, n_classes=4):
        super().__init__()
        layers = []
        c_in = 3
        for c_out in channels:
            # bias=False khi có BN, vì BN đã có tham số dịch (beta) làm thay việc của bias
            layers.append(nn.Conv2d(c_in, c_out, kernel_size=3, padding=1, bias=not use_bn))
            if use_bn:
                layers.append(nn.BatchNorm2d(c_out))
            layers.append(nn.ReLU())
            layers.append(nn.MaxPool2d(2))
            c_in = c_out
        self.features = nn.Sequential(*layers)
        self.classifier = nn.Linear(c_in * 4 * 4, n_classes)
        self.channels, self.use_bn = tuple(channels), use_bn

    def forward(self, x):
        x = self.features(x)
        x = torch.flatten(x, 1)
        return self.classifier(x)
```

`SmallCNN` là mạng 3 khối, mỗi khối Conv → BN → ReLU → MaxPool:
- `nn.Module`: lớp cha của mọi mạng trong PyTorch. Chỉ cần viết `__init__` (khai báo tầng) và `forward` (dữ liệu đi qua tầng thế nào). PyTorch tự lo lan truyền ngược.
- `nn.Conv2d(c_in, c_out, kernel_size=3, padding=1)`: tích chập 3×3, đệm 1 pixel nên kích thước ảnh giữ nguyên. Số trọng số = `c_out × c_in × 3 × 3`.
- `bias=not use_bn`: khi có BN thì conv không cần bias, vì BN đã có tham số dịch β làm đúng việc đó. Lúc gộp BN, β sẽ trở thành bias của conv.
- `nn.MaxPool2d(2)`: lấy giá trị lớn nhất trong mỗi ô 2×2, ảnh nhỏ đi một nửa mỗi chiều.
- `nn.Sequential(*layers)`: xếp các tầng thành một chuỗi chạy lần lượt.
- `nn.Linear(c_in * 4 * 4, n_classes)`: tầng fully connected. Sau 3 lần pool, ảnh 32×32 còn 4×4, nên đầu vào FC có `c_in × 16` số.
- `forward`: qua `features`, `torch.flatten(x, 1)` duỗi phẳng mọi chiều trừ chiều batch (thành `(batch, c_in·16)`), rồi qua FC ra 4 logit.

`model/net.py` (dòng 50–72):

```python
# ---- Kiến trúc tối ưu (B3c, E, E2, E3d; ban đầu thử ở nhánh exp/opt-acc-90) -------------
# Tách riêng khỏi ARCHS để "--arch all" vẫn chỉ chạy 4 kiến trúc gốc.
# Mỗi phần tử: (số kênh ra, có MaxPool 2x2 ngay sau hay không). Mọi conv đều 3x3, padding 1, có BN.
#   E_opt_cnn:  3x32x32 -> conv32+P -> 32x16x16 -> conv64 -> conv64+P -> 64x8x8 -> conv128+P
#               -> 128x4x4 -> flatten 2048 -> Linear -> 4 logit
OPT_ARCHS = {
    "E_opt_cnn": ((32, True), (64, False), (64, True), (128, True)),
    # Đối chứng: phần cứng y hệt B_16_32_64, chỉ khác công thức huấn luyện (--recipe opt).
    # Tên riêng để không ghi đè checkpoint / dòng kết quả của B gốc.
    "B2_16_32_64_opt": ((16, True), (32, True), (64, True)),
    # Họ B3: giữ thân B, thêm sức chứa ở độ phân giải thấp (MAC rẻ, chỉ tốn thêm BRAM).
    "B3_kd_16_32_64": ((16, True), (32, True), (64, True)),                 # y hệt B, học từ thầy (KD)
    "B3a_c4x4_64": ((16, True), (32, True), (64, True), (64, False)),       # + conv 64->64 ở 4x4
    "B3b_dbl8_64": ((16, True), (32, True), (64, False), (64, True)),       # 2 conv 64 ở 8x8
    "B3c_c4x4_128": ((16, True), (32, True), (64, True), (128, False)),     # + conv 64->128 ở 4x4
    # E2_lite: như E nhưng cặp conv kép đặt ở 8x8 thay vì 16x16 -> cùng tham số, ít hơn 36% MAC.
    "E2_lite": ((32, True), (64, True), (64, False), (128, True)),
    # Họ E3 (vòng tối ưu 3): giữ tốc độ ~E2_lite, trọng số <= ~150 KB.
    "E3a_w112": ((32, True), (64, True), (80, False), (112, True)),        # rộng hơn: 150 KB, 13,7 tr MAC
    "E3d_deep5": ((24, True), (48, True), (64, False), (64, False), (112, True)),  # 5 conv: 144 KB, 11,6 tr MAC
    # CHỈ DÙNG LÀM MẠNG THẦY (distillation) – 522 KB, 49 tr MAC, KHÔNG đưa xuống phần cứng.
    "T_wide_teacher": ((64, True), (128, True), (128, False), (256, True)),
}
```

Các kiến trúc "opt" được mô tả linh hoạt hơn: mỗi tầng là một cặp `(số kênh ra, có MaxPool sau hay không)`. Nhờ vậy có thể đặt 2 conv liền nhau trước một lần pool.

**B3c:** `((16, True), (32, True), (64, True), (128, False))`, nghĩa là:

| Tầng | Vào | Conv | Pool | Ra |
|---|---|---|---|---|
| conv1 | 3×32×32 | 16 kênh | có | 16×16×16 |
| conv2 | 16×16×16 | 32 kênh | có | 32×8×8 |
| conv3 | 32×8×8 | 64 kênh | có | 64×4×4 |
| conv4 | 64×4×4 | 128 kênh | **không** | 128×4×4 |
| fc | 2.048 | 4 logit | | |

So với B, B3c chỉ thêm conv4 ở độ phân giải 4×4. Ở 4×4 chỉ có 16 vị trí, nên thêm 73.728 trọng số mà chỉ tốn thêm khoảng 1,18 triệu MAC. Đây là ý tưởng "thêm sức chứa ở chỗ ảnh đã nhỏ" (Mục 4.1, vòng 3).

`T_wide_teacher` chỉ dùng làm mạng thầy để chưng cất tri thức, quá lớn (49 triệu MAC) nên không bao giờ đưa xuống phần cứng.

`model/net.py` (dòng 75–94):

```python
class VGGLite(nn.Module):
    """CNN kiểu VGG rút gọn: có thể đặt 2 conv liên tiếp trước một MaxPool.
    Cấu trúc tầng giống SmallCNN (Conv -> BN -> ReLU [-> MaxPool]) nên fold_bn/quantize dùng chung được."""

    def __init__(self, cfg, n_classes=4):
        super().__init__()
        layers, c_in, size = [], 3, 32
        for c_out, pool in cfg:
            layers += [nn.Conv2d(c_in, c_out, kernel_size=3, padding=1, bias=False),
                       nn.BatchNorm2d(c_out), nn.ReLU()]
            if pool:
                layers.append(nn.MaxPool2d(2))
                size //= 2
            c_in = c_out
        self.features = nn.Sequential(*layers)
        self.classifier = nn.Linear(c_in * size * size, n_classes)
        self.cfg, self.use_bn = tuple(cfg), True

    def forward(self, x):
        return self.classifier(torch.flatten(self.features(x), 1))
```

`VGGLite` dựng mạng theo cấu hình trên. Biến `size` theo dõi kích thước ảnh (32, chia 2 sau mỗi pool) để tính đúng số đầu vào của FC: với B3c là `128 × 4 × 4 = 2048`. Cấu trúc từng tầng giống `SmallCNN` (Conv → BN → ReLU [→ Pool]), nên các bước sau (gộp BN, lượng tử hóa) dùng chung được cho cả hai loại.

`model/net.py` (dòng 97–104):

```python
def build(name):
    # "<kiến trúc>+<nhãn>" (ví dụ "E_opt_cnn+cinic") = cùng kiến trúc, lượt huấn luyện khác
    # -> checkpoint / thư mục export riêng, không ghi đè lượt cũ.
    name = name.split("+")[0]
    if name in OPT_ARCHS:
        return VGGLite(OPT_ARCHS[name])
    channels, use_bn = ARCHS[name]
    return SmallCNN(channels, use_bn)
```

`build(name)` là "nhà máy" tạo mạng từ tên. `name.split("+")[0]` bỏ phần nhãn lượt chạy: `"B3c_c4x4_128+cinic_ft"` → `"B3c_c4x4_128"`. Cùng một kiến trúc có thể có nhiều lượt huấn luyện (`+cinic`, `+cinic_ft`), mỗi lượt có checkpoint và thư mục export riêng.

`model/net.py` (dòng 107–148):

```python
def _layer_cfg(model):
    """[(kênh ra, có pool)] cho cả SmallCNN (luôn có pool) và VGGLite."""
    return list(model.cfg) if hasattr(model, "cfg") else [(c, True) for c in model.channels]


def count_params(model):
    """Số tham số sẽ nằm trên phần cứng (sau khi gộp BN: trọng số conv + bias mỗi kênh + FC)."""
    if hasattr(model, "cfg"):
        return _count(model)[0]
    total = 0
    c_in = 3
    for c in model.channels:
        total += c_in * c * 9 + c       # trọng số 3x3 + 1 bias cho mỗi kênh ra
        c_in = c
    total += c_in * 16 * 4 + 4          # tầng Linear
    return total


def count_macs(model):
    """Số phép nhân-cộng (MAC, multiply-accumulate) cho 1 ảnh."""
    if hasattr(model, "cfg"):
        return _count(model)[1]
    macs, c_in, size = 0, 3, 32
    for c in model.channels:
        macs += size * size * c * (c_in * 9)   # mỗi điểm ra cần c_in*9 phép nhân
        c_in, size = c, size // 2
    macs += c_in * 16 * 4
    return macs


def _count(model):
    """(tham số, MAC) cho kiến trúc có cấu hình tầng tuỳ ý (VGGLite)."""
    params = macs = 0
    c_in, size = 3, 32
    for c_out, pool in _layer_cfg(model):
        params += c_in * c_out * 9 + c_out
        macs += size * size * c_out * c_in * 9
        c_in = c_out
        if pool:
            size //= 2
    n_flat = c_in * size * size
    return params + n_flat * 4 + 4, macs + n_flat * 4
```

Đếm tham số và MAC **như trên phần cứng** (sau khi gộp BN, mỗi kênh còn đúng 1 bias):
- Tham số một tầng conv: `c_in × c_out × 9` trọng số + `c_out` bias.
- MAC một tầng conv: mỗi điểm đầu ra cần `c_in × 9` phép nhân–cộng, có `size × size × c_out` điểm. **Lưu ý:** `size` là kích thước **trước** pool, vì conv tính trên toàn ảnh rồi mới pool.
- FC: `n_flat × 4` trọng số và MAC, cộng 4 bias.

Thay số cho B3c:

| Tầng | Tham số | MAC |
|---|---|---|
| conv1 | 3·16·9 + 16 = 448 | 32·32·16·27 = 442.368 |
| conv2 | 16·32·9 + 32 = 4.640 | 16·16·32·144 = 1.179.648 |
| conv3 | 32·64·9 + 64 = 18.496 | 8·8·64·288 = 1.179.648 |
| conv4 | 64·128·9 + 128 = 73.856 | 4·4·128·576 = 1.179.648 |
| fc | 2048·4 + 4 = 8.196 | 8.192 |
| **Tổng** | **105.636** | **3.989.504** |

Đây chính là hai con số 105.636 tham số và 3,99 triệu MAC trong báo cáo (Bảng 4.1).

`model/net.py` (dòng 151–158):

```python
def main():
    print(f"{'Kiến trúc':18s} {'Tham số':>9s} {'MAC/ảnh':>11s} {'KB (int8)':>10s}")
    for name in list(ARCHS) + list(OPT_ARCHS):
        m = build(name)
        p = count_params(m)
        print(f"{name:18s} {p:9,d} {count_macs(m):11,d} {p / 1024:10.1f}")
    x = torch.zeros(1, 3, 32, 32)
    print("Kiểm tra kích thước đầu ra:", tuple(build("B_16_32_64")(x).shape))
```

In bảng cho mọi kiến trúc. Cột "KB (int8)" = số tham số / 1024 (mỗi tham số 1 byte nếu là int8). Dòng cuối chạy thử một ảnh toàn số 0 qua B để kiểm tra đầu ra có kích thước `(1, 4)`.

---

## 5. `model/train.py`

**Làm gì:** huấn luyện một kiến trúc: cho mạng xem ảnh nhiều lần, mỗi lần chỉnh trọng số một chút để đoán đúng hơn. Lưu checkpoint tốt nhất theo validation, vẽ đường loss, ghi một dòng vào `results.md`.

**Chạy:** `python model/train.py --arch <tên> [--recipe opt] [--epochs N] ...`. B3c được huấn luyện bằng 2 lệnh (xem mục 13).

<details><summary>Phần đầu file <code>model/train.py</code>: docstring và import (dòng 1–25), bấm để xem</summary>

```python
"""Ngày 3–5 – Huấn luyện (training) một kiến trúc CNN.

Cách chạy (từ thư mục gốc repo):
    python model/train.py                       # kiến trúc mặc định config.CHOSEN_ARCH
    python model/train.py --arch A_8_16_32      # kiến trúc khác
    python model/train.py --arch all            # lần lượt cả 4 kiến trúc (ngày 4–5)
    python model/train.py --epochs 5            # chạy thử nhanh

Kết quả:
    model/checkpoints/<arch>.pt        trọng số tốt nhất theo validation (không commit)
    model/figures/train_<arch>.png      đường loss / accuracy theo epoch
    model/results.md                    thêm 1 dòng vào bảng so sánh
"""

import argparse
import json
import time

import numpy as np
import torch
from torch import nn

import config
import data
import net
```

</details>

`model/train.py` (dòng 28–32):

```python
def set_seed(seed=config.SEED):
    """Cố định mọi nguồn ngẫu nhiên -> chạy lại cho cùng kết quả."""
    torch.manual_seed(seed)
    np.random.seed(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)
```

Cố định mọi nguồn ngẫu nhiên của PyTorch và NumPy. `use_deterministic_algorithms(True)` yêu cầu PyTorch dùng thuật toán cho kết quả y hệt nhau mỗi lần chạy (trên CPU). Nhờ vậy cùng seed thì ra cùng accuracy, đúng yêu cầu "kết quả lặp lại được" trong `CLAUDE.md`.

`model/train.py` (dòng 35–46):

```python
@torch.no_grad()
def evaluate(model, loader):
    """Trả về (loss trung bình, accuracy) trên một tập dữ liệu, không cập nhật trọng số."""
    model.eval()                               # BN dùng thống kê đã học, không dùng của batch
    loss_fn = nn.CrossEntropyLoss(reduction="sum")
    total_loss, correct, n = 0.0, 0, 0
    for x, y in loader:
        logits = model(x)
        total_loss += loss_fn(logits, y).item()
        correct += (logits.argmax(1) == y).sum().item()
        n += len(y)
    return total_loss / n, correct / n
```

Đánh giá mô hình trên một tập (val hoặc test):
- `@torch.no_grad()`: không lưu thông tin để tính gradient, chạy nhanh hơn và tốn ít bộ nhớ hơn, vì chỉ cần lan truyền xuôi.
- `model.eval()`: chuyển BN sang chế độ suy luận, dùng trung bình và phương sai **đã học** (running mean/var) thay vì của batch hiện tại. Phần cứng cũng dùng giá trị cố định này (đã gộp vào conv).
- `logits.argmax(1)`: lớp có logit lớn nhất là lớp mạng đoán, **đúng như phần cứng làm**. So với nhãn `y` để đếm số ảnh đoán đúng.
- `reduction="sum"` cộng loss của mọi ảnh, cuối cùng chia cho `n` để ra loss trung bình.

`model/train.py` (dòng 49–57):

```python
def distill_loss(logits, teacher_logits, hard_loss, alpha, temp):
    """Chưng cất tri thức (knowledge distillation, Hinton 2015).
    Học sinh vừa học nhãn thật (hard_loss), vừa bắt chước "độ tự tin" của mạng thầy trên cả 4 lớp
    (ví dụ thầy cho rằng ảnh mèo này hơi giống chó) – thông tin mà nhãn 0/1 không có.
    softmax chỉ dùng khi HUẤN LUYỆN; mạch suy luận vẫn chỉ lấy argmax của logit."""
    soft = nn.functional.kl_div(nn.functional.log_softmax(logits / temp, dim=1),
                                nn.functional.softmax(teacher_logits / temp, dim=1),
                                reduction="batchmean") * temp * temp
    return (1 - alpha) * hard_loss + alpha * soft
```

Chưng cất tri thức (knowledge distillation), dùng cho E2 và E3d (B3c **không** dùng):
- Mạng thầy (lớn, chính xác) cho ra xác suất mềm trên 4 lớp, ví dụ "mèo 70%, chó 25%". Mạng học sinh vừa học nhãn thật (`hard_loss`) vừa học bắt chước phân bố này qua độ đo KL divergence.
- `temp` (nhiệt độ) chia logit trước softmax làm phân bố "mềm" hơn, lộ rõ thông tin lớp nào giống lớp nào. Nhân `temp²` để độ lớn gradient không bị nhỏ đi.
- `alpha = 0,7`: 70% học thầy, 30% học nhãn thật.

`model/train.py` (dòng 60–74):

```python
def cutmix(x, y):
    """CutMix (Yun 2019): dán một ô chữ nhật của ảnh khác (cùng batch) vào ảnh hiện tại.
    Nhãn được trộn theo tỉ lệ diện tích: lam phần nhãn gốc, (1 - lam) phần nhãn ảnh được dán.
    Buộc mạng nhận dạng từ nhiều bộ phận (tai, mõm, chân...) thay vì chỉ một chi tiết. Chỉ dùng khi huấn luyện."""
    lam = np.random.beta(1.0, 1.0)
    idx = torch.randperm(len(x))
    h, w = x.shape[2:]
    rh, rw = int(h * np.sqrt(1 - lam)), int(w * np.sqrt(1 - lam))
    cy, cx = np.random.randint(h), np.random.randint(w)
    y0, y1 = max(cy - rh // 2, 0), min(cy + rh // 2, h)
    x0, x1 = max(cx - rw // 2, 0), min(cx + rw // 2, w)
    x = x.clone()
    x[:, :, y0:y1, x0:x1] = x[idx, :, y0:y1, x0:x1]
    lam = 1 - (y1 - y0) * (x1 - x0) / (h * w)
    return x, y[idx], lam
```

CutMix: dán một ô chữ nhật lấy từ ảnh khác trong cùng batch, nhãn trộn theo tỉ lệ diện tích. Là tùy chọn (`--cutmix`), mặc định tắt, B3c không dùng.

`model/train.py` (dòng 77–108):

```python
def train_one(arch, epochs, recipe="base", teacher=None, kd_alpha=0.7, kd_temp=4.0,
              extra=False, cifar_repeat=1, init=None, lr=None, warmup=None, seed=config.SEED,
              ema_decay=0.0, cutmix_prob=0.0):
    set_seed(seed)
    model = net.build(arch)
    if init is not None:                         # tinh chỉnh (fine-tune) từ một lượt chạy đã có
        model.load_state_dict(torch.load(config.CKPT_DIR / f"{init}.pt")["state_dict"])
        print(f"[{arch}] khởi tạo từ checkpoint {init}")
    ema = None
    if ema_decay > 0:
        # EMA (exponential moving average): giữ thêm một bản trọng số = trung bình trượt của các bước gần đây.
        # Bản trung bình thường ổn định và chính xác hơn bản cuối; chỉ khác lúc huấn luyện, suy luận như cũ.
        # Tạo SAU khi nạp --init, để bản trung bình bắt đầu từ trọng số đã học chứ không từ số ngẫu nhiên.
        from torch.optim.swa_utils import AveragedModel, get_ema_multi_avg_fn
        ema = AveragedModel(model, multi_avg_fn=get_ema_multi_avg_fn(ema_decay), use_buffers=True)
    if teacher is not None:
        import evaluate as eval_mod              # nạp checkpoint mạng thầy (đặt tên khác để không
        teacher_model = eval_mod.load_model(teacher)  # che hàm evaluate() của file này)
        for p in teacher_model.parameters():
            p.requires_grad_(False)
        print(f"[{arch}] distillation từ {teacher} (alpha {kd_alpha}, T {kd_temp})")
    if recipe == "opt":
        train_loader, val_loader, test_loader, loss_fn, opt, sched = opt_recipe(
            model, epochs, extra, cifar_repeat, lr, warmup, seed)
    else:
        train_loader, val_loader, test_loader = data.get_loaders(seed=seed)
        # Hàm mất mát (loss function): cross-entropy, chuẩn cho bài toán phân loại
        loss_fn = nn.CrossEntropyLoss()
        # Bộ tối ưu (optimizer): AdamW – biến thể của gradient descent tự điều chỉnh bước
        opt = torch.optim.AdamW(model.parameters(), lr=config.LR, weight_decay=config.WEIGHT_DECAY)
        # Lịch giảm tốc độ học (learning-rate schedule) dạng cosine: lớn lúc đầu, nhỏ dần về cuối
        sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs)
```

Phần chuẩn bị của `train_one`:
- `net.build(arch)` tạo mạng với trọng số ngẫu nhiên.
- `init`: **tinh chỉnh (fine-tune)**. Nạp trọng số từ một lượt đã huấn luyện thay vì bắt đầu ngẫu nhiên. Lượt 2 của B3c dùng `--init B3c_c4x4_128+cinic`, tức bắt đầu từ kết quả lượt 1.
- `ema`: tùy chọn giữ trung bình trượt của trọng số, mặc định tắt.
- `teacher`: nạp mạng thầy, `requires_grad_(False)` để thầy không bị cập nhật.
- Chọn công thức:
  - `opt`: gọi `opt_recipe` (phía dưới), dùng cho B3c.
  - `base`: cross-entropy + AdamW + lịch cosine, dùng cho A–D.

`model/train.py` (dòng 110–114):

```python
    config.CKPT_DIR.mkdir(parents=True, exist_ok=True)
    ckpt_path = config.CKPT_DIR / f"{arch}.pt"
    history = {"train_loss": [], "train_acc": [], "val_loss": [], "val_acc": []}
    best_val = 0.0
    t0 = time.time()
```

Chuẩn bị đường dẫn checkpoint và biến lưu lịch sử loss/accuracy theo epoch.

`model/train.py` (dòng 116–139):

```python
    for ep in range(1, epochs + 1):
        model.train()                          # bật chế độ huấn luyện (BN dùng thống kê của batch)
        run_loss, correct, n = 0.0, 0, 0
        for x, y in train_loader:
            mixed = cutmix_prob > 0 and np.random.rand() < cutmix_prob
            if mixed:                          #    (tuỳ chọn) CutMix
                x, y_b, lam = cutmix(x, y)
            logits = model(x)                  # 1) lan truyền xuôi (forward)
            loss = loss_fn(logits, y)          # 2) đo sai số
            if mixed:
                loss = lam * loss + (1 - lam) * loss_fn(logits, y_b)
            if teacher is not None:            #    (tuỳ chọn) cộng thêm phần bắt chước mạng thầy
                with torch.no_grad():
                    t_logits = teacher_model(x)
                loss = distill_loss(logits, t_logits, loss, kd_alpha, kd_temp)
            opt.zero_grad()                    # 3) xoá gradient cũ
            loss.backward()                    # 4) lan truyền ngược (backpropagation) tính gradient
            opt.step()                         # 5) cập nhật trọng số
            if ema is not None:
                ema.update_parameters(model)
            run_loss += loss.item() * len(y)
            correct += (logits.argmax(1) == y).sum().item()
            n += len(y)
        sched.step()
```

**Đây là trái tim của việc huấn luyện.** Mỗi epoch duyệt hết tập train theo từng batch. Với mỗi batch:

1. `logits = model(x)` – **lan truyền xuôi (forward):** ảnh đi qua các tầng, ra 4 logit cho mỗi ảnh. Gọi `model(x)` thực chất là gọi hàm `forward` đã viết trong `net.py`.
2. `loss = loss_fn(logits, y)` – **đo sai số:** cross-entropy so logit với nhãn thật. Đoán càng sai, loss càng lớn.
3. `opt.zero_grad()` – xóa gradient của batch trước. PyTorch **cộng dồn** gradient nên phải xóa trước mỗi lần.
4. `loss.backward()` – **lan truyền ngược (backpropagation):** PyTorch tự tính đạo hàm của loss theo **từng** trọng số bằng quy tắc dây chuyền, đi ngược từ loss về conv1. Đây là phần PyTorch tự động hoàn toàn: trong quá trình forward, nó ghi lại mọi phép tính, rồi dựa vào đó tính ngược.
5. `opt.step()` – **cập nhật trọng số:** mỗi trọng số dịch một bước ngược chiều gradient, độ dài bước do learning rate quyết định.

Các dòng sau cộng dồn loss và số ảnh đúng để in accuracy train. `model.train()` ở đầu epoch bật BN về chế độ huấn luyện (dùng thống kê của batch). `sched.step()` sau mỗi epoch cập nhật learning rate theo lịch.

`model/train.py` (dòng 141–153):

```python
        eval_model = model if ema is None else ema.module   # có EMA: chọn / lưu bản trung bình
        val_loss, val_acc = evaluate(eval_model, val_loader)
        history["train_loss"].append(run_loss / n)
        history["train_acc"].append(correct / n)
        history["val_loss"].append(val_loss)
        history["val_acc"].append(val_acc)
        mark = ""
        if val_acc > best_val:                 # chỉ giữ mô hình tốt nhất trên validation
            best_val = val_acc
            torch.save({"arch": arch, "state_dict": eval_model.state_dict()}, ckpt_path)
            mark = " *"
        print(f"[{arch}] epoch {ep:2d}/{epochs}  train loss {run_loss / n:.3f} acc {correct / n:.3f}"
              f"  |  val loss {val_loss:.3f} acc {val_acc:.3f}{mark}  ({time.time() - t0:.0f}s)")
```

Sau mỗi epoch: đo trên tập validation. **Chỉ lưu checkpoint khi val accuracy cao hơn mọi epoch trước** (dấu `*` trong log). Vì vậy checkpoint cuối cùng là epoch tốt nhất trên val, không phải epoch cuối. Chọn theo val chứ không theo test để tập test giữ vai trò "đề thi chưa thấy bao giờ".

`model/train.py` (dòng 155–164):

```python
    # Đánh giá cuối cùng trên tập test bằng checkpoint tốt nhất
    model.load_state_dict(torch.load(ckpt_path)["state_dict"])
    _, test_acc = evaluate(model, test_loader)
    minutes = (time.time() - t0) / 60
    print(f"[{arch}] best val {best_val:.4f}  test {test_acc:.4f}  ({minutes:.1f} phút)")

    save_curves(arch, history)
    (config.CKPT_DIR / f"{arch}_history.json").write_text(json.dumps(history))
    append_result(arch, model, best_val, test_acc, epochs, minutes)
    return test_acc
```

Hết các epoch: nạp lại checkpoint tốt nhất, đo **một lần** trên tập test, in kết quả, lưu biểu đồ và ghi `results.md`.

`model/train.py` (dòng 167–189):

```python
def opt_recipe(model, epochs, extra=False, cifar_repeat=1, lr=None, warmup=None, seed=config.SEED):
    """Công thức huấn luyện tối ưu (chỉ dùng khi --recipe opt):
      - tăng cường mạnh: crop + flip + đổi sáng/tương phản + Cutout (data.strong_augment)
      - label smoothing 0.1: nhãn đích 0.925/0.025 thay vì 1/0 -> mô hình bớt "quá tự tin"
      - SGD momentum (nesterov), weight decay chỉ áp cho trọng số conv/linear (không cho BN, bias)
      - LR tăng tuyến tính trong OPT_WARMUP_EPOCHS epoch đầu (warmup), rồi giảm theo cosine về 0
    Các thay đổi này chỉ ảnh hưởng lúc huấn luyện; mạng suy luận vẫn chỉ gồm Conv/BN/ReLU/Pool/Linear."""
    loaders = data.get_loaders(config.OPT_BATCH_SIZE, strong_aug=True, extra=extra, cifar_repeat=cifar_repeat, seed=seed)
    loss_fn = nn.CrossEntropyLoss(label_smoothing=config.OPT_LABEL_SMOOTHING)
    decay = [p for p in model.parameters() if p.ndim > 1]
    no_decay = [p for p in model.parameters() if p.ndim <= 1]
    opt = torch.optim.SGD([{"params": decay, "weight_decay": config.OPT_WEIGHT_DECAY},
                           {"params": no_decay, "weight_decay": 0.0}], momentum=config.OPT_MOMENTUM, nesterov=True,
                          lr=config.OPT_LR if lr is None else lr)   # "lr or ..." sẽ coi --lr 0 là "không truyền"
    warm = config.OPT_WARMUP_EPOCHS if warmup is None else warmup

    def lr_factor(ep):                      # ep = số epoch đã xong (0, 1, ...)
        if ep < warm:
            return (ep + 1) / warm
        return 0.5 * (1 + np.cos(np.pi * (ep - warm) / max(1, epochs - warm)))

    sched = torch.optim.lr_scheduler.LambdaLR(opt, lr_factor)
    return (*loaders, loss_fn, opt, sched)
```

Công thức opt (dùng cho B3c):
- `get_loaders(..., strong_aug=True, extra=..., cifar_repeat=...)`: batch 128, tăng cường mạnh, có thể ghép CINIC.
- `CrossEntropyLoss(label_smoothing=0.1)`: nhãn đích không còn là "1 cho lớp đúng, 0 cho lớp sai" mà là 0,925 / 0,025 / 0,025 / 0,025 (0,9 + 0,1/4 cho lớp đúng, 0,1/4 cho mỗi lớp còn lại). Mạng bớt quá tự tin, tổng quát hóa tốt hơn.
- Chia tham số thành 2 nhóm: `p.ndim > 1` (trọng số conv 4 chiều, FC 2 chiều) có weight decay. `p.ndim <= 1` (tham số γ, β của BN, bias FC) không có weight decay, vì phạt các tham số này không giúp chống quá khớp mà còn làm hại.
- `SGD(..., momentum=0.9, nesterov=True)`: SGD có quán tính. Mỗi bước cập nhật kế thừa 90% hướng của bước trước, giúp đi nhanh qua vùng phẳng và bớt dao động. Nesterov là biến thể "nhìn trước một bước".
- `lr_factor(ep)`: hệ số nhân với lr gốc.
  - 5 epoch đầu: tăng tuyến tính 0,2 → 0,4 → ... → 1,0 (warmup).
  - Sau đó: `0,5 × (1 + cos(π × tiến độ))`, giảm mượt từ 1 về 0 theo hình nửa chu kỳ cosine.
  - `LambdaLR` áp hệ số này mỗi khi gọi `sched.step()`.

Mọi thứ trong hàm này chỉ ảnh hưởng **lúc huấn luyện**. Mạng sau khi huấn luyện vẫn chỉ gồm Conv/BN/ReLU/Pool/Linear, nên phần cứng không phải làm thêm gì.

`model/train.py` (dòng 192–208):

```python
def save_curves(arch, h):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    ep = range(1, len(h["train_loss"]) + 1)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.5))
    a1.plot(ep, h["train_loss"], label="train")
    a1.plot(ep, h["val_loss"], label="val")
    a1.set_xlabel("epoch"), a1.set_ylabel("loss"), a1.legend(), a1.set_title(f"{arch}: loss")
    a2.plot(ep, h["train_acc"], label="train")
    a2.plot(ep, h["val_acc"], label="val")
    a2.set_xlabel("epoch"), a2.set_ylabel("accuracy"), a2.legend(), a2.set_title(f"{arch}: accuracy")
    fig.tight_layout()
    fig.savefig(config.FIG_DIR / f"train_{arch}.png", dpi=120)
    plt.close(fig)
```

Vẽ 2 biểu đồ (loss và accuracy theo epoch, train và val) ra `model/figures/train_<arch>.png`. Nhìn biểu đồ để phát hiện quá khớp: train accuracy tiếp tục tăng nhưng val accuracy đi ngang hoặc giảm.

`model/train.py` (dòng 211–229):

```python
def append_result(arch, model, val_acc, test_acc, epochs, minutes):
    """Ghi 1 dòng vào bảng trong results.md (tạo file nếu chưa có)."""
    header = ("# Kết quả thí nghiệm\n\n## So sánh kiến trúc (float)\n\n"
              "| Kiến trúc | Tham số | MAC/ảnh | KB int8 | Epoch | Val acc | Test acc | Thời gian |\n"
              "|---|---|---|---|---|---|---|---|\n")
    f = config.RESULTS_FILE
    text = f.read_text() if f.exists() else header
    p = net.count_params(model)
    row = (f"| {arch} | {p:,} | {net.count_macs(model):,} | {p / 1024:.1f} | {epochs} | "
           f"{val_acc * 100:.2f}% | {test_acc * 100:.2f}% | {minutes:.1f} phút |\n")
    if "| Kiến trúc |" not in text:                      # file có nhưng chưa có bảng
        text = header + text.split("\n", 1)[1] if text.startswith("# ") else header + text
    lines = [ln for ln in text.splitlines(keepends=True) if not ln.startswith(f"| {arch} |")]
    # chèn dòng mới vào cuối bảng so sánh (bảng bắt đầu ở dòng "| Kiến trúc |")
    i = next(k for k, ln in enumerate(lines) if ln.startswith("| Kiến trúc |")) + 2
    while i < len(lines) and lines[i].startswith("|"):
        i += 1
    lines.insert(i, row)
    f.write_text("".join(lines))
```

Ghi một dòng vào bảng "So sánh kiến trúc (float)" trong `results.md`. Nếu kiến trúc này đã có dòng thì xóa dòng cũ (`if not ln.startswith(f"| {arch} |")`) rồi chèn dòng mới vào cuối bảng, nên chạy lại không bị trùng.

`model/train.py` (dòng 232–262):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", default=config.CHOSEN_ARCH,
                    help="tên trong net.ARCHS / net.OPT_ARCHS, hoặc 'all' (4 kiến trúc gốc)")
    ap.add_argument("--epochs", type=int, default=None,
                    help=f"mặc định {config.EPOCHS} (base) hoặc {config.OPT_EPOCHS} (opt)")
    ap.add_argument("--recipe", choices=["base", "opt"], default="base",
                    help="base = công thức gốc; opt = SGD+warmup+cosine, label smoothing, Cutout, đổi sáng")
    ap.add_argument("--teacher", default=None,
                    help="(tuỳ chọn) tên kiến trúc đã có checkpoint dùng làm mạng thầy, ví dụ E_opt_cnn")
    ap.add_argument("--kd-alpha", type=float, default=0.7, help="tỉ trọng phần bắt chước thầy (0..1)")
    ap.add_argument("--kd-temp", type=float, default=4.0, help="nhiệt độ làm 'mềm' xác suất của thầy")
    ap.add_argument("--extra-data", action="store_true",
                    help="(chỉ với --recipe opt) ghép thêm ảnh ImageNet CINIC-10 vào tập train "
                         "(tạo bằng prepare_cinic4.py); nên đặt tên lượt chạy dạng <arch>+cinic")
    ap.add_argument("--cifar-repeat", type=int, default=1, help="lặp ảnh train CIFAR k lần khi có --extra-data")
    ap.add_argument("--init", default=None,
                    help="tinh chỉnh: khởi tạo trọng số từ checkpoint của lượt chạy này (ví dụ E2_lite+cinic)")
    ap.add_argument("--lr", type=float, default=None, help=f"LR ban đầu (mặc định {config.OPT_LR})")
    ap.add_argument("--warmup", type=int, default=None, help=f"số epoch warmup (mặc định {config.OPT_WARMUP_EPOCHS})")
    ap.add_argument("--seed", type=int, default=config.SEED, help="hạt giống ngẫu nhiên (để chạy lặp nhiều seed)")
    ap.add_argument("--ema", type=float, default=0.0,
                    help="hệ số EMA trọng số, ví dụ 0.999 (0 = tắt, như cũ); chọn/lưu bản trung bình")
    ap.add_argument("--cutmix", type=float, default=0.0, help="xác suất áp CutMix cho mỗi batch (0 = tắt)")
    args = ap.parse_args()
    epochs = args.epochs or (config.OPT_EPOCHS if args.recipe == "opt" else config.EPOCHS)
    archs = list(net.ARCHS) if args.arch == "all" else [args.arch]
    for a in archs:
        train_one(a, epochs, args.recipe, args.teacher, args.kd_alpha, args.kd_temp,
                  args.extra_data, args.cifar_repeat, args.init, args.lr, args.warmup, args.seed,
                  args.ema, args.cutmix)
```

Đọc tham số dòng lệnh rồi gọi `train_one`. Một số tham số quan trọng: `--recipe opt`, `--extra-data` (ghép CINIC), `--cifar-repeat 2`, `--init` (tinh chỉnh), `--lr`, `--warmup`, `--seed`. Nếu không ghi `--epochs` thì dùng 30 (base) hoặc 100 (opt). `--arch all` chạy lần lượt 4 kiến trúc gốc.

---

## 6. `model/evaluate.py`

**Làm gì:** đánh giá chi tiết mô hình **số thực** trên 4.000 ảnh test: accuracy, accuracy từng lớp, ma trận nhầm lẫn, 16 ảnh đoán sai. File này cũng cung cấp hàm `load_model` mà nhiều file khác dùng lại.

**Chạy:** `python model/evaluate.py --arch B3c_c4x4_128+cinic_ft`. **Đầu ra:** `figures/confusion_<arch>.png`, `figures/errors_<arch>.png`, mục "Đánh giá chi tiết" trong `results.md`.

<details><summary>Phần đầu file <code>model/evaluate.py</code>: docstring và import (dòng 1–19), bấm để xem</summary>

```python
"""Ngày 6 – Đánh giá chi tiết mô hình float trên tập test.

Chạy:  python model/evaluate.py [--arch B_16_32_64]

Kết quả:
    model/figures/confusion_<arch>.png   ma trận nhầm lẫn (confusion matrix)
    model/figures/errors_<arch>.png      16 ảnh bị đoán sai
    model/results.md                     mục "Đánh giá chi tiết"
"""

import argparse

import numpy as np
import torch

import config
import data
import net
import report
```

</details>

`model/evaluate.py` (dòng 22–33):

```python
def load_model(arch):
    ckpt = torch.load(config.CKPT_DIR / f"{arch}.pt")
    model = net.build(arch)
    model.load_state_dict(ckpt["state_dict"])
    return model.eval()


@torch.no_grad()
def predict_all(model, x_uint8):
    """Dự đoán cho mảng ảnh (N, 32, 32, 3) uint8 -> nhãn (N,)."""
    x = torch.from_numpy(x_uint8).permute(0, 3, 1, 2).float() / 256.0
    return torch.cat([model(x[i:i + 500]).argmax(1) for i in range(0, len(x), 500)]).numpy()
```

- `load_model`: dựng lại kiến trúc bằng `net.build`, nạp trọng số đã lưu trong checkpoint, chuyển sang chế độ suy luận (`eval()`). Checkpoint chỉ lưu **trọng số**, không lưu cấu trúc mạng, nên phải dựng kiến trúc trước rồi mới đổ trọng số vào.
- `predict_all`: đổi cả mảng ảnh sang tensor `(N, 3, 32, 32)` chia 256 (đúng như lúc huấn luyện), chạy từng nhóm 500 ảnh cho đỡ tốn bộ nhớ, lấy `argmax` để ra nhãn dự đoán.

`model/evaluate.py` (dòng 36–56):

```python
def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sklearn.metrics import confusion_matrix

    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", default=config.CHOSEN_ARCH)
    arch = ap.parse_args().arch

    _, _, x_te, y_te = data.load_arrays()
    model = load_model(arch)
    pred = predict_all(model, x_te)
    acc = (pred == y_te).mean()
    cm = confusion_matrix(y_te, pred, labels=range(4))

    print(f"[{arch}] accuracy test: {acc:.4f}")
    print("Ma trận nhầm lẫn (hàng = nhãn thật, cột = dự đoán):")
    print("        " + " ".join(f"{c:>6s}" for c in config.CLASSES))
    for i, c in enumerate(config.CLASSES):
        print(f"{c:>6s}  " + " ".join(f"{v:6d}" for v in cm[i]))
```

- Đầu hàm `main`: nhập matplotlib ở chế độ `Agg` (vẽ hình ra file, không cần màn hình, chạy được trong WSL) và đọc tham số `--arch`. Nạp ảnh test và mô hình, dự đoán, tính accuracy.
- `confusion_matrix(y_te, pred)` (thư viện scikit-learn): ma trận 4×4, ô `[i, j]` = số ảnh có nhãn thật i mà mạng đoán là j. Đường chéo là số ảnh đoán đúng.
- In ra màn hình theo dạng bảng, hàng là nhãn thật, cột là dự đoán.

`model/evaluate.py` (dòng 58–82):

```python
    # Hình ma trận nhầm lẫn
    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(4.6, 4))
    ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(4), config.CLASSES), ax.set_yticks(range(4), config.CLASSES)
    ax.set_xlabel("Dự đoán (predicted)"), ax.set_ylabel("Nhãn thật (true)")
    for i in range(4):
        for j in range(4):
            ax.text(j, i, cm[i, j], ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else "black")
    ax.set_title(f"{arch} – test acc {acc * 100:.1f}%")
    fig.tight_layout()
    fig.savefig(config.FIG_DIR / f"confusion_{arch}.png", dpi=120)
    plt.close(fig)

    # 16 ảnh bị đoán sai
    wrong = np.flatnonzero(pred != y_te)[:16]
    fig, axes = plt.subplots(2, 8, figsize=(12, 3.6))
    for ax, i in zip(axes.flat, wrong):
        ax.imshow(x_te[i])
        ax.set_title(f"thật {config.CLASSES[y_te[i]]}\nđoán {config.CLASSES[pred[i]]}", fontsize=8)
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(config.FIG_DIR / f"errors_{arch}.png", dpi=120)
    plt.close(fig)
```

Vẽ ma trận nhầm lẫn thành hình (ô càng đậm càng nhiều ảnh) và vẽ 16 ảnh đầu tiên bị đoán sai kèm "thật … / đoán …". Xem ảnh sai giúp hiểu mạng nhầm vì sao, ví dụ ảnh mèo nằm ở tư thế giống chó.

`model/evaluate.py` (dòng 84–101):

```python
    # Ghi vào results.md
    per_class = cm.diagonal() / cm.sum(1)
    rows = "\n".join(f"| {c} | {per_class[i] * 100:.1f}% |" for i, c in enumerate(config.CLASSES))
    cm_rows = "\n".join(f"| **{c}** | " + " | ".join(str(v) for v in cm[i]) + " |"
                        for i, c in enumerate(config.CLASSES))
    off = cm.copy()
    np.fill_diagonal(off, 0)
    i, j = np.unravel_index(off.argmax(), off.shape)
    body = (f"Kiến trúc **{arch}**, accuracy test **{acc * 100:.2f}%**.\n\n"
            f"| Lớp | Accuracy |\n|---|---|\n{rows}\n\n"
            f"Ma trận nhầm lẫn (hàng = nhãn thật, cột = dự đoán):\n\n"
            f"| | " + " | ".join(config.CLASSES) + " |\n|---|---|---|---|---|\n" + cm_rows + "\n\n"
            f"Nhầm nhiều nhất: **{config.CLASSES[i]} → {config.CLASSES[j]}** ({off[i, j]} ảnh).\n\n"
            f"Hình: `figures/confusion_{arch}.png`, `figures/errors_{arch}.png`.")
    title = ("Đánh giá chi tiết (float)" if arch in config.BASELINE_ARCHS
             else f"Đánh giá chi tiết (float) – {arch}")
    report.update_section(title, body)
    print(f"Đã lưu hình vào {config.FIG_DIR} và cập nhật {config.RESULTS_FILE.name}")
```

- `cm.diagonal() / cm.sum(1)`: accuracy từng lớp = số ảnh đúng của lớp đó / tổng số ảnh của lớp đó (tổng theo hàng). Đây là recall của từng lớp.
- `np.fill_diagonal(off, 0)` xóa đường chéo, `argmax` tìm ô ngoài đường chéo lớn nhất, tức cặp nhầm lẫn nhiều nhất (với B3c là cat ↔ dog).
- Ghi kết quả vào `results.md` bằng `report.update_section`.

---

## 7. `model/quantize.py`

**Làm gì:** biến mạng **số thực** đã huấn luyện thành mạng **số nguyên** mà phần cứng tính được. Đây là bước quan trọng nhất để nối mô hình Python với FPGA.

**Chạy:** `python model/quantize.py --arch B3c_c4x4_128+cinic_ft`. **Đầu ra:** `qparams.npz` (dữ liệu cho máy đọc), `qparams.json` (bản người đọc được), mục "Lượng tử hoá" trong `results.md`.

Năm bước (đúng như docstring đầu file):
1. Gộp BatchNorm vào conv.
2. Hiệu chuẩn: chạy 2.000 ảnh để đo độ lớn activation từng tầng.
3. Chọn số bit phân số f (thang 2^-f) cho trọng số và activation từng tầng.
4. Làm tròn trọng số về int8/int16, bias về int32, tính lượng dịch bit (shift).
5. Kiểm tra accuracy số nguyên và so khớp từng bit giữa hai cách tính.

**Ý tưởng fixed-point:** một số thực v được lưu bằng số nguyên q sao cho v ≈ q × 2^-f. Ví dụ f = 7: v = 0,4 → q = round(0,4 × 128) = 51, đọc lại 51/128 = 0,398. f càng lớn càng chính xác, nhưng q càng lớn, có thể tràn số bit cho phép.

<details><summary>Phần đầu file <code>model/quantize.py</code>: docstring và import (dòng 1–29), bấm để xem</summary>

```python
"""Ngày 8–10 – Gộp BatchNorm và lượng tử hoá (quantization) về số nguyên 8 bit.

Chạy:  python model/quantize.py [--arch B_16_32_64]

Các bước:
  1. BN folding: gộp BatchNorm vào trọng số/bias của conv đứng trước -> mạng chỉ còn Conv, ReLU, Pool, Linear.
  2. Hiệu chuẩn (calibration): chạy 2000 ảnh train qua mạng float, đo độ lớn activation từng tầng.
  3. Chọn số bit phần lẻ (frac bits) là lũy thừa của 2 cho trọng số và activation từng tầng.
  4. Làm tròn trọng số về int8, bias về int32; tính lượng dịch bit (shift) mỗi tầng.
  5. Kiểm tra: accuracy số nguyên (golden_int.py) và so khớp từng bit với một cách tính thứ hai bằng PyTorch.

Kết quả:
  model/exports/export/qparams.npz    tham số số nguyên (golden_int.py và export.py đọc file này)
  model/exports/export/qparams.json   bản dễ đọc (frac bits, shift, khoảng giá trị)
  model/results.md            mục "Lượng tử hoá"
"""

import argparse
import json

import numpy as np
import torch
import torch.nn.functional as F

import config
import data
import evaluate
import golden_int
import report
```

</details>

`model/quantize.py` (dòng 31):

```python
PERCENTILE = 99.99      # bỏ 0,01% giá trị lớn bất thường khi chọn thang activation
```

`PERCENTILE = 99,99`: khi đo activation lớn nhất của một tầng, bỏ 0,01% giá trị lớn bất thường. Nếu chọn thang theo đúng giá trị lớn nhất, một vài điểm cực đoan sẽ làm thang quá thô cho tất cả các điểm còn lại.

`model/quantize.py` (dòng 34–65):

```python
def fold_bn(model):
    """Trả về list tầng float (numpy float64) sau khi gộp BN.

    BN (lúc suy luận):  y = gamma * (z - mean) / sqrt(var + eps) + beta,   z = W*x + b
    Đặt  k = gamma / sqrt(var + eps)   (mỗi kênh một số)
      ->  y = (k*W) * x + (k*(b - mean) + beta)
      ->  W' = k * W,   b' = k * (b - mean) + beta
    """
    mods = list(model.features)
    layers, i, idx = [], 0, 1
    while i < len(mods):
        conv = mods[i]
        w = conv.weight.detach().double().numpy()
        b = conv.bias.detach().double().numpy() if conv.bias is not None else np.zeros(w.shape[0])
        i += 1
        if isinstance(mods[i], torch.nn.BatchNorm2d):
            bn = mods[i]
            k = (bn.weight / torch.sqrt(bn.running_var + bn.eps)).detach().double().numpy()
            w = w * k[:, None, None, None]
            b = k * (b - bn.running_mean.detach().double().numpy()) + bn.bias.detach().double().numpy()
            i += 1
        i += 1                                    # bỏ qua ReLU (không có tham số)
        # MaxPool (nếu có) ngay sau ReLU. Kiến trúc gốc A–D: luôn có; VGGLite (E_...): có thể không.
        pool = i < len(mods) and isinstance(mods[i], torch.nn.MaxPool2d)
        if pool:
            i += 1
        layers.append({"name": f"conv{idx}", "type": "conv", "w": w, "b": b, "pool": pool})
        idx += 1
    fc = model.classifier
    layers.append({"name": "fc", "type": "linear",
                   "w": fc.weight.detach().double().numpy(), "b": fc.bias.detach().double().numpy()})
    return layers
```

**Bước 1 – gộp BN (BN folding).** Lúc suy luận, BN là một phép biến đổi tuyến tính với hằng số cố định:

y = γ·(z − μ)/√(σ² + ε) + β, trong đó z = W·x + b.

Đặt k = γ/√(σ² + ε) (mỗi kênh ra một số), thì y = (k·W)·x + (k·(b − μ) + β). Nghĩa là BN có thể "nhập" vào conv đứng trước: trọng số mới W' = k·W, bias mới b' = k·(b − μ) + β. Sau bước này mạng chỉ còn Conv, ReLU, Pool, Linear, **phần cứng không cần mạch BN**.

Trong code:
- `mods = list(model.features)`: danh sách tầng theo thứ tự (Conv, BN, ReLU, [Pool], Conv, ...). Biến `i` đi dọc danh sách này.
- `.double()`: tính bằng float64 cho chính xác.
- `k[:, None, None, None]`: biến k từ vector `(c_out,)` thành `(c_out, 1, 1, 1)` để nhân được với trọng số `(c_out, c_in, 3, 3)`, mỗi kênh ra nhân một hệ số riêng (cơ chế broadcast của NumPy).
- `i += 1` bỏ qua ReLU (không có tham số). Kiểm tra tầng sau có phải MaxPool không, lưu cờ `pool` (conv4 của B3c có `pool = False`).
- Cuối cùng thêm tầng FC (không có BN nên giữ nguyên).

Kết quả là danh sách các tầng dạng dict `{"name", "type", "w", "b", "pool"}`, các bước sau chỉ làm việc với danh sách này.

`model/quantize.py` (dòng 68–81):

```python
def float_forward(layers, x):
    """Chạy mạng đã gộp BN bằng số thực. x: tensor (N,3,32,32) float64.
    Trả về logits và list activation sau ReLU (trước pool) của từng tầng conv."""
    acts = []
    for L in layers:
        w, b = torch.from_numpy(L["w"]), torch.from_numpy(L["b"])
        if L["type"] == "conv":
            x = F.relu(F.conv2d(x, w, b, padding=1))
            acts.append(x)
            if L.get("pool", True):
                x = F.max_pool2d(x, 2)
        else:
            x = torch.flatten(x, 1) @ w.T + b
    return x, acts
```

Chạy mạng đã gộp BN bằng số thực (dùng các hàm `F.conv2d`, `F.relu`, `F.max_pool2d` của PyTorch). Dùng ở hàm `main` để kiểm tra mạng sau khi gộp cho ra **cùng logit** với mạng gốc (sai khác chỉ cỡ 10^-13, do làm tròn số thực).

`model/quantize.py` (dòng 84–96):

```python
def calib_amax(layers, x):
    """Phân vị PERCENTILE của activation sau ReLU từng tầng conv, tính lần lượt từng tầng và bỏ ngay
    activation của tầng trước (cho cùng kết quả như giữ tất cả, nhưng tốn ít RAM hơn nhiều với mạng lớn)."""
    out = []
    with torch.no_grad():
        for L in layers:
            if L["type"] != "conv":
                break
            y = F.relu(F.conv2d(x, torch.from_numpy(L["w"]), torch.from_numpy(L["b"]), padding=1))
            out.append(float(np.percentile(y.numpy(), PERCENTILE)))
            x = F.max_pool2d(y, 2) if L.get("pool", True) else y
            del y
    return out
```

**Bước 2 – hiệu chuẩn (calibration).** Cho 2.000 ảnh train đi qua từng tầng, sau mỗi tầng conv + ReLU lấy giá trị phân vị 99,99% của activation (gọi là `a_max`). Đây là "giá trị lớn nhất thực tế" của tầng đó, dùng để chọn thang đầu ra. Tính lần lượt từng tầng và xóa kết quả tầng trước (`del y`) để tiết kiệm RAM.

`model/quantize.py` (dòng 99–101):

```python
def frac_bits_for(max_abs, q_max):
    """Số bit phần lẻ f lớn nhất sao cho max_abs * 2^f <= q_max (càng lớn càng chính xác)."""
    return int(np.floor(np.log2(q_max / max_abs)))
```

**Hàm chọn thang.** Tìm f lớn nhất sao cho `max_abs × 2^f ≤ q_max`, tức giá trị lớn nhất sau khi nhân 2^f vẫn vừa số bit cho phép. Công thức: f = ⌊log₂(q_max / max_abs)⌋.

Ví dụ: trọng số lớn nhất của một tầng là 0,9 và dùng int8 (q_max = 127). log₂(127/0,9) = 7,14 → f = 7. Kiểm tra: 0,9 × 128 = 115 ≤ 127, vừa. Nếu lấy f = 8 thì 0,9 × 256 = 230 > 127, tràn.

Vì thang luôn là 2^-f (lũy thừa của 2), mọi phép đổi thang trên phần cứng chỉ là **dịch bit**, không cần bộ nhân hay bộ chia.

`model/quantize.py` (dòng 104–130):

```python
def quantize(layers, calib_x, conv1_bits=8):
    """calib_x: tensor ảnh float (N,3,32,32). Trả về list tầng số nguyên + thông tin.
    conv1_bits=16: riêng tầng đầu dùng trọng số int16 (chỉ vài trăm trọng số; DSP48E1 nhân 25x18 bit
    nên int16 x uint8 vẫn vừa 1 DSP). Dùng khi gộp BN làm trọng số conv1 quá lớn -> fw nhỏ, sai số lớn."""
    a_maxes = calib_amax(layers, calib_x.double())
    q_layers, f_in = [], 8                                   # ảnh vào: pixel/256 -> 8 bit phần lẻ
    for i, L in enumerate(layers):
        wbits = conv1_bits if i == 0 else 8
        w_max = 2 ** (wbits - 1) - 1                         # 127 (int8) hoặc 32767 (int16)
        fw = frac_bits_for(np.abs(L["w"]).max(), w_max)
        wq = np.clip(np.round(L["w"] * 2.0 ** fw), -w_max - 1, w_max)
        wq = wq.astype(np.int8 if wbits == 8 else np.int16)
        f_acc = f_in + fw
        bq = np.round(L["b"] * 2.0 ** f_acc).astype(np.int64)
        assert np.abs(bq).max() < 2 ** 31, "bias tràn int32"
        q = {"name": L["name"], "type": L["type"], "f_in": f_in, "fw": fw, "f_acc": f_acc,
             "w": wq, "b": bq.astype(np.int32)}
        if wbits != 8:
            q["wbits"] = wbits                               # thiếu khoá này = int8 (tương thích file cũ)
        if L["type"] == "conv":
            a_max = a_maxes[i]
            f_out = frac_bits_for(a_max, 255)
            q.update(f_out=f_out, shift=f_acc - f_out, a_max=a_max, pool=bool(L.get("pool", True)))
            assert q["shift"] > 0
            f_in = f_out
        q_layers.append(q)
    return q_layers
```

**Bước 3–4 – lượng tử hóa từng tầng.** Biến `f_in` theo dõi số bit phân số của dữ liệu đi vào tầng hiện tại. Tầng đầu `f_in = 8` vì ảnh vào là pixel/256.

Với mỗi tầng:
1. `wbits`: 16 cho conv1 nếu `conv1_bits=16`, các tầng khác 8. `w_max` = 127 (int8) hoặc 32.767 (int16).
2. `fw = frac_bits_for(max|W|, w_max)`: thang của trọng số tầng này.
3. `wq = round(W × 2^fw)`, kẹp trong khoảng cho phép. Đây là **trọng số số nguyên** sẽ nạp vào phần cứng.
4. `f_acc = f_in + fw`: khi nhân x (thang 2^-f_in) với W (thang 2^-fw), tích có thang 2^-(f_in + fw). Tổng tích lũy (accumulator) mang thang này.
5. `bq = round(b × 2^f_acc)`: bias phải cùng thang với tổng tích lũy thì mới cộng thẳng vào được. Kiểm tra bias không tràn int32.
6. Với tầng conv: chọn thang đầu ra `f_out` sao cho `a_max × 2^f_out ≤ 255` (activation là uint8 không dấu, 0–255). Lượng dịch `shift = f_acc − f_out`: đổi tổng tích lũy từ thang 2^-f_acc về thang 2^-f_out bằng cách dịch phải `shift` bit.
7. `f_in = f_out`: đầu ra tầng này là đầu vào tầng sau.

Áp vào B3c (lấy từ `model/exports/export_B3c_c4x4_128+cinic_ft/README.md`):

| Tầng | f_in | fw | f_acc = f_in + fw | f_out | shift = f_acc − f_out |
|---|---|---|---|---|---|
| conv1 (int16) | 8 | 11 | 19 | 4 | 15 |
| conv2 | 4 | 6 | 10 | 5 | 5 |
| conv3 | 5 | 7 | 12 | 6 | 6 |
| conv4 | 6 | 7 | 13 | 6 | 7 |
| fc | 6 | 8 | 14 | – | – |

**Vì sao conv1 dùng int16?** Ảnh vào chưa chuẩn hóa nên khi gộp BN, hệ số k của tầng đầu lớn, làm trọng số conv1 sau gộp lớn (giá trị tuyệt đối lớn nhất nằm trong khoảng 8–16, suy ra từ fw = 11 với int16). Nếu dùng int8 thì fw chỉ còn khoảng 3, tức bước làm tròn 1/8 = 0,125, nhiều trọng số nhỏ bị làm tròn về 0 và mạng sai nhiều. Dùng int16 thì fw = 11, bước làm tròn 1/2048. Conv1 chỉ có 432 trọng số nên tốn thêm rất ít bộ nhớ (432 byte). Bộ nhân DSP48E1 của chip nhân được 25 bit × 18 bit, nên int16 × uint8 vẫn vừa một DSP.

FC không có shift: logit giữ nguyên ở int32, phần cứng chỉ cần so sánh 4 số để tìm argmax.

`model/quantize.py` (dòng 133–144):

```python
def save_qparams(q_layers, arch, out_dir=config.EXPORT_DIR):
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = {"arch": arch, "input": "pixel uint8, f=8 (x = pixel/256), thứ tự kênh R,G,B",
            "layers": [{k: v for k, v in q.items() if k not in ("w", "b")} for q in q_layers]}
    arrays = {}
    for i, q in enumerate(q_layers):
        arrays[f"w{i}"], arrays[f"b{i}"] = q["w"], q["b"]
        meta["layers"][i].update(w_shape=list(q["w"].shape),
                                 w_range=[int(q["w"].min()), int(q["w"].max())],
                                 b_range=[int(q["b"].min()), int(q["b"].max())])
    np.savez(out_dir / "qparams.npz", meta=json.dumps(meta), **arrays)
    (out_dir / "qparams.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
```

Lưu kết quả ra 2 file:
- `qparams.npz`: các mảng trọng số `w0, b0, w1, b1, ...` và một chuỗi JSON `meta` chứa f_in, fw, shift... của từng tầng. `golden_int.py` và `export.py` đọc file này.
- `qparams.json`: chỉ phần meta, có thêm khoảng giá trị (min, max) của trọng số và bias, để người đọc kiểm tra.

`model/quantize.py` (dòng 147–161):

```python
def torch_int_forward(q_layers, x_uint8):
    """Cách tính thứ hai (độc lập với golden_int.py) bằng conv2d của PyTorch trên float64.
    Số nguyên < 2^53 biểu diễn chính xác trong float64 -> kết quả phải trùng từng bit."""
    x = torch.from_numpy(x_uint8).permute(0, 3, 1, 2).double()
    for q in q_layers:
        w, b = torch.from_numpy(q["w"].astype(np.float64)), torch.from_numpy(q["b"].astype(np.float64))
        if q["type"] == "conv":
            acc = F.conv2d(x, w, b, padding=1)
            s = q["shift"]
            x = torch.floor((acc + 2 ** (s - 1)) / 2 ** s).clamp(0, 255)
            if q.get("pool", True):
                x = F.max_pool2d(x, 2)
        else:
            x = torch.flatten(x, 1) @ w.T + b
    return x.numpy().astype(np.int64)
```

**Cách tính thứ hai** của mạng số nguyên, viết độc lập với `golden_int.py`, dùng `F.conv2d` của PyTorch trên float64. Số nguyên nhỏ hơn 2^53 biểu diễn chính xác trong float64, nên nếu cả hai cách cho ra cùng từng bit thì có thể tin `golden_int.py` không có lỗi lập trình. `torch.floor((acc + 2^(s-1)) / 2^s)` chính là phép dịch phải có làm tròn, viết dưới dạng chia.

`model/quantize.py` (dòng 164–185):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", default=config.CHOSEN_ARCH)
    ap.add_argument("--conv1-bits", type=int, choices=[8, 16], default=None,
                    help="số bit trọng số của tầng conv1 (mặc định: 16 nếu tên có +cinic, còn lại 8)")
    args = ap.parse_args()
    arch = args.arch
    out_dir = config.export_dir_for(arch)        # A–D: model/exports/export/ ; kiến trúc mới: model/exports/export_<arch>/

    model = evaluate.load_model(arch)
    x_tr, _, x_te, y_te = data.load_arrays()
    to_t = lambda a: torch.from_numpy(a).permute(0, 3, 1, 2).double() / 256.0

    # 1) Gộp BN, kiểm tra mạng gộp cho kết quả như mạng gốc
    layers = fold_bn(model)
    with torch.no_grad():
        ref = torch.cat([model(to_t(x_te[i:i + 500]).float()) for i in range(0, 4000, 500)]).double()
        # chạy từng nhóm 500 ảnh: mạng lớn (E, E2…) chạy cả 4.000 ảnh float64 một lúc sẽ hết RAM
        fold = torch.cat([float_forward(layers, to_t(x_te[i:i + 500]))[0] for i in range(0, 4000, 500)])
    diff = (ref - fold).abs().max().item()
    acc_float = (fold.argmax(1).numpy() == y_te).mean()
    print(f"[1] BN folding: sai khác logit lớn nhất {diff:.2e}, accuracy float {acc_float:.4f}")
```

Phần `main`:
- `export_dir_for(arch)`: với B3c là `model/exports/export_B3c_c4x4_128+cinic_ft/`.
- `to_t`: đổi ảnh uint8 sang tensor float64 chia 256.
- **Kiểm tra bước 1:** chạy 4.000 ảnh test qua mạng gốc (`ref`) và qua mạng đã gộp BN (`fold`), in sai khác logit lớn nhất (phải rất nhỏ) và accuracy số thực.

`model/quantize.py` (dòng 187–199):

```python
    # 2–4) Hiệu chuẩn + lượng tử hoá
    rng = np.random.default_rng(config.SEED)
    calib = to_t(x_tr[rng.choice(len(x_tr), 2000, replace=False)])
    # không ghi --conv1-bits: bản dùng CINIC (+cinic...) mặc định int16 như lúc kiểm chứng, còn lại int8
    conv1_bits = args.conv1_bits or (16 if "+cinic" in arch else 8)
    q_layers = quantize(layers, calib, conv1_bits)
    save_qparams(q_layers, arch, out_dir)
    print("[2-4] Tham số từng tầng:")
    for q in q_layers:
        extra = (f"f_out {q['f_out']:2d} shift {q['shift']:2d}{' +pool' if q['pool'] else ''}"
                 if q["type"] == "conv" else "(logit int32)")
        wb = f" (int{q['wbits']})" if "wbits" in q else ""
        print(f"   {q['name']:6s} f_in {q['f_in']:2d} fw {q['fw']:2d}{wb} -> {extra}")
```

- Chọn ngẫu nhiên 2.000 ảnh train (cố định theo seed) làm dữ liệu hiệu chuẩn. Dùng ảnh train chứ không dùng ảnh test để không "nhìn trộm" đề thi.
- `conv1_bits`: nếu không ghi `--conv1-bits` thì mô hình có `+cinic` trong tên dùng 16, còn lại dùng 8.
- Gọi `quantize`, lưu file, in bảng tham số từng tầng.

`model/quantize.py` (dòng 201–209):

```python
    # 5) Kiểm tra
    gl = golden_int.load_qparams(out_dir / "qparams.npz")
    acc_int, pred_int = golden_int.accuracy(gl, x_te, y_te)
    logits_g = np.concatenate([golden_int.infer(x_te[i:i + 500], gl) for i in range(0, 4000, 500)])
    logits_t = np.concatenate([torch_int_forward(q_layers, x_te[i:i + 500]) for i in range(0, 4000, 500)])
    bit_exact = np.array_equal(logits_g, logits_t)
    agree = (pred_int == fold.argmax(1).numpy()).mean()
    print(f"[5] accuracy số nguyên {acc_int:.4f} (float {acc_float:.4f}, chênh {(acc_int - acc_float) * 100:+.2f} điểm %)")
    print(f"    golden_int.py và PyTorch trùng từng bit: {bit_exact}; trùng dự đoán với float: {agree * 100:.1f}%")
```

**Bước 5 – kiểm tra:**
- `acc_int`: accuracy của golden model số nguyên trên 4.000 ảnh test. Với B3c: 87,60% (số thực 87,67%).
- `bit_exact`: logit từ `golden_int.py` và từ `torch_int_forward` có trùng **từng bit** cho cả 4.000 ảnh không. Phải là `True`.
- `agree`: tỉ lệ ảnh mà mạng số nguyên và mạng số thực đoán cùng một lớp.

`model/quantize.py` (dòng 211–227):

```python
    rows = "\n".join(
        f"| {q['name']} | {q['f_in']} | {q['fw']} | {q.get('f_out', '–')} | {q.get('shift', '–')} | "
        f"{list(q['w'].shape)} | [{q['w'].min()}, {q['w'].max()}] |" for q in q_layers)
    w_note = "int8" if conv1_bits == 8 else "int8 (riêng conv1: int16)"
    body = (f"Kiến trúc **{arch}**. Trọng số {w_note}, activation uint8, bias/tổng tích luỹ int32, "
            f"thang là lũy thừa của 2 (theo từng tầng).\n\n"
            f"| Bước | Kết quả |\n|---|---|\n"
            f"| BN folding – sai khác logit lớn nhất | {diff:.1e} |\n"
            f"| Accuracy float (sau gộp BN) | {acc_float * 100:.2f}% |\n"
            f"| Accuracy số nguyên (golden model) | {acc_int * 100:.2f}% |\n"
            f"| Chênh lệch (số nguyên − float) | {(acc_int - acc_float) * 100:+.2f} điểm % |\n"
            f"| Trùng dự đoán float ↔ số nguyên | {agree * 100:.1f}% |\n"
            f"| golden_int.py ↔ PyTorch trùng từng bit | {'Có' if bit_exact else 'KHÔNG'} |\n\n"
            f"| Tầng | f_in | fw | f_out | shift | Kích thước W | Khoảng W (số nguyên) |\n|---|---|---|---|---|---|---|\n{rows}")
    title = "Lượng tử hoá (int8)" if arch in config.BASELINE_ARCHS else f"Lượng tử hoá (int8) – {arch}"
    report.update_section(title, body)
    print(f"Đã lưu {out_dir / 'qparams.npz'} và cập nhật results.md")
```

Ghi bảng tổng kết vào `results.md`: sai khác khi gộp BN, accuracy số thực và số nguyên, chênh lệch, kết quả so khớp từng bit, và bảng f_in / fw / f_out / shift của từng tầng.

---

## 8. `model/golden_int.py`

**Làm gì:** chạy mạng **chỉ bằng số nguyên** (nhân, cộng, dịch bit, so sánh), đúng như phần cứng sẽ làm. Đây là **"đáp án chuẩn"**: mạch RTL phải cho ra kết quả giống hệt file này **từng bit**, ở từng tầng.

**Chạy:** `python model/golden_int.py --arch B3c_c4x4_128+cinic_ft` → accuracy số nguyên và khoảng giá trị đầu ra từng tầng của ảnh test đầu tiên.

`model/golden_int.py` (dòng 1–30):

```python
"""Ngày 11 – Mô hình tham chiếu chỉ dùng số nguyên (golden model).

Đây là "đáp án chuẩn" cho phần cứng: RTL phải cho ra KẾT QUẢ GIỐNG HỆT TỪNG BIT với file này.
Chỉ dùng NumPy và số nguyên: nhân, cộng, dịch bit, so sánh. Không có số thực nào.

Quy ước số (fixed-point):
    Một số thực v được lưu bằng số nguyên q với  v ≈ q × 2^(-f)   (f = số bit phần lẻ, "frac bits")
    Ảnh vào:      q = pixel (uint8 0..255),         f = 8      (v = pixel/256)
    Trọng số:     int8  (-128..127),                f = fw     (riêng mỗi tầng)
    Bias:         int32,                             f = f_in + fw  (cùng thang với tổng tích luỹ)
    Activation:   uint8 (0..255) sau ReLU,           f = f_out  (riêng mỗi tầng)

Một tầng conv (cho mỗi kênh ra o, vị trí h, w):
    acc  = Σ_{c, ky, kx} Wq[o, c, ky, kx] × xq[c, h+ky-1, w+kx-1]  +  bq[o]     (số nguyên 32 bit)
    y    = (acc + 2^(s-1)) >> s          với s = f_in + fw - f_out   (dịch phải = chia 2^s, làm tròn)
    y    = min(max(y, 0), 255)           (ReLU + bão hoà về 8 bit không dấu)
    sau đó MaxPool 2x2: lấy max của mỗi ô 2x2 (nếu tầng có pool; kiến trúc VGGLite có tầng không pool).
Tầng Linear cuối: logit = Σ Wq × xq + bq (int32), lớp dự đoán = argmax(logit).

Chạy:  python model/golden_int.py      -> accuracy số nguyên trên tập test
(cần model/exports/export/qparams.npz, tạo bởi: python model/quantize.py)
"""

import json

import numpy as np

import config

QPARAMS_FILE = config.EXPORT_DIR / "qparams.npz"
```

Docstring đầu file (dòng 6–18) là bản tóm tắt toàn bộ phép tính phần cứng phải làm. Nên đọc kỹ đoạn này trước khi viết RTL. File chỉ import NumPy và `config`, không dùng PyTorch, đúng tinh thần "chỉ số nguyên". `QPARAMS_FILE` là đường dẫn mặc định cho 4 kiến trúc gốc, các kiến trúc khác truyền đường dẫn riêng.

`model/golden_int.py` (dòng 33–40):

```python
def load_qparams(path=QPARAMS_FILE):
    """Đọc tham số số nguyên. Trả về list các tầng (dict)."""
    d = np.load(path)
    meta = json.loads(str(d["meta"]))
    layers = []
    for i, m in enumerate(meta["layers"]):
        layers.append({**m, "w": d[f"w{i}"].astype(np.int64), "b": d[f"b{i}"].astype(np.int64)})
    return layers
```

Đọc `qparams.npz`: lấy meta (JSON) và các mảng trọng số. `astype(np.int64)` đổi mọi thứ sang số nguyên 64 bit để khi nhân cộng trong Python chắc chắn không tràn. Phần cứng dùng int32 cho tổng tích lũy, và `quantize.py` đã kiểm tra là đủ.

`model/golden_int.py` (dòng 43–47):

```python
def requant_relu(acc, shift):
    """Dịch phải có làm tròn, rồi ReLU + bão hoà về 0..255."""
    if shift > 0:
        acc = (acc + (1 << (shift - 1))) >> shift   # >> trên số âm của NumPy là dịch số học (giữ dấu)
    return np.clip(acc, 0, 255)
```

**Đổi tổng tích lũy về uint8 (requantize) + ReLU.** Đây là phép tính phần cứng làm sau mỗi tầng conv:
1. `acc + (1 << (shift − 1))`: cộng một nửa của 2^shift để **làm tròn** đến số gần nhất thay vì cắt bỏ phần lẻ.
2. `>> shift`: dịch phải `shift` bit, tức chia cho 2^shift. Với số âm, NumPy dịch số học (giữ bit dấu), tương đương làm tròn xuống. RTL cũng phải dùng dịch số học (`>>>` trong Verilog với số có dấu).
3. `np.clip(acc, 0, 255)`: số âm thành 0 (đây chính là **ReLU**), số lớn hơn 255 thành 255 (**bão hòa**, không để tràn 8 bit).

Ví dụ conv1 (shift = 15):
- acc = 1.234.567 → (1.234.567 + 16.384) >> 15 = 1.250.951 / 32.768 = 38,17 → **38**.
- acc = −50.000 → (−50.000 + 16.384) >> 15 = −33.616 / 32.768 = −1,03, làm tròn xuống thành −2 → clip → **0**.

`model/golden_int.py` (dòng 50–60):

```python
def conv3x3_int(x, w, b):
    """x: (N, C, H, W) int64, w: (O, C, 3, 3), b: (O,)  ->  acc (N, O, H, W) int64. Padding 1 bằng số 0."""
    n, c, h, wd = x.shape
    xp = np.zeros((n, c, h + 2, wd + 2), dtype=np.int64)
    xp[:, :, 1:-1, 1:-1] = x
    acc = np.zeros((n, w.shape[0], h, wd), dtype=np.int64)
    for ky in range(3):
        for kx in range(3):
            patch = xp[:, :, ky:ky + h, kx:kx + wd]                 # (N, C, H, W)
            acc += np.einsum("nchw,oc->nohw", patch, w[:, :, ky, kx])
    return acc + b[None, :, None, None]
```

**Tích chập 3×3 bằng số nguyên.**
- `xp`: ảnh được đệm thêm 1 hàng/cột số 0 ở mỗi cạnh (padding 1). Kích thước `(N, C, H+2, W+2)`.
- Vòng lặp qua 9 vị trí `(ky, kx)` của bộ lọc. Với mỗi vị trí, `patch` là toàn bộ ảnh dịch đi `(ky, kx)`, rồi nhân với trọng số tại vị trí đó và cộng dồn vào `acc`.
- `np.einsum("nchw,oc->nohw", patch, w[:, :, ky, kx])`: với mỗi ảnh n, kênh ra o, điểm (h, w), tính tổng theo kênh vào c của `patch[n,c,h,w] × w[o,c]`. Đây là cách viết gọn của vòng lặp tổng.
- Sau 9 lần cộng, mỗi điểm đầu ra có đủ `C × 9` phép nhân–cộng, đúng công thức acc = Σ W·x. Cuối cùng cộng bias.

Phần cứng sẽ tính đúng phép tính này nhưng theo thứ tự khác (từng điểm một, mỗi chu kỳ vài phép nhân). Vì phép cộng số nguyên có tính giao hoán và không làm tròn, **thứ tự cộng không ảnh hưởng kết quả**, nên RTL vẫn khớp từng bit.

`model/golden_int.py` (dòng 63–65):

```python
def maxpool2(x):
    n, c, h, w = x.shape
    return x.reshape(n, c, h // 2, 2, w // 2, 2).max(axis=(3, 5))
```

MaxPool 2×2: `reshape` tách mỗi chiều cao/rộng thành (nửa, 2), rồi lấy max theo 2 trục kích thước 2. Kết quả là max của mỗi ô 2×2 không chồng nhau.

`model/golden_int.py` (dòng 68–84):

```python
def infer(images_uint8, layers, keep=False):
    """images_uint8: (N, 32, 32, 3) uint8.  Trả về logits int64 (N, 4)
    và (nếu keep=True) danh sách đầu ra từng tầng để làm vector kiểm thử cho RTL."""
    x = images_uint8.astype(np.int64).transpose(0, 3, 1, 2)          # NHWC -> NCHW
    trace = [("input", x)]
    for L in layers:
        if L["type"] == "conv":
            acc = conv3x3_int(x, L["w"], L["b"])
            x = requant_relu(acc, L["shift"])
            if L.get("pool", True):              # qparams cũ (A–D) không có khoá "pool": luôn pool
                x = maxpool2(x)
            trace.append((L["name"], x))
        else:                                                         # linear
            flat = x.reshape(len(x), -1)                              # thứ tự (kênh, hàng, cột)
            x = flat @ L["w"].T + L["b"]
            trace.append((L["name"], x))
    return (x, trace) if keep else x
```

**Suy luận toàn mạng:**
- Ảnh vào dạng `(N, 32, 32, 3)` (cao, rộng, kênh), `transpose(0, 3, 1, 2)` đổi thành `(N, 3, 32, 32)` (kênh trước). Pixel giữ nguyên 0–255, không chia gì (vì đã quy ước f = 8).
- Với tầng conv: tích chập → requantize + ReLU → MaxPool nếu tầng có pool (conv4 của B3c không pool).
- Với tầng FC: `reshape(len(x), -1)` duỗi phẳng theo thứ tự (kênh, hàng, cột), giống `torch.flatten`. Rồi nhân ma trận với trọng số FC và cộng bias, ra 4 logit int32.
- `keep=True`: lưu lại đầu ra của từng tầng (`trace`). `export.py` dùng danh sách này để làm vector kiểm thử cho RTL.

`model/golden_int.py` (dòng 87–90):

```python
def accuracy(layers, x_uint8, y, batch=500):
    preds = np.concatenate([infer(x_uint8[i:i + batch], layers).argmax(1)
                            for i in range(0, len(x_uint8), batch)])
    return (preds == y).mean(), preds
```

Chạy suy luận theo nhóm 500 ảnh, lấy argmax làm lớp dự đoán, so với nhãn thật để ra accuracy.

`model/golden_int.py` (dòng 93–106):

```python
def main():
    import argparse
    import data
    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", default=config.CHOSEN_ARCH,
                    help="đọc qparams.npz của kiến trúc này (A–D: model/exports/export/, khác: model/exports/export_<arch>/)")
    arch = ap.parse_args().arch
    _, _, x_te, y_te = data.load_arrays()
    layers = load_qparams(config.export_dir_for(arch) / "qparams.npz")
    acc, _ = accuracy(layers, x_te, y_te)
    print(f"Golden model số nguyên – accuracy test: {acc:.4f}")
    _, trace = infer(x_te[:1], layers, keep=True)
    for name, t in trace:
        print(f"  {name:8s} shape {str(t.shape[1:]):14s} min {t.min():8d} max {t.max():8d}")
```

Chạy trực tiếp file: in accuracy số nguyên trên tập test và khoảng giá trị (min, max) đầu ra từng tầng của ảnh test đầu tiên. Các tầng conv phải nằm trong 0–255.

---

## 9. `model/export.py`

**Làm gì:** ghi tham số số nguyên ra file `.mem` (mỗi dòng một số hex) để Verilog đọc bằng `$readmemh`, và tạo **vector kiểm thử**: 20 ảnh test kèm đầu ra đúng của từng tầng, để testbench RTL so sánh.

**Chạy:** `python model/export.py --arch B3c_c4x4_128+cinic_ft`. **Đầu ra** (trong `model/exports/export_<arch>/`): `weights/`, `testvec/`, `README.md`.

<details><summary>Phần đầu file <code>model/export.py</code>: docstring và import (dòng 1–29), bấm để xem</summary>

```python
"""Ngày 12 – Xuất tham số số nguyên và vector kiểm thử cho RTL (Verilog).

Chạy:  python model/export.py [--n 20]

Định dạng .mem: mỗi dòng 1 số ở hệ 16 (hex), dạng bù 2 (two's complement), đọc bằng $readmemh trong Verilog.
    int8  -> 2 chữ số hex   (ví dụ -3 -> "fd")
    uint8 -> 2 chữ số hex   (ví dụ 200 -> "c8")
    int32 -> 8 chữ số hex   (ví dụ -5 -> "fffffffb")

Thứ tự phần tử (rất quan trọng khi viết RTL):
    trọng số conv  W[o][c][ky][kx]   (kênh ra, kênh vào, hàng, cột của bộ lọc)
    trọng số fc    W[o][k]           k = c*16 + h*4 + w  (giống torch.flatten)
    ảnh / feature  X[c][h][w]        (kênh, hàng, cột)

Kết quả trong model/exports/export/:
    weights/<tầng>_w.mem, weights/<tầng>_b.mem
    testvec/img<i>_input.mem, img<i>_conv1.mem, ..., img<i>_fc.mem  (đầu ra từng tầng)
    testvec/labels.csv           nhãn thật, dự đoán của golden model
    README.md                    mô tả các tầng, shift, kích thước
"""

import argparse
import json

import numpy as np

import config
import data
import golden_int
```

</details>

`model/export.py` (dòng 32–40):

```python
def to_hex(arr, bits):
    """Mảng số nguyên -> list chuỗi hex bù 2 với số bit cho trước."""
    mask = (1 << bits) - 1
    width = bits // 4
    return [format(int(v) & mask, f"0{width}x") for v in np.asarray(arr).ravel()]


def write_mem(path, arr, bits):
    path.write_text("\n".join(to_hex(arr, bits)) + "\n")
```

- `to_hex(arr, bits)`: đổi mỗi số nguyên sang chuỗi hex **bù 2** với số bit cho trước. `int(v) & mask` với `mask = 2^bits − 1` giữ lại đúng `bits` bit thấp, đây chính là biểu diễn bù 2 của số âm. Ví dụ: −3 với 8 bit → `-3 & 0xFF = 253` → `"fd"`. Với 16 bit → `"fffd"`. `width = bits // 4` là số chữ số hex (4 bit một chữ số).
- `ravel()` duỗi mảng nhiều chiều thành một dãy theo thứ tự hàng (chiều cuối thay đổi nhanh nhất). Với trọng số conv `(o, c, ky, kx)` thì thứ tự trong file là `W[o][c][ky][kx]`.
- `write_mem`: ghi mỗi số một dòng.

`model/export.py` (dòng 43–54):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20, help="số ảnh test làm vector kiểm thử")
    ap.add_argument("--arch", default=config.CHOSEN_ARCH,
                    help="A–D: ghi vào model/exports/export/ ; kiến trúc mới: model/exports/export_<arch>/")
    args = ap.parse_args()
    n, out_dir = args.n, config.export_dir_for(args.arch)

    layers = golden_int.load_qparams(out_dir / "qparams.npz")
    wdir, tdir = out_dir / "weights", out_dir / "testvec"
    wdir.mkdir(parents=True, exist_ok=True)
    tdir.mkdir(parents=True, exist_ok=True)
```

Đọc tham số của kiến trúc được chọn, tạo thư mục `weights/` và `testvec/`.

`model/export.py` (dòng 56–71):

```python
    # 1) Trọng số và bias
    _, _, x_te, y_te = data.load_arrays()
    logits, trace = golden_int.infer(x_te[:n], layers, keep=True)
    out_shape = {name: list(t.shape[1:]) for name, t in trace}
    lines = []
    for L in layers:
        wbits = L.get("wbits", 8)                     # int8 mặc định; conv1 có thể là int16
        write_mem(wdir / f"{L['name']}_w.mem", L["w"], wbits)
        write_mem(wdir / f"{L['name']}_b.mem", L["b"], 32)
        shift = L.get("shift", "–")
        pool = ("có" if L.get("pool", True) else "không") if L["type"] == "conv" else "–"
        lines.append(f"| {L['name']} | {L['type']} | {list(L['w'].shape)} | int{wbits} | {L['w'].size} | {len(L['b'])} | "
                     f"{L['f_in']} | {L['fw']} | {L.get('f_out', '–')} | {shift} | {pool} | "
                     f"{out_shape[L['name']]} |")
    last_conv = [t for name, t in trace if name.startswith("conv")][-1]
    c_last, h_last, w_last = last_conv.shape[1:]
```

- Chạy golden model cho `n` ảnh test đầu với `keep=True` để có đầu ra từng tầng.
- Với mỗi tầng, ghi 2 file: `<tầng>_w.mem` (trọng số, int8 hoặc int16 cho conv1 của B3c) và `<tầng>_b.mem` (bias, int32).
- Đồng thời chuẩn bị các dòng cho bảng mô tả trong README (kích thước, số bit, f, shift, có pool không, kích thước đầu ra).
- `last_conv`: lấy kích thước đầu ra conv cuối (B3c: 128×4×4) để ghi đúng công thức thứ tự đầu vào FC: `k = c·16 + h·4 + w`.

`model/export.py` (dòng 73–81):

```python
    # 2) Vector kiểm thử: n ảnh đầu của tập test
    pred = logits.argmax(1)
    for name, t in trace:
        bits = 32 if name == "fc" else 8
        for i in range(n):
            write_mem(tdir / f"img{i:02d}_{name}.mem", t[i], bits)
    csv = ["index,label,label_name,pred,pred_name"] + [
        f"{i},{y_te[i]},{config.CLASSES[y_te[i]]},{pred[i]},{config.CLASSES[pred[i]]}" for i in range(n)]
    (tdir / "labels.csv").write_text("\n".join(csv) + "\n")
```

**Vector kiểm thử:** với mỗi ảnh i (0–19) và mỗi tầng, ghi một file `img<i>_<tầng>.mem`: ảnh vào (`input`, 3×32×32 uint8), đầu ra conv1…conv4 (uint8, sau pool nếu tầng có pool) và 4 logit (int32). `labels.csv` ghi nhãn thật và lớp golden model đoán. Khi viết RTL, testbench nạp `img<i>_input.mem`, chạy mạch, rồi so từng tầng với các file này. Sai ở tầng nào thì biết ngay lỗi nằm ở tầng đó.

`model/export.py` (dòng 83–118):

````python
    meta = json.loads((out_dir / "qparams.json").read_text())
    conv_names = ", ".join(f"`img<i>_{L['name']}.mem`" for L in layers if L["type"] == "conv")
    readme = f"""# Tham số số nguyên cho RTL

Sinh tự động bởi `model/quantize.py` và `model/export.py` – không sửa tay.
Kiến trúc: **{meta['arch']}**. Ảnh vào: {meta['input']}.

| Tầng | Loại | Kích thước W | Bit W | Số W | Số bias | f_in | fw | f_out | shift | MaxPool | Đầu ra [C,H,W] |
|---|---|---|---|---|---|---|---|---|---|---|---|
{chr(10).join(lines)}

## Phép tính mỗi tầng conv (padding 1, stride 1)
```
acc = sum(W[o][c][ky][kx] * X[c][h+ky-1][w+kx-1]) + B[o]     (int32; X ngoài biên = 0)
y   = (acc + (1 << (shift-1))) >>> shift                    (dịch phải số học, làm tròn)
y   = min(max(y, 0), 255)                                    (ReLU + bão hoà, uint8)
out = max của mỗi ô 2x2                                       (MaxPool – chỉ ở tầng có cột MaxPool = "có")
```
Tầng fc: `logit[o] = sum(W[o][k] * X[k]) + B[o]` (int32), lớp = argmax(logit).

## Thứ tự phần tử trong file .mem
- `W` conv: `[o][c][ky][kx]`; `W` fc: `[o][k]` với `k = c*{h_last * w_last} + h*{w_last} + w`
  (đầu vào fc là {c_last}×{h_last}×{w_last}).
- Ảnh / feature map: `[c][h][w]`. Ảnh vào là pixel 0..255, kênh R, G, B.
- int8/uint8: 2 chữ số hex; int16: 4 chữ số hex; int32: 8 chữ số hex; số âm ở dạng bù 2.
  Cột "Bit W" cho biết độ rộng trọng số từng tầng (int16 x uint8 vẫn vừa một DSP48E1 25x18).

## Vector kiểm thử (`testvec/`)
{n} ảnh đầu của tập test CIFAR-4. Với ảnh `i`: `img<i>_input.mem` (3×32×32), {conv_names}
(đầu ra mỗi tầng conv, sau pool nếu tầng có pool), `img<i>_fc.mem` (4 logit int32).
`labels.csv`: nhãn thật và lớp golden model dự đoán. Testbench RTL phải ra đúng từng giá trị này.
"""
    (out_dir / "README.md").write_text(readme)
    total = sum(L["w"].size for L in layers)
    print(f"Đã xuất {len(layers)} tầng ({total:,} trọng số) vào {wdir}")
    print(f"Đã xuất vector kiểm thử cho {n} ảnh vào {tdir} (golden đúng {np.sum(pred == y_te[:n])}/{n})")
````

Tự sinh `README.md` trong thư mục export: bảng tham số từng tầng, công thức phép tính phần cứng, thứ tự phần tử trong file `.mem`, mô tả vector kiểm thử. File này là **bản giao việc cho người viết RTL**, không sửa tay vì chạy lại `export.py` sẽ ghi đè.

---

## 10. `model/predict_image.py`

**Làm gì:** dự đoán lớp cho ảnh bất kỳ (ảnh chụp, ảnh tải từ mạng, kích thước tùy ý), bằng cả mô hình số thực lẫn golden model số nguyên. Nếu thư mục có dạng `<lớp>/ảnh.jpg` thì tính luôn accuracy.

**Chạy:** `python model/predict_image.py duong/dan/anh.jpg --arch B3c_c4x4_128+cinic_ft` hoặc truyền cả thư mục.

<details><summary>Phần đầu file <code>model/predict_image.py</code>: docstring và import (dòng 1–22), bấm để xem</summary>

```python
"""Ngày 13 – Dự đoán ảnh thật (ảnh chụp, ảnh tải từ mạng).

Chạy:
    python model/predict_image.py duong/dan/anh.jpg            # 1 ảnh
    python model/predict_image.py model/real_images            # cả thư mục
    python model/predict_image.py model/real_images --arch "E2_lite+cinic60_kdft"   # mô hình khác

Nếu thư mục có dạng real_images/<tên lớp>/*.jpg (cat, dog, deer, horse) thì script tính luôn accuracy.

Tiền xử lý giống lúc thi: cắt giữa ảnh thành hình vuông -> thu nhỏ về 32x32 -> uint8 RGB.
In ra dự đoán của mô hình float và của golden model số nguyên.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

import config
import evaluate
import golden_int
```

</details>

`model/predict_image.py` (dòng 24–32):

```python
EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def load_32x32(path):
    img = Image.open(path).convert("RGB")
    w, h = img.size
    s = min(w, h)
    img = img.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
    return np.asarray(img.resize((32, 32), Image.BILINEAR), dtype=np.uint8)
```

**Tiền xử lý giống ngày thi** (Raspberry Pi sẽ làm đúng các bước này trước khi gửi ảnh cho FPGA):
1. `.convert("RGB")`: đảm bảo 3 kênh (ảnh PNG có thể có kênh trong suốt, ảnh xám chỉ có 1 kênh).
2. Cắt giữa thành hình vuông: `s = min(w, h)`, lấy ô vuông cạnh s ở chính giữa. Không cắt thì khi thu về 32×32 con vật bị méo.
3. `resize((32, 32), Image.BILINEAR)`: thu nhỏ bằng nội suy song tuyến (bilinear), mỗi pixel mới là trung bình có trọng số của các pixel gần nó.
4. Đổi sang mảng uint8 `(32, 32, 3)`, đúng định dạng của tập CIFAR.

`model/predict_image.py` (dòng 35–58):

```python
def main():
    # Tuỳ chọn --arch <tên> (mặc định config.CHOSEN_ARCH): dùng cả checkpoint float lẫn qparams số nguyên
    # của đúng kiến trúc đó (A–D: model/exports/export/, kiến trúc mới: model/exports/export_<tên>/).
    args = sys.argv[1:]
    arch = config.CHOSEN_ARCH
    if "--arch" in args:
        i = args.index("--arch")
        arch = args[i + 1]
        del args[i:i + 2]
    if not args:
        print(__doc__)
        return
    target = Path(args[0])
    files = sorted(p for p in target.rglob("*") if p.suffix.lower() in EXTS) if target.is_dir() else [target]
    if not files:
        print("Không tìm thấy ảnh.")
        return

    imgs = np.stack([load_32x32(f) for f in files])
    model = evaluate.load_model(arch)
    pred_f = evaluate.predict_all(model, imgs)
    qparams = golden_int.load_qparams(config.export_dir_for(arch) / "qparams.npz")
    pred_i = golden_int.infer(imgs, qparams).argmax(1)
    print(f"Mô hình: {arch}")
```

- Tự đọc tùy chọn `--arch` từ `sys.argv` (danh sách tham số dòng lệnh), phần còn lại là đường dẫn ảnh hoặc thư mục.
- `target.rglob("*")`: tìm mọi file trong thư mục và các thư mục con, giữ file có đuôi ảnh.
- Chạy cả hai mô hình: `pred_f` (số thực, cần checkpoint) và `pred_i` (golden model số nguyên, chỉ cần `qparams.npz` có sẵn trên GitHub).

`model/predict_image.py` (dòng 60–71):

```python
    n_ok, n_lab = 0, 0
    for f, pf, pi in zip(files, pred_f, pred_i):
        truth = f.parent.name if f.parent.name in config.CLASSES else None
        tag = ""
        if truth:
            n_lab += 1
            ok = config.CLASSES[pi] == truth
            n_ok += ok
            tag = "đúng" if ok else f"SAI (thật: {truth})"
        print(f"{f.name:30s} float: {config.CLASSES[pf]:5s}  số nguyên: {config.CLASSES[pi]:5s}  {tag}")
    if n_lab:
        print(f"Accuracy (số nguyên) trên {n_lab} ảnh có nhãn: {n_ok / n_lab:.3f}")
```

In kết quả từng ảnh. Nếu ảnh nằm trong thư mục mang tên lớp (`cat/`, `dog/`...), tên thư mục được coi là nhãn thật để chấm đúng/sai. Accuracy cuối cùng tính theo **kết quả số nguyên**, vì đó là kết quả FPGA sẽ cho.

---

## 11. `model/anh_that.py`

**Làm gì:** đo accuracy của cả 5 mô hình chính trên **ảnh thật** trong `model/real_images/<lớp>/` (108 ảnh: cat 26, dog 26, deer 27, horse 29), ghi bảng vào `results.md`. Mục đích: CIFAR là ảnh chụp kiểu cũ, ngày thi là ảnh camera thật, mô hình nào tụt mạnh trên ảnh thật thì không nên chọn.

**Chạy:** `python model/anh_that.py`. Kết quả B3c: 91,7%.

<details><summary>Phần đầu file <code>model/anh_that.py</code>: docstring và import (dòng 1–26), bấm để xem</summary>

```python
"""Ngày 13 – Đo độ chính xác của cả 5 mô hình chính trên ẢNH THẬT, ghi kết quả vào model/results.md.

Vì sao cần: mọi accuracy trong docs/so_sanh_5_mo_hinh.md đo trên ảnh CIFAR. Ngày thi là ảnh chụp thật, kích thước
bất kỳ; mô hình nào tụt mạnh trên ảnh thật thì không nên chọn, dù accuracy CIFAR cao.

Chuẩn bị: đặt ảnh vào  model/real_images/<lớp>/  với <lớp> là cat, dog, deer, horse (jpg, png, bmp, webp),
kích thước bất kỳ. Nên 20–30 ảnh mỗi lớp, tốt nhất chụp bằng đúng camera sẽ dùng ngày thi.

Chạy (từ thư mục gốc repo, venv đang bật):
    python model/anh_that.py                       # thư mục mặc định model/real_images
    python model/anh_that.py duong/dan/thu_muc     # thư mục khác (cùng cấu trúc <lớp>/)

Tiền xử lý giống predict_image.py: cắt giữa thành hình vuông -> thu về 32x32 -> uint8 RGB.
Cột "số nguyên" (= kết quả FPGA) dùng qparams.npz đã có trên GitHub nên luôn chạy được; cột "float" chỉ có
khi máy có checkpoint model/checkpoints/<lượt chạy>.pt (laptop đã chạy kiem_chung.py thì có).
Script KHÔNG commit / push; cuối cùng in lệnh git để bạn tự làm.
"""

import sys
from pathlib import Path

import numpy as np

import config
import data
import golden_int
```

</details>

`model/anh_that.py` (dòng 27–31):

```python
from kiem_chung import MODELS, ORDER, fmt, machine, now
from predict_image import EXTS, load_32x32

DEFAULT_DIR = config.REPO_ROOT / "model" / "real_images"
TITLE = "Ảnh thật (model/real_images)"
```

Dùng lại code của file khác thay vì viết lại: danh sách 5 mô hình (`MODELS`, `ORDER`) và hàm định dạng từ `kiem_chung.py`, hàm tiền xử lý `load_32x32` từ `predict_image.py`. Nhờ vậy ảnh thật được xử lý **y hệt** như khi dự đoán một ảnh.

`model/anh_that.py` (dòng 34–63):

```python
def load_images(folder):
    """Ảnh trong folder/<lớp>/ -> (ảnh uint8 (N,32,32,3), nhãn (N,), tên file). Bỏ qua ảnh không nằm trong thư mục lớp."""
    imgs, labels, names = [], [], []
    for k, c in enumerate(config.CLASSES):
        for f in sorted((folder / c).glob("*")):
            if f.suffix.lower() in EXTS:
                imgs.append(load_32x32(f))
                labels.append(k)
                names.append(f"{c}/{f.name}")
    if not imgs:
        return None, None, None
    return np.stack(imgs), np.array(labels), names


def int_predict(run, x):
    q = golden_int.load_qparams(config.export_dir_for(run) / "qparams.npz")
    return np.concatenate([golden_int.infer(x[i:i + 500], q).argmax(1) for i in range(0, len(x), 500)])


def float_predict(run, x):
    """None nếu máy không có checkpoint float của lượt chạy này."""
    if not (config.CKPT_DIR / f"{run}.pt").exists():
        return None
    import evaluate
    return evaluate.predict_all(evaluate.load_model(run), x)


def ci95(p, n):
    """Nửa khoảng tin cậy 95% (điểm %) của một tỉ lệ p đo trên n ảnh: 1,96·√(p(1−p)/n)."""
    return 1.96 * np.sqrt(p * (1 - p) / n) * 100
```

- `load_images`: duyệt 4 thư mục lớp theo thứ tự `CLASSES`, mỗi ảnh được cắt giữa và thu về 32×32. Nhãn chính là chỉ số thư mục.
- `int_predict`: golden model số nguyên (luôn chạy được vì `qparams.npz` có trên GitHub).
- `float_predict`: mô hình số thực, trả `None` nếu máy không có checkpoint.
- `ci95(p, n)`: nửa khoảng tin cậy 95% của một tỉ lệ, theo công thức xấp xỉ chuẩn 1,96 × √(p(1 − p)/n). Với B3c: p = 0,917, n = 108 → 1,96 × √(0,917 × 0,083 / 108) ≈ 0,052, tức khoảng **±5 điểm %**. Nghĩa là với chỉ 108 ảnh, accuracy thật có thể nằm trong khoảng 86,5–96,9%, nên hai mô hình chênh nhau dưới 5 điểm trên ảnh thật chưa phân biệt được.

`model/anh_that.py` (dòng 66–90):

```python
def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DIR
    x, y, names = load_images(folder)
    if x is None:
        sys.exit(f"✗ Không có ảnh trong {folder}/<lớp>/ (lớp: {', '.join(config.CLASSES)}).\n"
                 f"  Tạo thư mục:  mkdir -p " + " ".join(f"{folder}/{c}" for c in config.CLASSES))
    counts = [int((y == k).sum()) for k in range(4)]
    print(f"{len(x)} ảnh có nhãn: " + ", ".join(f"{c} {n}" for c, n in zip(config.CLASSES, counts)))
    _, _, x_te, y_te = data.load_arrays()

    rows, preds = [], {}
    for k in ORDER:
        run = MODELS[k]["run"]
        if not (config.export_dir_for(run) / "qparams.npz").exists():
            print(f"  {k}: bỏ qua – chưa có qparams.npz")
            continue
        print(f"  {k}: đang chạy golden model ({run}) ...", flush=True)
        pi, pf = int_predict(run, x), float_predict(run, x)
        preds[k] = pi
        acc = float((pi == y).mean())
        cifar = float((int_predict(run, x_te) == y_te).mean()) * 100
        per = ["–" if n == 0 else fmt((pi[y == c] == c).mean() * 100, 0) for c, n in enumerate(counts)]
        rows.append(f"| **{k}** | {fmt(cifar)}% | **{fmt(acc * 100, 1)}%** ± {fmt(ci95(acc, len(y)), 0)} | "
                    f"{'–' if pf is None else fmt((pf == y).mean() * 100, 1) + '%'} | "
                    f"{'+' if acc * 100 >= cifar else ''}{fmt(acc * 100 - cifar, 1)} | {' / '.join(per)} |")
```

Với mỗi mô hình trong 5 mô hình: chạy golden model trên ảnh thật và trên 4.000 ảnh test CIFAR, tính accuracy từng lớp, rồi tạo một dòng bảng gồm: accuracy CIFAR, accuracy ảnh thật ± khoảng tin cậy, accuracy số thực (nếu có), chênh lệch ảnh thật − CIFAR, accuracy từng lớp.

`model/anh_that.py` (dòng 92–110):

```python
    hard = [n for i, n in enumerate(names) if sum(preds[k][i] != y[i] for k in preds) == len(preds)]
    body = (f"> Ghi bởi `python model/anh_that.py` trên máy `{machine()}` "
            f"({now()}). Thư mục: `{folder.name}/`; "
            f"{len(x)} ảnh: " + ", ".join(f"{c} {n}" for c, n in zip(config.CLASSES, counts)) + ".\n\n"
            "| Mô hình | Test CIFAR (số nguyên) | **Ảnh thật (số nguyên)** ± khoảng tin cậy 95% | Ảnh thật (float) | "
            "Chênh (thật − CIFAR, điểm %) | cat / dog / deer / horse (%) |\n|---|---|---|---|---|---|\n"
            + "\n".join(rows) + "\n\n"
            f"Với {len(x)} ảnh, khoảng tin cậy rộng (± ở cột 3): chỉ chênh lệch lớn hơn khoảng đó mới đáng tin. "
            "Điều cần xem là mô hình nào tụt mạnh so với CIFAR.\n\n"
            f"Ảnh cả {len(preds)} mô hình đều đoán sai ({len(hard)}): "
            + (", ".join(f"`{n}`" for n in hard[:30]) + (" …" if len(hard) > 30 else "") if hard else "không có") + ".")
    import report
    report.update_section(TITLE, body)
    print("\n" + body.split("\n\n", 1)[1])
    print(f"\n✓ Đã ghi mục '## {TITLE}' vào {config.RESULTS_FILE.relative_to(config.REPO_ROOT)}.")
    print("Đẩy kết quả lên GitHub (chỉ results.md, không đẩy ảnh):")
    print("  git add model/results.md")
    print('  git commit -m "Kết quả 5 mô hình trên ảnh thật"')
    print("  git push")
```

- `hard`: danh sách ảnh mà **cả 5** mô hình đều đoán sai, thường là ảnh khó thật sự (góc chụp lạ, con vật quá nhỏ).
- Ghi tất cả vào mục `## Ảnh thật (model/real_images)` của `results.md`, rồi in lệnh git để người chạy tự đẩy lên (script không tự commit).

---

## 12. `model/nhieu_seed.py`

**Làm gì:** huấn luyện lại **một** mô hình với các seed khác (mặc định thêm seed 2 và 3, cộng lượt chính seed 2027 là 3 lần), rồi báo cáo "trung bình ± độ lệch chuẩn". Một lần chạy chưa đủ tin cậy vì accuracy dao động giữa các lần huấn luyện.

**Chạy:** `python model/nhieu_seed.py B3c`. Kết quả B3c: **87,06% ± 0,51** (3 seed).

<details><summary>Phần đầu file <code>model/nhieu_seed.py</code>: docstring và import (dòng 1–24), bấm để xem</summary>

```python
"""Chạy thêm seed cho MỘT mô hình chính để biết accuracy dao động bao nhiêu giữa các lần huấn luyện.

Vì sao cần: mỗi mô hình trong docs/so_sanh_5_mo_hinh.md mới huấn luyện 1 lần (seed 2027). E, E3d, E2 chênh nhau
dưới 1 điểm %, nhỏ hơn sai số đo, nên chưa xếp hạng được. Huấn luyện lại với vài seed khác rồi báo cáo
"trung bình ± độ lệch chuẩn" thì kết luận mới đứng vững.

Cách dùng (từ thư mục gốc repo, venv đang bật):
    python model/nhieu_seed.py E3d                 # thêm seed 2 và 3 (mặc định) -> cùng seed 2027 là 3 lần
    python model/nhieu_seed.py E3d --seeds 2 3 4   # chọn seed khác
    python model/nhieu_seed.py B --thu             # chạy thử 1 epoch (cho người sửa code; nên chạy trong bản sao repo)

Mỗi seed chạy đúng các lệnh huấn luyện của mô hình đó trong kiem_chung.py (cùng công thức, cùng mạng thầy E gốc),
chỉ thêm --seed và đổi tên lượt chạy thêm đuôi _s<seed> (B: +s<seed>) để KHÔNG đè kết quả chính; sau đó lượng
tử hoá và chạy golden model. Bị dừng giữa chừng: chạy lại đúng lệnh cũ, script chạy tiếp từ bước dở.
Kết quả ghi vào mục '## Nhiều seed – <mã>' của model/results.md. Script KHÔNG commit / push.
"""

import argparse
import sys

import numpy as np

import config
import kiem_chung as kc
```

</details>

`model/nhieu_seed.py` (dòng 27–42):

```python
def seeded(run, s):
    """Tên lượt chạy của seed s: thêm '_s<s>' (hoặc '+s<s>' nếu tên chưa có dấu '+', để net.build vẫn nhận ra)."""
    return f"{run}_s{s}" if "+" in run else f"{run}+s{s}"


def stages_for(key, s):
    """Các lệnh train + quantize của mô hình `key` (lấy từ kiem_chung.MODELS), đổi tên lượt chạy và thêm --seed."""
    m = kc.MODELS[key]
    names = set(m["train_runs"]) | {m["run"]}           # mạng thầy (--teacher) không nằm trong đây nên giữ nguyên
    out = []
    for cmd in m["stages"]:
        if cmd[0] not in ("train.py", "quantize.py"):    # evaluate / golden / export không cần cho việc so seed
            continue
        new = [seeded(t, s) if t in names else t for t in cmd]
        out.append(new + (["--seed", str(s)] if cmd[0] == "train.py" else []))
    return out
```

- `seeded(run, s)`: tạo tên lượt chạy mới cho mỗi seed, ví dụ `B3c_c4x4_128+cinic_ft_s2`, để **không ghi đè** kết quả lượt chính. Nếu tên chưa có dấu `+` thì thêm `+s2` để `net.build` vẫn tách đúng tên kiến trúc.
- `stages_for`: lấy đúng các lệnh `train.py` và `quantize.py` của mô hình đó trong `kiem_chung.MODELS`, đổi tên lượt chạy, thêm `--seed`. Như vậy mỗi seed dùng **đúng cùng công thức**, chỉ khác nguồn ngẫu nhiên. Bỏ qua `evaluate`/`golden`/`export` vì không cần cho việc so sánh seed. Mạng thầy (nếu có) giữ nguyên, không đổi tên.

`model/nhieu_seed.py` (dòng 45–47):

```python
def stats(v):
    v = np.array(v, dtype=float)
    return v.mean(), (v.std(ddof=1) if len(v) > 1 else 0.0)
```

Trung bình và **độ lệch chuẩn mẫu** (`ddof=1`, chia cho n − 1 thay vì n, đúng cho mẫu nhỏ như 3 lần chạy).

`model/nhieu_seed.py` (dòng 50–81):

```python
def write_section(key, seeds, log):
    """Gom kết quả seed 2027 (lượt chính) + các seed đã xong -> mục '## Nhiều seed – <key>' trong results.md."""
    m = kc.MODELS[key]
    rows_md, fl, it = [], [], []
    rows = kc.results_rows()
    for s in [config.SEED, *seeds]:
        run = m["run"] if s == config.SEED else seeded(m["run"], s)
        train = m["train_runs"] if s == config.SEED else [seeded(t, s) for t in m["train_runs"]]
        g, r = kc.golden_check(run), rows.get(run)
        if g is None or r is None:
            continue
        minutes = sum(rows[t][2] for t in train if t in rows)
        fl.append(r[1])
        it.append(g["int"])
        per = " / ".join(kc.fmt(p, 1) for p in g["per_class"])
        rows_md.append(f"| {s}{' (lượt chính)' if s == config.SEED else ''} | `{run}` | {kc.fmt(r[0])}% | "
                       f"{kc.fmt(r[1])}% | **{kc.fmt(g['int'])}%** | {per} | {kc.fmt(minutes, 1)} phút |")
    if not it:
        return None
    (mf, sf), (mi, si) = stats(fl), stats(it)
    body = (f"> Ghi bởi `python model/nhieu_seed.py {key}` trên máy `{kc.machine()}` ({kc.now()}). Mỗi seed chạy "
            f"đúng công thức của lượt chính (`{m['run']}`), chỉ khác `--seed`"
            + (f"; mạng thầy vẫn là `{kc.TEACHER}` gốc" if m["needs_teacher"] else "") + ".\n\n"
            "| Seed | Lượt chạy cuối | Val float | Test float | Test số nguyên | cat / dog / deer / horse (số nguyên) | "
            "Thời gian huấn luyện |\n|---|---|---|---|---|---|---|\n" + "\n".join(rows_md) + "\n\n"
            f"**{len(it)} lần chạy – test số nguyên: {kc.fmt(mi)}% ± {kc.fmt(si)}** (trung bình ± độ lệch chuẩn), "
            f"thấp nhất {kc.fmt(min(it))}%, cao nhất {kc.fmt(max(it))}%. Test float: {kc.fmt(mf)}% ± {kc.fmt(sf)}.\n\n"
            "Cách dùng khi so sánh: dùng **trung bình** thay cho số của một lần chạy; hai mô hình chênh nhau ít hơn "
            "khoảng độ lệch chuẩn thì coi như tương đương.")
    import report
    report.update_section(f"Nhiều seed – {key}", body)
    return body
```

Gom kết quả của seed 2027 (lượt chính) và các seed đã chạy xong: accuracy val, test số thực, test số nguyên (chạy lại golden model qua `kc.golden_check`), accuracy từng lớp, thời gian huấn luyện. Tính trung bình ± độ lệch chuẩn, ghi vào mục `## Nhiều seed – <mã>` của `results.md`. Chú thích cuối bảng nhắc cách dùng: hai mô hình chênh nhau ít hơn độ lệch chuẩn thì coi như tương đương.

`model/nhieu_seed.py` (dòng 84–136):

```python
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ma", choices=kc.ORDER, help="mã mô hình: " + ", ".join(kc.ORDER))
    ap.add_argument("--seeds", type=int, nargs="+", default=[2, 3], help="các seed thêm (mặc định 2 3)")
    ap.add_argument("--thu", action="store_true", help="chạy thử: mọi lượt huấn luyện chỉ 1 epoch, không ghi nhật ký")
    args = ap.parse_args()
    key, m = args.ma, kc.MODELS[args.ma]
    if config.SEED in args.seeds:
        sys.exit(f"✗ Seed {config.SEED} là lượt chính đã có – chọn seed khác.")
    if not config.DATA_FILE.exists():
        sys.exit("✗ Chưa có data/cifar4.npz – chạy: python model/prepare_cifar4.py")
    if m["needs_teacher"] and not (config.CKPT_DIR / f"{kc.TEACHER}.pt").exists():
        sys.exit(f"✗ {key} học từ mạng thầy {kc.TEACHER} nhưng máy chưa có checkpoint của nó.\n"
                 f"  Chạy trước: python model/kiem_chung.py E")
    if m["cinic"]:
        kc.ensure_cinic(args.thu)

    rows = kc.results_rows()
    est = sum(rows[t][2] for t in m["train_runs"] if t in rows)
    print(f"Mô hình {key} ({m['run']}): thêm seed {', '.join(map(str, args.seeds))}"
          + (f" – khoảng {kc.fmt(est, 0)} phút mỗi seed (theo lượt chính)" if est else ""))
    log = kc.load_log()
    ns = log.setdefault("nhieu_seed", {"runs": [], "xong": {}})
    logf = config.CKPT_DIR / f"nhieu_seed_{key}.txt"
    config.CKPT_DIR.mkdir(parents=True, exist_ok=True)
    for s in args.seeds:
        tag = f"{key}_s{s}"
        done = ns["xong"].get(tag, [])
        print(f"\n{'=' * 78}\n▶ {key}, seed {s}" + (f" (bỏ qua {len(done)} bước đã xong)" if done else "")
              + f"\n{'=' * 78}")
        for i, cmd in enumerate(stages_for(key, s)):
            if i in done and not args.thu:
                continue
            kc.run_step(cmd, logf, args.thu)
            if not args.thu:
                done.append(i)
                ns["xong"][tag] = done
                run = cmd[cmd.index("--arch") + 1]
                if run not in ns["runs"]:
                    ns["runs"].append(run)                 # để kiem_chung.py gắn nhãn "chạy trên máy nhóm"
                kc.save_log(log)
    pre = f"{key}_s"                                      # mọi seed đã xong của mô hình này (cả lần chạy trước)
    seeds = sorted(set(args.seeds) | {int(t[len(pre):]) for t in ns["xong"] if t.startswith(pre)})
    body = write_section(key, seeds, log)
    if body:
        print("\n" + body.split("\n\n", 1)[1])
    print(f"\n✓ Xong. Kết quả: mục '## Nhiều seed – {key}' trong model/results.md. Nhật ký: {logf}")
    if not args.thu:
        exports = " ".join(f'"model/exports/export_{seeded(m["run"], s)}"' for s in args.seeds)
        print("Đẩy kết quả lên GitHub:")
        print(f"  git add model/results.md model/figures model/kiem_chung_log.json {exports}")
        print(f'  git commit -m "Thêm seed {" ".join(map(str, args.seeds))} cho {key}"')
        print("  git push")
```

Phần `main`:
- Kiểm tra điều kiện: không cho chọn lại seed 2027, phải có dữ liệu, phải có checkpoint mạng thầy nếu mô hình cần, chuẩn bị CINIC nếu cần.
- Ước lượng thời gian mỗi seed dựa theo thời gian của lượt chính.
- Với mỗi seed, chạy lần lượt các bước bằng `kc.run_step`. Sau mỗi bước, ghi chỉ số bước đã xong vào `kiem_chung_log.json`. **Nếu máy tắt giữa chừng, chạy lại đúng lệnh cũ, script bỏ qua các bước đã xong** và chạy tiếp.
- Cuối cùng gọi `write_section` và in lệnh git gợi ý.

---

## 13. `model/kiem_chung.py`

**Làm gì:** **một lệnh chạy lại toàn bộ quy trình** (huấn luyện → đánh giá → lượng tử hóa → golden → xuất `.mem`) cho 5 mô hình chính, rồi tự vẽ lại bảng so sánh `docs/so_sanh_5_mo_hinh.md`, tự commit và push. Mục đích: mọi số trong báo cáo là số chạy trên máy của nhóm.

**Chạy:**
- `python model/kiem_chung.py B3c`: chạy lại riêng B3c (khoảng 1 giờ).
- `python model/kiem_chung.py nhanh`: chỉ chạy golden model trên tham số có sẵn, vài phút.
- `python model/kiem_chung.py tatca`: cả 5 mô hình, nhiều giờ.

File dài nhất (613 dòng) nhưng phần lớn là ghi bảng và định dạng. **Phần quan trọng nhất là `MODELS`**: nó ghi chính xác các lệnh đã tạo ra từng mô hình.

<details><summary>Phần đầu file <code>model/kiem_chung.py</code>: docstring và import (dòng 1–33), bấm để xem</summary>

```python
"""Kiểm chứng 5 mô hình chính trên máy của bạn – một lệnh làm tất cả, tự cập nhật kết quả và đẩy lên GitHub.

Cách dùng (từ thư mục gốc repo, venv đang bật):
    python model/kiem_chung.py nhanh           # KIỂM TRA NHANH (vài phút): chạy golden model số nguyên trên
                                               #   tham số có sẵn của cả 5 mô hình, so với số liệu đã ghi
    python model/kiem_chung.py B               # huấn luyện lại + đánh giá + lượng tử hoá + golden + xuất .mem
    python model/kiem_chung.py B3c E E2        # nhiều mô hình (tự xếp đúng thứ tự phụ thuộc)
    python model/kiem_chung.py tatca           # cả 5 mô hình (nhiều giờ – nên chạy qua đêm)
    python model/kiem_chung.py bang            # chỉ vẽ lại bảng + hình so sánh từ kết quả hiện có

Tuỳ chọn:
    --khong-push   chỉ commit trên máy, không đẩy lên GitHub
    --lam-lai      bỏ qua phần đã xong ở lần chạy trước (mặc định: chạy TIẾP từ bước bị dừng)
    --thu          chạy thử: mọi lượt huấn luyện chỉ 1 epoch, không commit/push (để kiểm tra script)

Mỗi mô hình xong là: model/results.md, model/figures/, model/exports/export*/ được ghi đè bằng kết quả của máy bạn,
bảng docs/so_sanh_5_mo_hinh.md + hình model/figures/so_sanh_5_mo_hinh.png được vẽ lại, trạng thái mô hình
chuyển thành "đã kiểm chứng trên <tên máy>", rồi tự git commit + push.
"""

import argparse
import datetime
import glob
import json
import os
import platform
import subprocess
import sys
import time
import re
from pathlib import Path

import config
```

</details>

`model/kiem_chung.py` (dòng 35–46):

```python
REPO = config.REPO_ROOT
LOG_FILE = REPO / "model" / "kiem_chung_log.json"
DOC_FILE = REPO / "docs" / "so_sanh_5_mo_hinh.md"
RESULTS_FILE = REPO / "model" / "results.md"
FIG_FILE = config.FIG_DIR / "so_sanh_5_mo_hinh.png"
CINIC_NPZ = REPO / "data" / "cinic4_extra.npz"
PY = sys.executable

# Công thức tinh chỉnh (fine-tune) chung cho các bản "+cinic...": 15 epoch chỉ trên ảnh CIFAR, LR 0,005.
FT = ["--recipe", "opt", "--lr", "0.005", "--warmup", "0", "--epochs", "15"]
EXTRA = ["--recipe", "opt", "--extra-data", "--cifar-repeat", "2"]
TEACHER = "E_opt_cnn+cinic_ft"
```

- Các đường dẫn: file nhật ký trạng thái (`kiem_chung_log.json`), file bảng so sánh, file kết quả, hình so sánh, file CINIC.
- `PY = sys.executable`: đường dẫn trình thông dịch Python đang chạy, để các lệnh con dùng đúng Python của venv.
- **`FT`** (fine-tune): công thức tinh chỉnh = công thức opt với lr 0,005 (nhỏ hơn 10 lần), không warmup, 15 epoch, **chỉ ảnh CIFAR**.
- **`EXTRA`**: công thức opt + ghép CINIC + lặp ảnh CIFAR 2 lần.
- `TEACHER`: mạng thầy cho E2 và E3d.

`model/kiem_chung.py` (dòng 49–51):

```python
def stages_after_train(run, conv1_bits):
    q = ["quantize.py", "--arch", run] + (["--conv1-bits", "16"] if conv1_bits == 16 else [])
    return [["evaluate.py", "--arch", run], q, ["golden_int.py", "--arch", run], ["export.py", "--arch", run]]
```

Sau khi huấn luyện xong, mọi mô hình đều qua 4 bước giống nhau: `evaluate.py` → `quantize.py` (thêm `--conv1-bits 16` nếu cần) → `golden_int.py` → `export.py`.

`model/kiem_chung.py` (dòng 54–99):

```python
# ---- 5 mô hình được chọn --------------------------------------------------------------------------------
# run        : tên lượt chạy cuối cùng (checkpoint, thư mục export, dòng trong results.md)
# train_runs : các lượt huấn luyện tạo ra mô hình (để cộng thời gian huấn luyện)
# ai_ref     : số liệu đã ghi trước đây (B: laptop của nhóm; B3c/E/E2: AI chạy trên máy cloud, nhánh
#              exp/opt-acc-90) – để so với kết quả kiểm chứng trên máy bạn
MODELS = {
    "B": dict(
        run="B_16_32_64", vai_tro="Cơ bản (~80%)", conv1_bits=8, cinic=False, needs_teacher=False,
        train_runs=["B_16_32_64"],
        stages=[["train.py", "--arch", "B_16_32_64"]] + stages_after_train("B_16_32_64", 8),
        ai_ref=dict(float=80.23, int=80.00, phut=4.3), du_kien="khoảng 5–10 phút"),
    "B3c": dict(
        run="B3c_c4x4_128+cinic_ft", vai_tro="★ CHỌN ĐI THI (nhanh)", conv1_bits=16, cinic=True, needs_teacher=False,
        train_runs=["B3c_c4x4_128+cinic", "B3c_c4x4_128+cinic_ft"],
        stages=[["train.py", "--arch", "B3c_c4x4_128+cinic", *EXTRA, "--epochs", "30"],
                ["train.py", "--arch", "B3c_c4x4_128+cinic_ft", "--init", "B3c_c4x4_128+cinic", *FT]]
        + stages_after_train("B3c_c4x4_128+cinic_ft", 16),
        ai_ref=dict(float=87.08, int=87.20, phut=45.5), du_kien="khoảng 1 giờ"),
    "E": dict(
        run="E_opt_cnn+cinic_ft", vai_tro="Chính xác cao (+ mạng thầy cho E2, E3d)", conv1_bits=16,
        cinic=True, needs_teacher=False,
        train_runs=["E_opt_cnn+cinic", "E_opt_cnn+cinic_ft"],
        stages=[["train.py", "--arch", "E_opt_cnn+cinic", *EXTRA, "--epochs", "30"],
                ["train.py", "--arch", "E_opt_cnn+cinic_ft", "--init", "E_opt_cnn+cinic", *FT]]
        + stages_after_train("E_opt_cnn+cinic_ft", 16),
        ai_ref=dict(float=90.65, int=90.60, phut=74.7), du_kien="khoảng 1,5 giờ"),
    "E2": dict(
        run="E2_lite+cinic60_kdft", vai_tro="Cân bằng", conv1_bits=16, cinic=True,
        needs_teacher=True,
        train_runs=["E2_lite+cinic60", "E2_lite+cinic60_kdft"],
        stages=[["train.py", "--arch", "E2_lite+cinic60", *EXTRA, "--epochs", "60"],
                ["train.py", "--arch", "E2_lite+cinic60_kdft", "--init", "E2_lite+cinic60", *FT,
                 "--teacher", TEACHER]]
        + stages_after_train("E2_lite+cinic60_kdft", 16),
        ai_ref=dict(float=90.33, int=90.30, phut=99.6), du_kien="khoảng 2 giờ (cần E làm thầy)"),
    "E3d": dict(
        run="E3d_deep5+cinic60_kdft", vai_tro="Thử nghiệm mới (5 conv)", conv1_bits=16, cinic=True,
        needs_teacher=True,
        train_runs=["E3d_deep5+cinic60", "E3d_deep5+cinic60_kdft"],
        stages=[["train.py", "--arch", "E3d_deep5+cinic60", *EXTRA, "--epochs", "60"],
                ["train.py", "--arch", "E3d_deep5+cinic60_kdft", "--init", "E3d_deep5+cinic60", *FT,
                 "--teacher", TEACHER]]
        + stages_after_train("E3d_deep5+cinic60_kdft", 16),
        ai_ref=None, du_kien="khoảng 2 giờ (ước tính, cần E làm thầy)"),
}
ORDER = ["B", "B3c", "E", "E2", "E3d"]
```

**Định nghĩa 5 mô hình.** Mỗi mô hình có: tên lượt chạy cuối (`run`), vai trò, số bit conv1, có cần CINIC/mạng thầy không, các lượt huấn luyện, danh sách lệnh (`stages`), số liệu ghi trước đây để đối chiếu (`ai_ref`) và thời gian dự kiến.

**B3c được tạo ra bằng đúng các lệnh này** (mở rộng `EXTRA` và `FT`):

```bash
# Lượt 1: CIFAR ×2 + 84.000 ảnh CINIC, công thức opt, 30 epoch
python model/train.py --arch "B3c_c4x4_128+cinic" --recipe opt --extra-data --cifar-repeat 2 --epochs 30
# Lượt 2: tinh chỉnh từ lượt 1, chỉ ảnh CIFAR, lr 0,005, không warmup, 15 epoch
python model/train.py --arch "B3c_c4x4_128+cinic_ft" --init "B3c_c4x4_128+cinic" --recipe opt --lr 0.005 --warmup 0 --epochs 15
# Sau huấn luyện
python model/evaluate.py   --arch "B3c_c4x4_128+cinic_ft"
python model/quantize.py   --arch "B3c_c4x4_128+cinic_ft" --conv1-bits 16
python model/golden_int.py --arch "B3c_c4x4_128+cinic_ft"
python model/export.py     --arch "B3c_c4x4_128+cinic_ft"
```

Lý do huấn luyện 2 lượt: lượt 1 cho mạng học từ rất nhiều ảnh (CINIC) để có đặc trưng tốt. Nhưng ảnh ImageNet có phân bố hơi khác CIFAR (màu sắc, cách chụp, và có nhãn nhiễu, ví dụ chó sói/cáo trong lớp dog), nên lượt 2 tinh chỉnh lại trên CIFAR với lr nhỏ để mạng "quen" lại với kiểu ảnh của tập test mà không quên những gì đã học.

`ORDER` là thứ tự chạy. E phải chạy trước E2 và E3d vì E là mạng thầy của chúng.

`model/kiem_chung.py` (dòng 102–118):

```python
# ---- Nhật ký trạng thái ---------------------------------------------------------------------------------
def load_log():
    return json.loads(LOG_FILE.read_text()) if LOG_FILE.exists() else {}


def save_log(log):
    LOG_FILE.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n")


def now():
    """Giờ Việt Nam (WSL mặc định chạy giờ UTC nên phải chỉ rõ múi giờ)."""
    from zoneinfo import ZoneInfo
    return datetime.datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%Y-%m-%d %H:%M")


def machine():
    return platform.node() or "may-khong-ten"
```

- `load_log`/`save_log`: đọc/ghi trạng thái (bước nào đã xong, mô hình nào đã kiểm chứng trên máy nào) vào `kiem_chung_log.json`.
- `now()`: giờ Việt Nam. WSL mặc định dùng giờ UTC nên phải chỉ rõ múi giờ `Asia/Ho_Chi_Minh`.
- `machine()`: tên máy, để ghi "đã kiểm chứng trên máy nào".

`model/kiem_chung.py` (dòng 121–142):

```python
# ---- Chạy một lệnh con, in ra màn hình và ghi vào file nhật ký ------------------------------------------
def run_step(cmd, logf, smoke):
    cmd = list(cmd)
    if smoke and cmd[0] == "train.py":                 # chạy thử: chỉ 1 epoch
        if "--epochs" in cmd:
            cmd[cmd.index("--epochs") + 1] = "1"
        else:
            cmd += ["--epochs", "1"]
    full = [PY, str(REPO / "model" / cmd[0]), *cmd[1:]]
    line = "$ python model/" + " ".join(f'"{c}"' if "+" in c else c for c in cmd)
    print("\n" + line, flush=True)
    with open(logf, "a", encoding="utf-8") as lf:
        lf.write(f"\n[{now()}] {line}\n")
        p = subprocess.Popen(full, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, bufsize=1, env={**os.environ, "PYTHONUNBUFFERED": "1"})
        for out in p.stdout:
            print(out, end="", flush=True)
            lf.write(out)
        p.wait()
    if p.returncode != 0:
        sys.exit(f"\n✗ Lỗi ở bước: {line}\n  Xem nhật ký: {logf}\n"
                 f"  Sửa xong chạy lại đúng lệnh cũ – script sẽ chạy TIẾP từ bước này.")
```


**Chạy một lệnh con** (ví dụ `train.py ...`) như một tiến trình riêng bằng `subprocess.Popen`:
- Chế độ `--thu` (chạy thử): đổi số epoch về 1 để kiểm tra script nhanh.
- Đọc đầu ra của lệnh con từng dòng, vừa in ra màn hình vừa ghi vào file nhật ký `checkpoints/kiem_chung_<mã>.txt`. `PYTHONUNBUFFERED=1` để lệnh con in ra ngay, không bị giữ lại trong bộ đệm.
- Nếu lệnh con lỗi (`returncode != 0`): dừng và hướng dẫn chạy lại đúng lệnh cũ để chạy tiếp từ bước lỗi.

`model/kiem_chung.py` (dòng 145–161):

```python
# ---- Dữ liệu CINIC-10 -----------------------------------------------------------------------------------
def ensure_cinic(smoke):
    if CINIC_NPZ.exists():
        return
    if smoke:
        sys.exit("Chạy thử cần data/cinic4_extra.npz (có thể tạo tạm). Bỏ --thu hoặc chuẩn bị CINIC trước.")
    cands = [Path.home() / "Downloads" / "CINIC-10.tar.gz", REPO / "data" / "CINIC-10.tar.gz"]
    cands += [Path(p) for p in glob.glob("/mnt/c/Users/*/Downloads/CINIC-10.tar.gz")]
    tar = next((c for c in cands if c.exists()), None)
    if tar is None:
        sys.exit("✗ Chưa có dữ liệu CINIC-10 (cần cho B3c, E, E2, E3d).\n"
                 "  1. Tải CINIC-10.tar.gz (687 MB) tại https://datashare.ed.ac.uk/handle/10283/3192\n"
                 "     (lưu vào thư mục Downloads của Windows là được).\n"
                 "  2. Chạy lại đúng lệnh này – script tự tìm file và chuẩn bị dữ liệu.\n"
                 "  Xem chi tiết: docs/KIEM_CHUNG.md")
    print(f"Tìm thấy {tar} -> chuẩn bị dữ liệu CINIC (vài phút)...")
    subprocess.run([PY, str(REPO / "model" / "prepare_cinic4.py"), "--tar", str(tar)], cwd=REPO, check=True)
```

Nếu chưa có `data/cinic4_extra.npz`: tự tìm file `CINIC-10.tar.gz` ở thư mục Downloads của Linux, thư mục `data/`, hoặc thư mục Downloads của Windows (đường dẫn `/mnt/c/Users/*/Downloads/` trong WSL), rồi gọi `prepare_cinic4.py`. Không tìm thấy thì in hướng dẫn tải.

`model/kiem_chung.py` (dòng 164–188):

```python
# ---- Git ------------------------------------------------------------------------------------------------
def git(*args, check=False):
    return subprocess.run(["git", *args], cwd=REPO, text=True, capture_output=True, check=check)


def commit_push(message, runs, push):
    paths = ["model/results.md", "model/figures", "model/kiem_chung_log.json", str(DOC_FILE.relative_to(REPO))]
    for r in runs:
        d = config.export_dir_for(r)
        if d.exists():
            paths.append(str(d.relative_to(REPO)))
    git("add", "--", *[p for p in paths if (REPO / p).exists()])
    if git("diff", "--cached", "--quiet").returncode == 0:
        print("(Không có gì thay đổi để commit.)")
        return
    git("commit", "-q", "-m", message, check=True)
    print(f"✓ Đã commit: {message}")
    if not push:
        return
    if git("push", "-q").returncode != 0:
        git("pull", "--no-edit", "-q")                  # có commit mới trên GitHub -> gộp rồi đẩy lại
        if git("push", "-q").returncode != 0:
            print("⚠ Không đẩy được lên GitHub. Kết quả vẫn đã commit trên máy; chạy `git pull` rồi `git push`.")
            return
    print("✓ Đã đẩy lên GitHub")
```

Tự commit các file kết quả (`results.md`, `figures/`, nhật ký, bảng so sánh, các thư mục export của mô hình vừa chạy) rồi push. Nếu push lỗi vì trên GitHub có commit mới, thử `git pull` rồi push lại. Vẫn lỗi thì báo người dùng tự xử lý, kết quả vẫn đã commit trên máy.

`model/kiem_chung.py` (dòng 191–201):

```python
# ---- Số liệu cho bảng so sánh ---------------------------------------------------------------------------
def results_rows():
    """Đọc bảng 'So sánh kiến trúc' trong results.md -> {tên lượt: (val, test, phút)}."""
    rows = {}
    if not config.RESULTS_FILE.exists():
        return rows
    for ln in config.RESULTS_FILE.read_text().splitlines():
        c = [x.strip() for x in ln.strip().strip("|").split("|")]
        if len(c) == 8 and c[5].endswith("%") and c[7].endswith("phút"):
            rows[c[0]] = (float(c[5][:-1]), float(c[6][:-1]), float(c[7].split()[0]))
    return rows
```

Đọc bảng "So sánh kiến trúc" trong `results.md` (do `train.py` ghi) thành từ điển `{tên lượt: (val acc, test acc, số phút)}`. Mỗi dòng bảng được tách theo dấu `|`, chỉ nhận dòng có đúng 8 cột với cột 6 là phần trăm và cột 8 là số phút.

`model/kiem_chung.py` (dòng 204–220):

```python
def hw_numbers(run, conv1_bits):
    """Tham số, MAC, bộ nhớ trọng số thật (byte) và ước lượng BRAM."""
    import net
    m = net.build(run)
    cfg = net._layer_cfg(m)
    params, macs = net.count_params(m), net.count_macs(m)
    w_bytes, c_in, size, buf = 0, 3, 32, 0
    for i, (c_out, pool) in enumerate(cfg):
        wb = 2 if (i == 0 and conv1_bits == 16) else 1
        w_bytes += c_in * c_out * 9 * wb + c_out * 4          # trọng số int8/int16 + bias int32
        out = size // 2 if pool else size
        buf = max(buf, c_in * size * size + c_out * out * out)  # bản đồ vào + ra (uint8, pool làm luôn)
        c_in, size = c_out, out
    n_flat = c_in * size * size
    w_bytes += n_flat * 4 + 4 * 4
    return dict(layers=len(cfg), params=params, macs=macs, w_kb=w_bytes / 1024,
                bram_pct=(w_bytes + buf) / (1620 * 1024 / 8) * 100, buf_kb=buf / 1024)
```

**Ước lượng phần cứng** cho một mô hình:
- `w_bytes`: dung lượng trọng số thật. Mỗi trọng số 1 byte (int8), riêng conv1 int16 thì 2 byte, mỗi bias 4 byte (int32). Với B3c ra khoảng 104,3 KB.
- `buf`: bộ đệm ảnh trung gian lớn nhất. Với mỗi tầng, cần chứa cả bản đồ đặc trưng vào và ra (uint8), lấy tầng lớn nhất.
- `bram_pct`: (trọng số + bộ đệm) chia cho dung lượng BRAM của chip (1.620 Kb = 202,5 KB). Với B3c khoảng 55%. Đây là ước lượng thấp, thực tế cao hơn vì BRAM chia theo khối 18 Kb.

`model/kiem_chung.py` (dòng 223–237):

```python
def golden_check(run):
    """Accuracy số nguyên + accuracy từng lớp, chạy golden_int trên qparams hiện có (None nếu chưa có)."""
    import data
    import golden_int
    f = config.export_dir_for(run) / "qparams.npz"
    if not f.exists():
        return None
    _, _, x_te, y_te = data.load_arrays()
    acc, pred = golden_int.accuracy(golden_int.load_qparams(f), x_te, y_te)
    per = [float((pred[y_te == k] == k).mean() * 100) for k in range(4)]
    return dict(int=float(acc * 100), per_class=per)


def fmt(x, nd=2):
    return "–" if x is None else f"{x:.{nd}f}".replace(".", ",")
```

- `golden_check`: chạy golden model trên `qparams.npz` hiện có, trả accuracy số nguyên và accuracy từng lớp.
- `fmt`: định dạng số kiểu Việt Nam (dấu phẩy thập phân), ví dụ 87.6 → "87,60".

`model/kiem_chung.py` (dòng 240–267):

```python
def status_text(key, log):
    st = log.get(key, {})
    if st.get("trang_thai") == "laptop":
        return f"✅ Đã kiểm chứng trên máy `{st.get('may')}` ({st.get('ngay')})"
    if MODELS[key]["ai_ref"] is None:
        return "⛔ Chưa chạy – chỉ là đề xuất, chưa có số liệu"
    return "⚠️ Chưa kiểm chứng – số liệu do AI chạy trên máy cloud"


def build_table(log, quick=False):
    """Tính lại mọi số liệu, viết docs/so_sanh_5_mo_hinh.md và vẽ hình so sánh."""
    rows = results_rows()
    info = {}
    for k in ORDER:
        m = MODELS[k]
        hw = hw_numbers(m["run"], m["conv1_bits"])
        g = golden_check(m["run"])
        r = rows.get(m["run"])
        train_min = sum(rows[t][2] for t in m["train_runs"] if t in rows) if r else None
        info[k] = dict(hw=hw, g=g, float=r[1] if r else None, val=r[0] if r else None, train_min=train_min)
        if quick and g is not None:
            ref = m["ai_ref"]["int"] if m["ai_ref"] else None
            ok = ref is not None and abs(g["int"] - ref) < 0.01
            log.setdefault(k, {})["nhanh"] = dict(ngay=now(), may=machine(), int=round(g["int"], 2), khop=ok)
    write_doc(info, log)
    write_results_summary(info, log)
    draw_figure(info)
    return info
```

- `status_text`: chuỗi trạng thái của mô hình: đã kiểm chứng trên máy nào, hay vẫn là số do AI chạy trên cloud, hay chưa chạy.
- `build_table`: với mỗi mô hình, tính số liệu phần cứng, chạy golden model, đọc kết quả huấn luyện, rồi gọi 3 hàm ghi bảng `docs/so_sanh_5_mo_hinh.md`, ghi mục tóm tắt đầu `results.md` và vẽ hình. Chế độ `nhanh` còn so accuracy số nguyên với số đã ghi trước đây (khớp nếu chênh dưới 0,01 điểm).

`model/kiem_chung.py` (dòng 270–300):

```python
SUMMARY_HEAD = "## 5 mô hình chính (đang dùng)"


def write_results_summary(info, log):
    """Ghi/thay mục tóm tắt 5 mô hình chính ở ĐẦU model/results.md (ngay dưới tiêu đề)."""
    rows = []
    for k in ORDER:
        m, I = MODELS[k], info[k]
        g = I["g"]
        rows.append(f"| **{k}** | {m['vai_tro']} | `{m['run']}` | "
                    f"{fmt(I['float']) + '%' if I['float'] else '–'} | "
                    f"**{fmt(g['int']) + '%' if g else '–'}** | {fmt(I['hw']['macs'] / 1e6, 1)} triệu | "
                    f"{fmt(I['hw']['w_kb'], 1)} KB | {status_text(k, log)} |")
    body = (f"{SUMMARY_HEAD}\n\n"
            "> Mục này **tự sinh** bởi `python model/kiem_chung.py` (cập nhật " + now() + "). "
            "Bảng đầy đủ: [`docs/so_sanh_5_mo_hinh.md`](so_sanh_5_mo_hinh.md); "
            "cách kiểm chứng: [`docs/KIEM_CHUNG.md`](KIEM_CHUNG.md).\n"
            "> Các bảng và mục bên dưới là nhật ký mọi thí nghiệm (kể cả mô hình không dùng).\n\n"
            "| Mã | Vai trò | Lượt chạy (tên mục chi tiết bên dưới) | Test float | Test số nguyên (FPGA) | "
            "MAC/ảnh | Trọng số | Trạng thái |\n|---|---|---|---|---|---|---|---|\n"
            + "\n".join(rows) + "\n\n")
    f = config.RESULTS_FILE
    text = f.read_text()
    if SUMMARY_HEAD in text:                                  # thay mục cũ
        a = text.index(SUMMARY_HEAD)
        b = text.find("\n## ", a + len(SUMMARY_HEAD))
        text = text[:a] + body + (text[b + 1:] if b != -1 else "")
    else:                                                     # chèn ngay sau dòng tiêu đề "# ..."
        first, rest = text.split("\n", 1)
        text = first + "\n\n" + body + rest.lstrip("\n")
    f.write_text(label_sections(text, log))
```

Ghi (hoặc thay) mục `## 5 mô hình chính (đang dùng)` ở **đầu** `results.md`: bảng tóm tắt vai trò, tên lượt chạy, accuracy số thực/số nguyên, MAC, dung lượng, trạng thái.

`model/kiem_chung.py` (dòng 303–343):

```python
# Các lượt nhóm đã chạy tay trên laptop theo file hướng dẫn (24/11/2026), không qua kiem_chung.py
LAPTOP_MANUAL = {"A_8_16_32", "B_16_32_64", "C_32_64_128", "D_16_32_64_noBN"}
TAG_OK, TAG_AI = "> ✅ **Chạy thật trên máy nhóm**", "> ⚠️ **Số do AI chạy trên máy cloud**"


def laptop_runs(log, final_only=False):
    """Các lượt chạy thật trên máy nhóm. final_only=True: chỉ lượt cuối (đã đánh giá + lượng tử hoá trên máy
    nhóm); lượt trung gian (vd. E_opt_cnn+cinic) chỉ được huấn luyện lại, mục lượng tử hoá của nó vẫn là số AI."""
    runs = set(LAPTOP_MANUAL) | set(log.get("nhieu_seed", {}).get("runs", []))   # + lượt thêm seed (nhieu_seed.py)
    for k, m in MODELS.items():
        if log.get(k, {}).get("trang_thai") == "laptop":
            runs.update([m["run"]] if final_only else m["train_runs"] + [m["run"]])
    return runs


def label_sections(text, log):
    """Gắn nhãn nguồn số liệu ngay dưới mỗi mục '## ...' của results.md (xoá nhãn cũ rồi ghi lại)."""
    ok, ok_final = laptop_runs(log), laptop_runs(log, final_only=True)
    lines, out, i = text.split("\n"), [], 0
    while i < len(lines):
        ln = lines[i]
        out.append(ln)
        i += 1
        if not ln.startswith("## ") or ln.startswith((SUMMARY_HEAD, "## Ảnh thật", "## Nhiều seed")):  # mục tự ghi nguồn
            continue
        while i + 1 < len(lines) and lines[i] == "" and lines[i + 1].startswith((TAG_OK, TAG_AI)):
            i += 2                                            # bỏ nhãn cũ
        title = ln[3:]
        if title.startswith("So sánh kiến trúc"):
            rows = [r for r in results_rows()]
            mine = [r for r in rows if r in ok]
            others = [r for r in rows if r not in ok]
            tag = (f"{TAG_OK}: {', '.join(f'`{r}`' for r in mine)}.\n\n"
                   f"{TAG_AI} – chưa huấn luyện lại trên máy nhóm, chỉ để tham khảo: "
                   f"{', '.join(f'`{r}`' for r in others)}.")
        else:
            run = title.split(" – ", 1)[1].strip() if " – " in title else "B_16_32_64"
            tag = (f"{TAG_OK} (`{run}`)." if run in ok_final else
                   f"{TAG_AI} (`{run}`) – chưa huấn luyện lại trên máy nhóm, chỉ để tham khảo.")
        out += ["", tag]
    return "\n".join(out)
```

Gắn nhãn nguồn số liệu dưới mỗi mục `## ...` trong `results.md`: "✅ Chạy thật trên máy nhóm" hoặc "⚠️ Số do AI chạy trên máy cloud". `laptop_runs` liệt kê những lượt chạy đã được chạy lại trên máy nhóm (4 mô hình gốc chạy tay, các mô hình đã kiểm chứng, các seed thêm). Mục đích: người đọc `results.md` biết ngay số nào tin được.

`model/kiem_chung.py` (dòng 346–358):

```python
def extra_results():
    """Đọc kết quả ảnh thật (anh_that.py) và nhiều seed (nhieu_seed.py) từ results.md, nếu đã chạy."""
    text = RESULTS_FILE.read_text(encoding="utf-8") if RESULTS_FILE.exists() else ""
    real, seeds = {}, {}
    sec = re.search(r"^## Ảnh thật.*?(?=^## |\Z)", text, re.M | re.S)
    if sec:
        for k, v, ci in re.findall(r"^\| \*\*(\w+)\*\* \| [^|]+\| \*\*([\d,]+)%\*\* ± (\d+)", sec.group(0), re.M):
            real[k] = f"{v}% ± {ci}"
    for k, body in re.findall(r"^## Nhiều seed – (\w+)\n(.*?)(?=^## |\Z)", text, re.M | re.S):
        m = re.search(r"\*\*(\d+) lần chạy – test số nguyên: ([\d,]+)% ± ([\d,]+)\*\*", body)
        if m:
            seeds[k] = f"**{m.group(2)}% ± {m.group(3)}** ({m.group(1)} seed)"
    return real, seeds
```

Dùng biểu thức chính quy (regex) để đọc lại kết quả ảnh thật (do `anh_that.py` ghi) và kết quả nhiều seed (do `nhieu_seed.py` ghi) từ `results.md`, đưa vào bảng so sánh.

`model/kiem_chung.py` (dòng 361–479):

```python
def write_doc(info, log):
    cols = ORDER
    head = "| | " + " | ".join(f"**{k}**<br>{MODELS[k]['vai_tro']}" for k in cols) + " |"
    sep = "|---|" + "---|" * len(cols)

    def row(name, fn):
        return f"| {name} | " + " | ".join(fn(k) for k in cols) + " |"

    def ms(k, dsp, mhz):
        return fmt(info[k]["hw"]["macs"] / (dsp * mhz * 1e6) * 1000, 1) + " ms"

    I = info
    real, seeds = extra_results()
    table = "\n".join([
        head, sep,
        row("Tên lượt chạy (thư mục `model/exports/export*`)", lambda k: f"`{MODELS[k]['run']}`"),
        row("**Test số nguyên** (đúng kết quả FPGA)", lambda k: f"**{fmt(I[k]['g']['int'])}%**" if I[k]["g"] else "–"),
        row("Test số nguyên – trung bình nhiều seed", lambda k: seeds.get(k, "chưa chạy")),
        row("Ảnh thật 108 ảnh (số nguyên, ± khoảng tin cậy 95%)", lambda k: real.get(k, "–")),
        row("Test float (PyTorch)", lambda k: f"{fmt(I[k]['float'])}%" if I[k]["float"] else "–"),
        row("Val float (dùng để chọn)", lambda k: f"{fmt(I[k]['val'])}%" if I[k]["val"] else "–"),
        row("Số đã ghi trước đây (float / số nguyên)",
            lambda k: f"{fmt(MODELS[k]['ai_ref']['float'])}% / {fmt(MODELS[k]['ai_ref']['int'])}%"
            if MODELS[k]["ai_ref"] else "–"),
        row("Accuracy từng lớp (số nguyên)<br>cat / dog / deer / horse",
            lambda k: " / ".join(fmt(v, 1) for v in I[k]["g"]["per_class"]) if I[k]["g"] else "–"),
        row("Số tầng conv", lambda k: str(I[k]["hw"]["layers"])),
        row("Tham số", lambda k: f"{I[k]['hw']['params']:,}".replace(",", ".")),
        row("Trọng số thật (W int8 – conv1 int16 nếu có; bias int32)",
            lambda k: f"{fmt(I[k]['hw']['w_kb'], 1)} KB"),
        row("BRAM ước lượng (trọng số + bộ đệm ảnh)", lambda k: f"~{I[k]['hw']['bram_pct']:.0f}%"),
        row("Phép nhân–cộng (MAC) / ảnh", lambda k: f"{fmt(I[k]['hw']['macs'] / 1e6, 1)} triệu"),
        row("Thời gian/ảnh – 16 DSP @ 20 MHz*", lambda k: ms(k, 16, 20)),
        row("Thời gian/ảnh – 16 DSP @ 100 MHz*", lambda k: ms(k, 16, 100)),
        row("Thời gian/ảnh – 64 DSP @ 100 MHz*", lambda k: ms(k, 64, 100)),
        row("Conv1", lambda k: f"int{MODELS[k]['conv1_bits']}"),
        row("Dữ liệu cần", lambda k: "CIFAR + CINIC-10" if MODELS[k]["cinic"] else "CIFAR"),
        row("Thời gian huấn luyện (theo results.md)",
            lambda k: f"{fmt(I[k]['train_min'], 0)} phút" if I[k]["train_min"] else MODELS[k]["du_kien"]),
        row("Cần mạng thầy E", lambda k: "có" if MODELS[k]["needs_teacher"] else "không"),
        row("**Trạng thái**", lambda k: status_text(k, log)),
    ])
    quick_lines = []
    for k in cols:
        n = log.get(k, {}).get("nhanh")
        if n:
            mark = "khớp số đã ghi ✅" if n["khop"] else ("chưa có số để so" if not MODELS[k]["ai_ref"]
                                                         else "KHÁC số đã ghi ⚠️")
            quick_lines.append(f"| {k} | {n['ngay']} | `{n['may']}` | {fmt(n['int'])}% | {mark} |")
    quick = ("Chưa chạy `python model/kiem_chung.py nhanh`." if not quick_lines else
             "| Mô hình | Ngày | Máy | Test số nguyên | So với số đã ghi |\n|---|---|---|---|---|\n"
             + "\n".join(quick_lines))
    doc = f"""# So sánh 5 mô hình chính – LSI Design Contest 2027

> File này **tự sinh** bởi `python model/kiem_chung.py` – không sửa tay (sửa sẽ bị ghi đè).
> Cập nhật lần cuối: {now()}. Số liệu từng mô hình lấy từ máy ghi ở dòng **Trạng thái**.

Mọi accuracy đo trên **4.000 ảnh test CIFAR-4**. "Test số nguyên" = kết quả của `golden_int.py`, tức đúng kết
quả mạch FPGA sẽ cho ra. Quy trình kiểm chứng: [`docs/KIEM_CHUNG.md`](KIEM_CHUNG.md).

## Bảng so sánh

{table}

\\*Ước lượng lý thuyết = MAC ÷ (số DSP × tần số), giả sử DSP bận 100%; mạch thật chậm hơn khoảng 20–40%.
Clock gốc của board là 20 MHz; muốn 100 MHz phải dùng MMCM. Camera ~30 khung/giây = 33 ms/khung.
BRAM: chip có 1.620 Kb ≈ 202 KB; ước lượng = trọng số + bản đồ vào/ra lớn nhất (uint8), chưa tính phần
BRAM bị lẻ khối 18 Kb và các bộ đệm dòng – thực tế cao hơn. Trên ~80% là chật.

![So sánh độ chính xác và số phép tính](../model/figures/so_sanh_5_mo_hinh.png)

## Nhận xét từ kết quả hiện tại (tự động)

{findings(info)}

## Ý nghĩa trạng thái

| Ký hiệu | Nghĩa |
|---|---|
| ✅ Đã kiểm chứng | Huấn luyện lại từ đầu trên máy của nhóm bằng `kiem_chung.py`; mọi số trong cột là của máy đó |
| ⚠️ Chưa kiểm chứng | Số liệu do AI (Claude) chạy trên máy cloud ở nhánh `exp/opt-acc-90`; chưa chạy lại trên máy nhóm |
| ⛔ Chưa chạy | Kiến trúc mới chỉ được đề xuất, chưa huấn luyện lần nào – chưa có số liệu |

## Kiểm tra nhanh (golden model trên tham số có sẵn)

{quick}

## Ghi chú từng mô hình

- **B – Cơ bản:** mô hình nhóm đã học (3 conv). Dễ hiểu, nhỏ, nhanh; độ chính xác ~80%.
- **B3c – ★ CHỌN ĐI THI (chốt 26/11/2026):** thân B + 1 conv 64→128 ở 4×4. Ít phép tính nhất trong nhóm >85%
  (4,0 triệu MAC – nhanh gấp ~3–5 lần E/E2/E3d), BRAM ~55% nên còn chỗ cho phần điều khiển. Cần CINIC.
  Lý do chọn: cuộc thi chấm chủ yếu tốc độ; B3c đổi ~3 điểm % độ chính xác lấy tốc độ gấp nhiều lần.
- **E – Chính xác cao:** VGG rút gọn, cặp conv kép ở 16×16. Chậm nhất; **cũng là mạng thầy** (distillation) cho
  E2 và E3d, nên phải chạy E trước.
- **E2 – Cân bằng:** như E nhưng cặp conv kép ở 8×8 → cùng tham số, ít hơn 36% phép tính.
  Trước khi kiểm chứng, 5 lần AI huấn luyện cho 89,45–90,30% (dao động giữa các lần chạy khá lớn).
- **E3d – Thử nghiệm mới:** 5 conv hẹp hơn (24/48/64/64/112), ít phép tính nhất trong nhóm ~90%; đổi lại RTL
  thêm 1 tầng. Lần đầu được huấn luyện chính là lần kiểm chứng trên máy nhóm (không có số AI để so).
- Các bản `+cinic` học thêm 84.000 ảnh ImageNet 32×32 (CINIC-10), đã loại ảnh gốc CIFAR và ảnh trùng tập test;
  sau đó tinh chỉnh 15 epoch chỉ trên CIFAR. Conv1 dùng trọng số int16 (int16 × uint8 vẫn vừa 1 DSP48E1).
- Lệnh huấn luyện các bản `+cinic` được dựng lại từ ghi chú commit của nhánh exp (`--cifar-repeat 2`,
  tinh chỉnh `--lr 0.005 --warmup 0`, distillation alpha 0,7 / T 4). Kết quả trên máy nhóm có thể lệch
  vài phần mười % so với số AI.

## Các mô hình khác

Mọi mô hình **ngoài 5 mô hình trên** trong `model/results.md` và `docs/so_sanh_mo_hinh.md` là **số do AI chạy trên
máy cloud**, chưa huấn luyện lại trên máy nhóm – chỉ để tham khảo (trừ A, C, D: nhóm đã chạy tay ngày 24/11/2026).

### Hai kiến trúc mới không chọn (chưa từng chạy – chỉ là đánh giá trên giấy)

| Kiến trúc | Trọng số / MAC | Đánh giá |
|---|---|---|
| `E3a_w112` (E2 rộng hơn) | ~150 KB / 13,7 triệu | Tiềm năng thấp–vừa: mở rộng thêm cho lợi ích giảm dần (E chỉ hơn E2 0,3 điểm), BRAM càng chật |
| `T_wide_teacher` | 522 KB / 49 triệu | Không vừa chip (202 KB BRAM) – chỉ làm mạng thầy; distillation trước đây cho kết quả không ổn định; tốn thời gian nhất |
"""
    DOC_FILE.write_text(doc)
    print(f"✓ Đã cập nhật {DOC_FILE.relative_to(REPO)}")
```

**Sinh file `docs/so_sanh_5_mo_hinh.md`.** Hàm `row(name, fn)` tạo một hàng bảng bằng cách gọi `fn(k)` cho từng mô hình. Bảng gồm: test số nguyên, trung bình nhiều seed, ảnh thật, test/val số thực, accuracy từng lớp, số tầng, tham số, dung lượng, BRAM, MAC, thời gian ước lượng (hàm `ms`: MAC ÷ (số DSP × tần số) theo 3 cấu hình), số bit conv1, dữ liệu cần, thời gian huấn luyện, trạng thái. Phần chữ phía dưới là chú thích và ghi chú từng mô hình, viết sẵn trong chuỗi `f"""..."""`. Vì file được sinh tự động, **không sửa tay** `so_sanh_5_mo_hinh.md`.

Công thức thời gian: `ms(k, 16, 20)` = MAC / (16 × 20·10⁶) × 1000. Với B3c: 3.989.504 / 320.000.000 × 1000 = **12,47 ms**.

`model/kiem_chung.py` (dòng 482–504):

```python
def findings(info):
    done = [k for k in ORDER if info[k]["g"]]
    if not done:
        return "Chưa có kết quả số nguyên."
    acc = {k: info[k]["g"]["int"] for k in done}
    mac = {k: info[k]["hw"]["macs"] / 1e6 for k in done}
    best = max(done, key=acc.get)
    near = [k for k in done if acc[k] >= acc[best] - 0.5]
    lean = min(near, key=mac.get)
    fast = min((k for k in done if acc[k] >= 85), key=mac.get, default=None)
    out = [f"- **Chính xác nhất:** {best} – {fmt(acc[best])}% ({fmt(mac[best], 1)} triệu MAC/ảnh).",
           f"- **Gần bằng mức cao nhất (kém ≤ 0,5 điểm) mà ít phép tính nhất:** {lean} – {fmt(acc[lean])}% "
           f"với {fmt(mac[lean], 1)} triệu MAC/ảnh"
           + (f" (ít hơn {best} {fmt((1 - mac[lean] / mac[best]) * 100, 0)}%)." if lean != best else ".")]
    if fast:
        out.append(f"- **Nhanh nhất trong nhóm ≥ 85%:** {fast} – {fmt(acc[fast])}% với {fmt(mac[fast], 1)} triệu MAC/ảnh.")
    diffs = [f"{k} {'+' if acc[k] - MODELS[k]['ai_ref']['int'] >= 0 else ''}"
             f"{fmt(acc[k] - MODELS[k]['ai_ref']['int'])}" for k in done if MODELS[k]["ai_ref"]]
    out.append("- **Chênh với số đã ghi trước khi kiểm chứng (điểm %):** " + ", ".join(diffs)
               + ". Chênh vài phần mười là dao động bình thường giữa hai máy.")
    out.append("- Mỗi mô hình mới chạy **1 lần** (1 seed); chênh nhau dưới ~0,5 điểm chưa đủ để kết luận "
               "mô hình nào chắc chắn tốt hơn.")
    return "\n".join(out)
```

Tự rút nhận xét từ số liệu: mô hình chính xác nhất, mô hình gần bằng mức cao nhất (kém ≤ 0,5 điểm) mà ít MAC nhất, mô hình nhanh nhất trong nhóm ≥ 85% (chính là B3c), và chênh lệch so với số đã ghi trước đây.

`model/kiem_chung.py` (dòng 507–532):

```python
def draw_figure(info):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6.4, 4))
    chua = []
    for k in ORDER:
        if not info[k]["g"]:
            chua.append(k)
            continue
        acc, mac = info[k]["g"]["int"], info[k]["hw"]["macs"] / 1e6
        ax.scatter(mac, acc, s=info[k]["hw"]["w_kb"] * 3, alpha=0.6)
        ax.annotate(f"{k}\n{acc:.2f}%".replace(".", ","), (mac, acc), textcoords="offset points",
                    xytext=(8, -4), fontsize=9)
    if chua:
        ax.text(0.99, 0.02, "Chưa có số liệu: " + ", ".join(chua), transform=ax.transAxes,
                ha="right", fontsize=8, color="0.4")
    ax.set_xlabel("Triệu phép nhân–cộng (MAC) mỗi ảnh  (càng ít càng nhanh)")
    ax.set_ylabel("Test số nguyên (%)")
    ax.set_title("5 mô hình: độ chính xác và khối lượng tính\n(kích thước chấm ~ dung lượng trọng số)")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_FILE, dpi=120)
    plt.close(fig)
```

Vẽ biểu đồ phân tán: trục ngang là MAC (càng ít càng nhanh), trục dọc là accuracy số nguyên, kích thước chấm tỉ lệ với dung lượng trọng số. Lưu ra `model/figures/so_sanh_5_mo_hinh.png`.

`model/kiem_chung.py` (dòng 535–563):

```python
# ---- Chạy lại một mô hình ------------------------------------------------------------------------------
def verify_model(key, log, args):
    m = MODELS[key]
    st = log.setdefault(key, {})
    done = [] if args.lam_lai else st.get("buoc_xong", [])
    logf = config.CKPT_DIR / f"kiem_chung_{key}.txt"
    config.CKPT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"\n{'=' * 78}\n▶ Mô hình {key} – {m['vai_tro']}  ({m['run']}), dự kiến {m['du_kien']}\n{'=' * 78}")
    if done:
        print(f"(Chạy tiếp: bỏ qua {len(done)} bước đã xong ở lần trước. Muốn làm lại từ đầu: --lam-lai)")
    t0 = time.time()
    for i, cmd in enumerate(m["stages"]):
        if i in done:
            continue
        run_step(cmd, logf, args.thu)
        if not args.thu:
            done.append(i)
            st["buoc_xong"] = done
            save_log(log)
    if args.thu:
        print(f"✓ Chạy thử {key} xong ({(time.time() - t0) / 60:.1f} phút)")
        return
    st.update(trang_thai="laptop", ngay=now(), may=machine(), buoc_xong=[], ghi_chu="Chạy bằng kiem_chung.py")
    save_log(log)
    info = build_table(log)
    g = info[key]["g"]
    msg = (f"Kiểm chứng {key} ({m['run']}) trên {machine()}: float {fmt(info[key]['float'])}%, "
           f"số nguyên {fmt(g['int'] if g else None)}%")
    commit_push(msg, [m["run"], *m["train_runs"]], not args.khong_push)
```


**Chạy lại một mô hình:** duyệt danh sách `stages`, bỏ qua các bước đã xong (trừ khi có `--lam-lai`), chạy từng bước bằng `run_step`, ghi lại bước đã xong sau mỗi bước. Xong hết: đánh dấu mô hình "đã kiểm chứng trên máy này", vẽ lại bảng, commit và push với thông điệp ghi accuracy số thực và số nguyên.

`model/kiem_chung.py` (dòng 566–609):

```python
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("viec", nargs="+", help="nhanh | bang | tatca | B B3c E E2 E3d")
    ap.add_argument("--khong-push", action="store_true")
    ap.add_argument("--lam-lai", action="store_true")
    ap.add_argument("--thu", action="store_true")
    args = ap.parse_args()
    log = load_log()
    if not config.DATA_FILE.exists():
        sys.exit("✗ Chưa có data/cifar4.npz – chạy: python model/prepare_cifar4.py")

    if args.viec in (["nhanh"], ["bang"]):
        quick = args.viec == ["nhanh"]
        print("Đang chạy golden model số nguyên cho các mô hình có tham số sẵn (vài phút)..." if quick
              else "Đang vẽ lại bảng so sánh...")
        info = build_table(log, quick=quick)
        save_log(log)
        print(f"\n{'Mô hình':6s} {'Số nguyên':>10s} {'Số đã ghi':>10s}  Trạng thái")
        for k in ORDER:
            g, ref = info[k]["g"], MODELS[k]["ai_ref"]
            pct = lambda v: "–" if v is None else fmt(v) + "%"
            print(f"{k:6s} {pct(g['int'] if g else None):>10s} {pct(ref['int'] if ref else None):>10s}  "
                  f"{status_text(k, log)}")
        if not args.thu:
            commit_push("Kiểm tra nhanh 5 mô hình" if quick else "Cập nhật bảng so sánh 5 mô hình",
                        [MODELS[k]["run"] for k in ORDER], not args.khong_push)
        return

    keys = ORDER if args.viec == ["tatca"] else args.viec
    bad = [k for k in keys if k not in MODELS]
    if bad:
        sys.exit(f"✗ Không biết mô hình {bad}. Chọn trong: {', '.join(ORDER)} (hoặc nhanh / bang / tatca)")
    teacher_ckpt = config.CKPT_DIR / f"{TEACHER}.pt"
    if any(MODELS[k]["needs_teacher"] for k in keys) and "E" not in keys and not teacher_ckpt.exists():
        print(f"ℹ E2/E3d cần mạng thầy {TEACHER} mà máy chưa có checkpoint -> chạy thêm E trước.")
        keys = ["E", *keys]
    keys = [k for k in ORDER if k in keys]               # đúng thứ tự phụ thuộc
    if any(MODELS[k]["cinic"] for k in keys):
        ensure_cinic(args.thu)
    total = ", ".join(f"{k} ({MODELS[k]['du_kien']})" for k in keys)
    print(f"Sẽ kiểm chứng: {total}")
    for k in keys:
        verify_model(k, log, args)
    print("\n✓ Xong. Xem bảng: docs/so_sanh_5_mo_hinh.md")
```

Phần `main`:
- `nhanh` hoặc `bang`: chỉ tính lại bảng (không huấn luyện), in kết quả, commit.
- Còn lại: xác định danh sách mô hình (`tatca` = cả 5). Nếu cần mạng thầy mà chưa có checkpoint E thì tự thêm E vào trước. Sắp xếp theo thứ tự phụ thuộc, chuẩn bị CINIC nếu cần, rồi chạy `verify_model` cho từng mô hình.

---

## 14. Công cụ trong `documentation/tools/`

Ba script này **không thuộc quy trình tạo mô hình**. Chúng dùng để kiểm tra số liệu và vẽ hình cho bộ tài liệu, và không sửa file nào của mô hình. Chúng chạy từ thư mục gốc repo, tự thêm `model/` vào đường dẫn tìm module để dùng lại code của dự án.

### 14.1. `documentation/tools/check_cinic_leak.py`

**Làm gì:** kiểm tra **rò rỉ dữ liệu**: có ảnh nào trong 84.000 ảnh CINIC **gần giống** (không cần trùng tuyệt đối) một ảnh test CIFAR không. Nếu có, mạng có thể đã "thấy trước" đề thi và accuracy test bị cao hơn thực tế.
**Chạy:** `python documentation/tools/check_cinic_leak.py` (vài phút).

<details><summary>Phần đầu file <code>documentation/tools/check_cinic_leak.py</code>: docstring và import (dòng 1–25), bấm để xem</summary>

```python
"""Đo ảnh GẦN TRÙNG giữa dữ liệu huấn luyện thêm (CINIC, 84.000 ảnh) và 4.000 ảnh test CIFAR-4.

Vì sao: prepare_cinic4.py chỉ loại ảnh trùng TUYỆT ĐỐI từng pixel (dòng 53–57). Một ảnh test có "bản sao" hơi
khác (cắt lệch, nén lại, lật ngang) trong dữ liệu train sẽ làm accuracy test cao hơn thực tế (rò rỉ – leakage).
Để có mốc so sánh, script đo cùng chỉ số giữa CIFAR train (20.000 ảnh) và CIFAR test: chính CIFAR-10 cũng
được biết là có một ít ảnh test gần trùng ảnh train.

Cách đo: với mỗi ảnh test (và bản lật ngang của nó), tìm ảnh train giống nhất theo hệ số tương quan
(correlation) trên ảnh thu nhỏ 16×16, rồi tính lại hệ số tương quan trên ảnh đầy đủ 32×32 cho cặp đó.
Tương quan 1,0 = giống hệt (sai khác chỉ ở độ sáng/tương phản). Ngưỡng nào là "trùng" phải xem bằng mắt:
script lưu hình các cặp giống nhất để kiểm tra.

Chạy từ thư mục gốc repo (cần data/cifar4.npz và data/cinic4_extra.npz, vài phút trên CPU):
    python documentation/tools/check_cinic_leak.py
"""

from pathlib import Path

import numpy as np
import torch

REPO = Path(__file__).resolve().parents[2]
OUT_FIG = REPO / "documentation" / "assets" / "other_visualizations" / "cinic_near_duplicates.png"
CLASSES = ["cat", "dog", "deer", "horse"]
THRESHOLDS = (0.99, 0.98, 0.97, 0.95, 0.90)
```

</details>

`documentation/tools/check_cinic_leak.py` (dòng 28–35):

```python
def feat(x, size):
    """(N,32,32,3) uint8 -> vector đã trừ trung bình và chuẩn hoá độ dài 1 (tích vô hướng = hệ số tương quan)."""
    t = torch.from_numpy(x).float().permute(0, 3, 1, 2)
    if size != 32:
        t = torch.nn.functional.avg_pool2d(t, 32 // size)
    t = t.flatten(1)
    t = t - t.mean(1, keepdim=True)
    return t / t.norm(dim=1, keepdim=True).clamp_min(1e-6)
```

Biến mỗi ảnh thành một vector đặc trưng:
- `avg_pool2d` thu nhỏ ảnh (ví dụ 32×32 → 16×16) bằng cách lấy trung bình từng ô, để so sánh nhanh hơn và bớt nhạy với lệch vài pixel.
- Trừ trung bình rồi chia cho độ dài vector. Khi đó **tích vô hướng của hai vector chính là hệ số tương quan** (correlation) giữa hai ảnh: 1 là giống hệt (chỉ khác độ sáng/tương phản), 0 là không liên quan.

`documentation/tools/check_cinic_leak.py` (dòng 38–52):

```python
def best_match(x_query, x_pool, chunk=8192):
    """Với mỗi ảnh query (xét cả bản lật ngang): chỉ số ảnh giống nhất trong pool và tương quan ở 32×32."""
    q = torch.cat([feat(x_query, 16), feat(x_query[:, :, ::-1].copy(), 16)])   # [ảnh gốc; ảnh lật]
    best_s = torch.full((len(q),), -2.0)
    best_i = torch.zeros(len(q), dtype=torch.long)
    for a in range(0, len(x_pool), chunk):
        s, i = (q @ feat(x_pool[a:a + chunk], 16).T).max(1)
        better = s > best_s
        best_s[better], best_i[better] = s[better], i[better] + a
    n = len(x_query)
    flip = best_s[n:] > best_s[:n]                                       # bản lật giống hơn?
    idx = torch.where(flip, best_i[n:], best_i[:n]).numpy()
    xq = np.where(flip.numpy()[:, None, None, None], x_query[:, :, ::-1], x_query)
    full = (feat(np.ascontiguousarray(xq), 32) * feat(x_pool[idx], 32)).sum(1).numpy()
    return idx, full, flip.numpy()
```

Với mỗi ảnh test (xét cả bản lật ngang), tìm ảnh CINIC có tương quan cao nhất:
- `q @ feat(...).T`: nhân ma trận tính tương quan giữa mọi ảnh test và một nhóm 8.192 ảnh CINIC cùng lúc (chia nhóm để không hết RAM).
- Giữ lại ảnh CINIC giống nhất cho từng ảnh test, so bản gốc với bản lật xem bản nào giống hơn.
- Tính lại tương quan trên ảnh đầy đủ 32×32 cho cặp giống nhất đó.

`documentation/tools/check_cinic_leak.py` (dòng 55–59):

```python
def report(name, corr, same_label):
    print(f"\n{name}: số ảnh test (trên 4.000) có ảnh train tương quan ≥ ngưỡng (ở 32×32)")
    for t in THRESHOLDS:
        m = corr >= t
        print(f"  ≥ {t:.2f}: {m.sum():4d} ảnh ({m.mean() * 100:.2f}%), trong đó cùng nhãn {(m & same_label).sum()}")
```

In số ảnh test có ảnh giống với tương quan ≥ 0,99 / 0,98 / 0,97 / 0,95 / 0,90, kèm số cặp cùng nhãn.

`documentation/tools/check_cinic_leak.py` (dòng 62–83):

```python
def save_pairs(x_te, y_te, x_tr, y_tr, idx, corr, flip, n=24):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    order = np.argsort(-corr)[:n]
    fig, axes = plt.subplots(4, 12, figsize=(14, 5.6))
    for k, i in enumerate(order):
        r, c = divmod(k, 6)
        a, b = axes[r, 2 * c], axes[r, 2 * c + 1]
        a.imshow(x_te[i])
        a.set_title(f"test {CLASSES[y_te[i]]}", fontsize=7)
        b.imshow(x_tr[idx[i]][:, ::-1] if flip[i] else x_tr[idx[i]])
        b.set_title(f"CINIC {CLASSES[y_tr[idx[i]]]}\nr={corr[i]:.3f}", fontsize=7)
        a.axis("off"), b.axis("off")
    fig.suptitle("24 cặp (ảnh test CIFAR, ảnh CINIC giống nhất) có tương quan cao nhất – kiểm tra bằng mắt", fontsize=10)
    fig.tight_layout()
    OUT_FIG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_FIG, dpi=110)
    plt.close(fig)
    print(f"\nĐã lưu {OUT_FIG.relative_to(REPO)} (cặp giống nhất đứng đầu; ảnh CINIC đã lật nếu bản lật giống hơn)")
    return order
```

Vẽ 24 cặp (ảnh test, ảnh CINIC giống nhất) có tương quan cao nhất thành một hình lưới 4 × 12, mỗi cặp ghi nhãn và hệ số r. `np.argsort(-corr)` sắp xếp giảm dần theo tương quan. Hình này để **kiểm tra bằng mắt**: con số tương quan cao chưa chắc là cùng một tấm ảnh, phải nhìn mới kết luận được.

`documentation/tools/check_cinic_leak.py` (dòng 86–100):

```python
def main():
    d = np.load(REPO / "data" / "cifar4.npz")
    c = np.load(REPO / "data" / "cinic4_extra.npz")
    x_tr, y_tr, x_te, y_te = d["x_train"], d["y_train"], d["x_test"], d["y_test"]
    torch.set_grad_enabled(False)

    idx_c, corr_c, flip_c = best_match(x_te, c["x"])
    idx_t, corr_t, _ = best_match(x_te, x_tr)
    report("CINIC (84.000 ảnh) ↔ test", corr_c, c["y"][idx_c] == y_te)
    report("Mốc so sánh – CIFAR train (20.000 ảnh) ↔ test", corr_t, y_tr[idx_t] == y_te)
    order = save_pairs(x_te, y_te, c["x"], c["y"], idx_c, corr_c, flip_c)
    print("\nTop 24 (chỉ số ảnh test, chỉ số CINIC, tương quan, cùng nhãn):")
    for i in order:
        print(f"  test {i:4d}  cinic {idx_c[i]:5d}  r={corr_c[i]:.4f}  {'cùng' if c['y'][idx_c[i]] == y_te[i] else 'khác'} nhãn")
    accuracy_by_subset(x_te, y_te, corr_c)
```

- Đo cho CINIC ↔ test, và để có **mốc so sánh** thì đo cả CIFAR train ↔ test (chính CIFAR-10 cũng có một ít ảnh test gần trùng ảnh train).
- Lưu hình 24 cặp giống nhất để kiểm tra bằng mắt.

`documentation/tools/check_cinic_leak.py` (dòng 103–120):

```python
def accuracy_by_subset(x_te, y_te, corr):
    """Accuracy số nguyên (golden, qparams có sẵn trong repo) của 5 mô hình trên từng nhóm ảnh test.
    B không học CINIC nên là ĐỐI CHỨNG: nếu B cũng đúng nhiều hơn ở nhóm 'trùng' thì nhóm đó chỉ là ảnh dễ."""
    import sys
    sys.path.insert(0, str(REPO / "model"))
    import config
    import golden_int
    from kiem_chung import MODELS, ORDER

    groups = [("tất cả", np.ones(len(y_te), bool)), ("r ≥ 0,90", corr >= 0.90),
              ("0,80 ≤ r < 0,90", (corr >= 0.80) & (corr < 0.90)), ("r < 0,90", corr < 0.90), ("r < 0,80", corr < 0.80)]
    print("\nAccuracy số nguyên (%) theo nhóm ảnh test – r = tương quan với ảnh CINIC giống nhất:")
    print(f"  {'':5s}" + "".join(f"{g:>17s}" for g, _ in groups))
    print(f"  {'số ảnh':5s}" + "".join(f"{int(m.sum()):>17d}" for _, m in groups))
    for k in ORDER:
        q = golden_int.load_qparams(config.export_dir_for(MODELS[k]["run"]) / "qparams.npz")
        ok = np.concatenate([golden_int.infer(x_te[i:i + 500], q).argmax(1) for i in range(0, len(x_te), 500)]) == y_te
        print(f"  {k:5s}" + "".join(f"{ok[m].mean() * 100:17.2f}" for _, m in groups))
```

**Phép thử đối chứng:** chia ảnh test thành nhóm theo mức giống CINIC (r ≥ 0,90, 0,80–0,90, r < 0,80), đo accuracy số nguyên của cả 5 mô hình trên từng nhóm. Mô hình B **không học CINIC**, nên là đối chứng: nếu B cũng đúng nhiều hơn ở nhóm "giống CINIC" thì nhóm đó chỉ là ảnh dễ, không phải do rò rỉ. Kết quả phép thử này nằm ở mục kiểm tra rò rỉ CINIC trong báo cáo.

### 14.2. `documentation/tools/verify_numbers.py`

**Làm gì:** kiểm tra lại các con số cốt lõi ghi trong tài liệu (tham số, MAC, kích thước đầu vào FC, accuracy số nguyên) bằng chính code của dự án. In `OK` hoặc `SAI` cho từng mục.
**Chạy:** `python documentation/tools/verify_numbers.py [--golden]`.

<details><summary>Phần đầu file <code>documentation/tools/verify_numbers.py</code>: docstring và import (dòng 1–21), bấm để xem</summary>

```python
"""Kiểm tra lại các con số cốt lõi trong tài liệu bằng chính code của dự án (không sửa file nào của dự án).

Chạy từ thư mục gốc repo, venv đang bật:
    python documentation/tools/verify_numbers.py            # tham số, MAC, kích thước tensor (vài giây)
    python documentation/tools/verify_numbers.py --golden   # + accuracy số nguyên của golden model (vài phút,
                                                            #   cần data/cifar4.npz và model/exports/export*/qparams.npz)

Mọi số "mong đợi" bên dưới là số đã ghi trong tài liệu. Script in OK / SAI cho từng mục.
"""

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "model"))          # để import config, net, ... như khi chạy python model/x.py

import torch  # noqa: E402

import config  # noqa: E402
import net  # noqa: E402
```

</details>

`documentation/tools/verify_numbers.py` (dòng 23–34):

```python
# Số liệu đã ghi trong tài liệu (file 04–08, 12)
EXPECTED = {
    "B": dict(run="B_16_32_64", params=27684, torch_params=27796, macs=2805760, flat=1024, golden=80.00),
    "B3c": dict(run="B3c_c4x4_128+cinic_ft", params=105636, torch_params=105876, macs=3989504, flat=2048,
                golden=87.60),
    "E": dict(run="E_opt_cnn+cinic_ft", params=138372, torch_params=138660, macs=19767296, flat=2048,
              golden=90.65),
    "E2": dict(run="E2_lite+cinic60_kdft", params=138372, torch_params=138660, macs=12689408, flat=2048,
               golden=89.60),
    "E3d": dict(run="E3d_deep5+cinic60_kdft", params=147524, torch_params=147836, macs=11582464, flat=1792,
                golden=90.25),
}
```

Số liệu mong đợi của 5 mô hình. Có 2 loại số tham số. Với B3c:
- `params = 105.636`: số tham số **trên phần cứng** (sau gộp BN, mỗi kênh 1 bias).
- `torch_params = 105.876`: số tham số **PyTorch học** khi huấn luyện. Chênh 240 vì lúc huấn luyện mỗi kênh conv có 2 tham số BN (γ, β) thay vì 1 bias: (16 + 32 + 64 + 128) × (2 − 1) = 240.

`documentation/tools/verify_numbers.py` (dòng 37–51):

```python
def check(label, got, want):
    ok = got == want if not isinstance(want, float) else abs(got - want) < 0.005
    print(f"  {'OK ' if ok else 'SAI'} {label:32s} code: {got}   tài liệu: {want}")
    return ok


def shapes(model):
    """In kích thước tensor sau mỗi module của features (giống bảng 3.1 trong file kiến trúc)."""
    x = torch.zeros(1, 3, 32, 32)
    print(f"    vào          {tuple(x.shape[1:])}")
    with torch.no_grad():
        for mod in model.features:
            x = mod(x)
            print(f"    {type(mod).__name__:12s} {tuple(x.shape[1:])}")
    return int(x.numel())
```

- `check`: so sánh số tính từ code với số trong tài liệu. Số thực thì cho phép sai dưới 0,005.
- `shapes`: cho một ảnh toàn số 0 đi qua từng tầng, in kích thước sau mỗi tầng, trả về số phần tử cuối cùng (chính là số đầu vào của FC: 2.048 với B3c).

`documentation/tools/verify_numbers.py` (dòng 54–79):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--golden", action="store_true", help="chạy thêm golden model số nguyên trên 4.000 ảnh test")
    args = ap.parse_args()
    all_ok = True
    for key, e in EXPECTED.items():
        print(f"\n== {key} ({e['run']}) ==")
        m = net.build(e["run"]).eval()
        flat = shapes(m)
        torch_params = sum(p.numel() for p in m.parameters() if p.requires_grad)
        all_ok &= check("tham số (sau gộp BN, count_params)", net.count_params(m), e["params"])
        all_ok &= check("tham số PyTorch học", torch_params, e["torch_params"])
        all_ok &= check("MAC / ảnh (count_macs)", net.count_macs(m), e["macs"])
        all_ok &= check("đầu vào Linear (flatten)", flat, e["flat"])
        if args.golden:
            import data
            import golden_int
            f = config.export_dir_for(e["run"]) / "qparams.npz"
            if not f.exists():
                print(f"  -- bỏ qua golden: chưa có {f}")
                continue
            _, _, x_te, y_te = data.load_arrays()
            acc, _ = golden_int.accuracy(golden_int.load_qparams(f), x_te, y_te)
            all_ok &= check("accuracy số nguyên (golden, %)", round(float(acc) * 100, 2), e["golden"])
    print("\nTẤT CẢ KHỚP" if all_ok else "\nCÓ MỤC KHÔNG KHỚP – xem dòng SAI ở trên")
    sys.exit(0 if all_ok else 1)
```

Với từng mô hình: dựng mạng, in kích thước từng tầng, kiểm tra tham số, MAC, đầu vào FC. Có `--golden` thì chạy thêm golden model trên 4.000 ảnh test. Thoát với mã 0 nếu tất cả khớp, mã 1 nếu có mục sai.

### 14.3. `documentation/tools/make_figures.py`

**Làm gì:** vẽ các sơ đồ kiến trúc (SVG) và biểu đồ cho thư mục `documentation/`, lấy số liệu trực tiếp từ code (`net.build`, `kiem_chung.MODELS`, `qparams.json`, `results.md`), không gõ tay con số nào. File dài 534 dòng, toàn bộ là code vẽ hình nên ở đây chỉ trích phần đầu và phần `main`.

`documentation/tools/make_figures.py` (dòng 1–39):

```python
"""Sinh sơ đồ (SVG) và biểu đồ cho bộ tài liệu, lấy số liệu TRỰC TIẾP từ source code của dự án.

Nguồn số liệu (không gõ tay con số nào):
  - Cấu trúc 5 mô hình, lệnh huấn luyện: model/net.py, model/kiem_chung.py (MODELS, ORDER)
  - Tham số / MAC / kích thước tensor: chạy net.build(...) của PyTorch
  - Thông số lượng tử hoá: model/exports/export*/qparams.json (đã commit)
  - Accuracy, thời gian huấn luyện, ma trận nhầm lẫn: model/results.md, docs/so_sanh_5_mo_hinh.md

Chạy từ thư mục gốc repo (venv có torch + matplotlib):
    python documentation/tools/make_figures.py
Chỉ ghi vào documentation/assets/. Không sửa file nào khác của dự án.
"""

import json
import re
import shutil
import sys
from pathlib import Path
from xml.sax.saxutils import escape

DOC = Path(__file__).resolve().parents[1]
REPO = DOC.parent
sys.path.insert(0, str(REPO / "model"))

import torch  # noqa: E402

import config  # noqa: E402
import kiem_chung  # noqa: E402
import net  # noqa: E402

ASSETS = DOC / "assets"
ARCH_DIR = ASSETS / "architecture_diagrams"
PIPE_DIR = ASSETS / "pipeline_diagrams"
VIS_DIR = ASSETS / "other_visualizations"
FIG_DIR = ASSETS / "project_figures"

ORDER = kiem_chung.ORDER                         # ["B", "B3c", "E", "E2", "E3d"]
MODELS = kiem_chung.MODELS
ARCH_NO = {k: i + 1 for i, k in enumerate(ORDER)}
```

`documentation/tools/make_figures.py` (dòng 518–534):

```python
def main():
    for d in (ARCH_DIR, PIPE_DIR, VIS_DIR, FIG_DIR):
        d.mkdir(parents=True, exist_ok=True)
    nums = summary_numbers()
    for k in ORDER:
        print("✓", arch_diagram(k).relative_to(REPO))
    pipeline_overview()
    training_loop()
    quant_flow()
    run_order()
    charts(nums)
    copied = copy_project_figures()
    print(f"✓ sơ đồ quy trình, biểu đồ, {len(copied)} hình của dự án -> {ASSETS.relative_to(REPO)}")


if __name__ == "__main__":
    main()
```

Các hàm chính:

| Hàm | Vẽ gì |
|---|---|
| `layer_table(run)` | Tính bảng từng tầng: kênh vào/ra, kích thước, tham số, MAC |
| `summary_numbers()` | Đọc số liệu chạy thật từ `docs/so_sanh_5_mo_hinh.md` |
| `arch_diagram(key)` | Sơ đồ kiến trúc của một mô hình (SVG) |
| `pipeline_overview()` | Sơ đồ toàn bộ quy trình từ dữ liệu đến `.mem` |
| `training_loop()` | Sơ đồ vòng lặp huấn luyện forward → loss → backward → step |
| `quant_flow()` | Sơ đồ các bước lượng tử hóa |
| `run_order()` | Thứ tự chạy các mô hình (E trước E2, E3d) |
| `charts(nums)` | Các biểu đồ so sánh accuracy, MAC, thời gian |
| `copy_project_figures()` | Chép một số hình có sẵn trong `model/figures/` sang thư mục tài liệu |

---

## 15. Tổng kết: một ảnh đi qua toàn bộ code

| Bước | File | Ảnh/dữ liệu ở dạng nào |
|---|---|---|
| 1 | `prepare_cifar4.py` | Mảng `(N, 32, 32, 3)` uint8, nhãn 0–3 trong `data/cifar4.npz` |
| 2 | `prepare_cinic4.py` | Thêm 84.000 ảnh ImageNet cùng định dạng trong `data/cinic4_extra.npz` |
| 3 | `data.py` | Tensor float `(batch, 3, 32, 32)` = pixel/256, đã crop, lật, Cutout ngẫu nhiên |
| 4–5 | `net.py`, `train.py` | Mạng số thực, trọng số float32, lưu ở `checkpoints/<arch>.pt` |
| 6 | `evaluate.py` | Accuracy số thực 87,67%, ma trận nhầm lẫn |
| 7 | `quantize.py` | BN gộp vào conv, trọng số int8 (conv1 int16), bias int32, f/shift mỗi tầng trong `qparams.npz` |
| 8 | `golden_int.py` | Suy luận chỉ bằng số nguyên: pixel uint8 → conv → (acc + làm tròn) >> shift → kẹp 0–255 → pool → ... → 4 logit int32 → argmax. Accuracy 87,60% |
| 9 | `export.py` | File `.mem` hex cho RTL và 20 ảnh kiểm thử kèm đầu ra từng tầng |

**Ba điều nên nhớ khi trình bày:**
1. **Huấn luyện** dùng số thực và các kỹ thuật chỉ có lúc học (augment, label smoothing, SGD, CINIC, tinh chỉnh). Mạng cuối cùng chỉ có Conv/ReLU/Pool/Linear.
2. **Lượng tử hóa** dùng thang lũy thừa của 2, nên phần cứng chỉ cần nhân số nguyên, cộng, dịch bit và so sánh. Không có số thực, không có phép chia.
3. **`golden_int.py` là đáp án chuẩn.** `quantize.py` đã kiểm tra nó khớp từng bit với một cách tính độc lập. Giai đoạn RTL chỉ cần làm mạch cho ra đúng các file trong `testvec/`.

Muốn đọc sâu hơn về B3c (có tính tay một ảnh thật qua cả mạng): [`documentation/05_ARCHITECTURE_2_B3c_v2.md`](../documentation/05_ARCHITECTURE_2_B3c_v2.md).
