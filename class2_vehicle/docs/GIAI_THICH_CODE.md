# Giải thích code Python Class 2 từ A đến Z

Tài liệu này đi qua **toàn bộ code Python của Class 2**, theo đúng thứ tự một ảnh đi từ dữ liệu thô đến file `.mem` cho phần cứng và lên màn hình của Raspberry Pi. Mỗi file `.py` được trình bày theo 3 phần:

1. **File này làm gì:** vai trò, đầu vào, đầu ra, lệnh chạy.
2. **Code:** chép nguyên văn từ repo (bản đầu tiên của Class 2, 08/12/2026; code sửa sau này thì số dòng có thể lệch), cắt thành từng hàm.
3. **Phân tích:** từng đoạn làm gì, vì sao viết như vậy, liên quan gì tới phần cứng.

Nhiều file giống hệt cách làm của Class 1 (lượng tử hóa, golden, xuất `.mem`). Ở những chỗ đó, tài liệu chỉ nói điểm khác. Phần chung đã giải thích kỹ trong [`../../class1_level2/docs/GIAI_THICH_CODE_PYTHON.md`](../../class1_level2/docs/GIAI_THICH_CODE_PYTHON.md).

## Mục lục

| # | File | Vai trò |
|---|---|---|
| 1 | [`model/config.py`](#1-modelconfigpy) | Hằng số dùng chung: đường dẫn, 5 lớp, kích thước ảnh, kiến trúc, siêu tham số |
| 2 | [`model/preprocess.py`](#2-modelpreprocesspy) | Tiền xử lý ảnh dùng chung cho Python và Pi |
| 3 | [`model/labels.py`](#3-modellabelspy) | Hộp bao → tâm xe → lưới ô; định dạng dữ liệu trung gian |
| 4 | [`model/prepare_boxes.py`](#4-modelprepare_boxespy) | Đọc nhãn YOLO / VOC / COCO / CSV / VisDrone |
| 5 | [`model/prepare_coco.py`](#5-modelprepare_cocopy) | Lấy ảnh có xe từ COCO, tự tải ảnh |
| 6 | [`model/make_synthetic.py`](#6-modelmake_syntheticpy) | Sinh dữ liệu giả để chạy thử |
| 7 | [`model/data.py`](#7-modeldatapy) | Nạp dữ liệu, chia theo nhóm, tăng cường dữ liệu, thống kê |
| 8 | [`model/net.py`](#8-modelnetpy) | Mạng FOMO, đếm tham số, MAC, trường tiếp nhận |
| 9 | [`model/postprocess.py`](#9-modelpostprocesspy) | Gộp ô kề nhau thành xe, đếm |
| 10 | [`model/evaluate.py`](#10-modelevaluatepy) | Ghép dự đoán với nhãn, P/R/F1, MAE |
| 11 | [`model/train.py`](#11-modeltrainpy) | Huấn luyện |
| 12 | [`model/report.py`](#12-modelreportpy) và [`model/thi_nghiem.py`](#12-modelreportpy) | Ghi kết quả; chạy loạt thí nghiệm |
| 13 | [`model/quantize.py`](#13-modelquantizepy) | Gộp BN, lượng tử hóa, kiểm tra bit-exact |
| 14 | [`model/golden_int.py`](#14-modelgolden_intpy) | Suy luận chỉ bằng số nguyên |
| 15 | [`model/export.py`](#15-modelexportpy) | Xuất `.mem` và vector kiểm thử |
| 16 | [`model/predict_image.py`](#16-modelpredict_imagepy) | Chạy trên ảnh thật, vẽ kết quả |
| 17 | [`pi/spi_link.py`](#17-pispi_linkpy) | Giao thức SPI Pi ↔ FPGA |
| 18 | [`pi/vehicle_counter.py`](#18-pivehicle_counterpy) | Chương trình chạy trên Pi |
| 19 | [`model/extract_frames.py`](#19-modelextract_framespy) | Trích khung từ video |
| 20 | [`model/label_points.py`](#20-modellabel_pointspy) | Công cụ gán nhãn tâm xe |
| 21 | [`model/prelabel.py`](#21-modelprelabelpy) | Gán nhãn sơ bộ bằng YOLO có sẵn |
| – | [Tổng kết](#tổng-kết-một-khung-hình-đi-qua-toàn-bộ-code) | Một khung hình đi qua toàn bộ code |

## Bức tranh chung

```
COCO / VinaDeveS22 / ảnh tự chụp / dữ liệu giả
        │  prepare_coco.py, prepare_boxes.py, make_synthetic.py  (dùng labels.py, preprocess.py)
        ▼
data/class2/<nguồn>.npz   (ảnh vuông 128×128 + tâm xe + góc camera + nhóm)
        │  data.py: chia train/val/test theo nhóm, tăng cường, tạo nhãn lưới
        ▼
train.py ──► checkpoints/<run>.pt ──► evaluate.py (postprocess.py) ──► results.md
        │
        ▼  quantize.py
export_<run>/qparams.npz ──► golden_int.py (chuẩn cho RTL) ──► export.py ──► weights/*.mem, testvec/*.mem
        │
        ▼
pi/vehicle_counter.py: camera → preprocess → (fake | golden | SPI → FPGA) → postprocess → màn hình
```

---

## 1. `model/config.py`

**File này làm gì.** Gom mọi hằng số vào một chỗ. Script nào cũng `import config`, nên muốn đổi kích thước ảnh, số kênh hay trọng số loss thì chỉ sửa ở đây.

`model/config.py` – đoạn (dòng 1–21):

```python
"""Cấu hình chung của Class 2: đếm và định vị xe kiểu FOMO (lưới tâm vật thể).

Mọi script trong model/ import file này. Muốn đổi gì chung (lớp, kích thước ảnh, siêu tham số) thì sửa ở đây.
Lệnh chạy trong thư mục class2_vehicle/:   python model/<script>.py ...
"""

from pathlib import Path

# ---- Đường dẫn ---------------------------------------------------------------------------------
CLASS_ROOT = Path(__file__).resolve().parents[1]        # class2_vehicle/
REPO_ROOT = CLASS_ROOT.parent                           # gốc repo
DATA_DIR = REPO_ROOT / "data" / "class2"                # dữ liệu của Class 2 (không commit)
CKPT_DIR = CLASS_ROOT / "model" / "checkpoints"         # trọng số float (không commit)
FIG_DIR = CLASS_ROOT / "model" / "figures"              # hình cho báo cáo (commit)
OUT_DIR = CLASS_ROOT / "model" / "out"                  # ảnh đã vẽ kết quả (không commit)
RESULTS_FILE = CLASS_ROOT / "model" / "results.md"      # bảng kết quả thí nghiệm


def export_dir_for(run):
    """Tham số số nguyên + file .mem của một lượt chạy (commit được, vài chục KB)."""
    return CLASS_ROOT / "model" / f"export_{run}"
```

- `CLASS_ROOT` là thư mục `class2_vehicle/`, `REPO_ROOT` là gốc repo. Dữ liệu nằm ở `data/class2/` của gốc repo (dùng chung `data/` với Class 1, không commit).
- `export_dir_for(run)` trả về thư mục chứa tham số số nguyên của một lượt chạy, ví dụ `model/export_F8_96g/`.

`model/config.py` – đoạn (dòng 23–48):

```python

# ---- Bài toán ----------------------------------------------------------------------------------
# Chỉ số 0 là nền (ô không chứa tâm xe). Phần cứng trả về chỉ số này cho từng ô của lưới.
CLASSES = ["background", "car", "motorbike", "bus", "truck"]
CLASS_VI = ["nền", "ô tô", "xe máy", "xe buýt", "xe tải"]
NUM_CLASSES = len(CLASSES)                              # 5 kênh ở lớp head
IGNORE = -100                                           # nhãn ô bị bỏ qua khi tính loss (xe quá nhỏ)

# Tên lớp ở các bộ dữ liệu nguồn -> lớp của mình. Tên không có trong bảng thì bỏ (không phải xe, hoặc
# loại xe không đếm như xe đạp). So khớp không phân biệt hoa thường.
CLASS_MAP = {
    "car": "car", "van": "car", "suv": "car", "taxi": "car", "o to": "car", "oto": "car",
    "minivan": "car", "policecar": "car", "ambulance": "car",
    "motorcycle": "motorbike", "motorbike": "motorbike", "moto": "motorbike", "xe may": "motorbike",
    "scooter": "motorbike",
    "bus": "bus", "minibus": "bus", "xe buyt": "bus",
    "truck": "truck", "container": "truck", "fire truck": "truck", "pickup": "truck", "xe tai": "truck",
    "garbagevan": "truck",
    # UVH-26 / BMD-45 (camera Safe-City, Ấn Độ); three-wheeler, bicycle, others: bỏ
    "hatchback": "car", "sedan": "car", "muv": "car", "two wheeler": "motorbike", "mini bus": "bus",
    "tempo traveller": "bus", "lcv": "truck",
}

# Góc camera của từng ảnh (để báo cáo kết quả riêng từng góc)
VIEWS = {"top": 0, "eye": 1}
VIEW_VI = {0: "trên cao", 1: "ngang tầm mắt"}
```

- `CLASSES`: thứ tự chỉ số là **quy ước với phần cứng**. FPGA trả mã 0..4, Pi dịch mã sang tên theo đúng danh sách này. Chỉ số 0 là nền, nên số kênh của head là 5.
- `IGNORE = -100` là giá trị `ignore_index` mặc định của `F.cross_entropy` trong PyTorch: ô mang nhãn này không đóng góp vào loss.
- `CLASS_MAP` đổi tên lớp của mọi bộ dữ liệu nguồn về 4 lớp của mình. Ví dụ "van" thành ô tô, "container" thành xe tải, "Two-wheeler" của UVH-26 thành xe máy. Tên không có trong bảng (bicycle, person...) bị bỏ.
- `VIEWS` ghi góc camera của từng ảnh, để `evaluate.py` báo F1 riêng cho góc trên cao và góc ngang tầm mắt.

`model/config.py` – đoạn (dòng 50–83):

```python
# ---- Ảnh và lưới -------------------------------------------------------------------------------
STORE_SIZE = 128            # cạnh ảnh vuông lưu trong file .npz (lớn hơn IMG_SIZE để cắt ngẫu nhiên)
IMG_SIZE = 96               # cạnh ảnh vào mạng (thử 96 và 128 ở Giai đoạn 1)
STRIDE = 8                  # 3 lần MaxPool 2x2 -> mỗi ô lưới = 8x8 điểm ảnh -> lưới 12x12 khi ảnh 96
GRAYSCALE = True            # mặc định ảnh xám (nhẹ gấp 3 lần khi truyền SPI)
MIN_OBJ_PX = 4              # xe có cạnh lớn nhất < 4 điểm ảnh (ở ảnh vào mạng) -> ô đó bị bỏ qua

# ---- Kiến trúc ---------------------------------------------------------------------------------
# Số kênh của 4 tầng conv 3x3. Ba tầng đầu có MaxPool 2x2, tầng thứ tư không. Sau cùng là head conv 1x1.
ARCHS = {
    "F8": (8, 16, 32, 32),      # đề xuất ở lộ trình: ~15 nghìn tham số, ~7,3 triệu MAC với ảnh 96 xám
    "F16": (16, 32, 64, 64),    # rộng gấp đôi: ~4 lần MAC, dùng để xem độ chính xác còn tăng bao nhiêu
}
DEFAULT_ARCH = "F8"


def run_name(arch, img_size, gray):
    """Tên một lượt chạy, ví dụ F8_96g (ảnh 96 xám) hay F16_128c (ảnh 128 màu)."""
    return f"{arch}_{img_size}{'g' if gray else 'c'}"


# ---- Huấn luyện --------------------------------------------------------------------------------
SEED = 2027
BATCH_SIZE = 64
EPOCHS = 60
LR = 2e-3                   # AdamW
WEIGHT_DECAY = 1e-4
OBJ_WEIGHT = 10.0           # trọng số loss của ô có xe so với ô nền (nền = 1); dò ở Giai đoạn 1
OVERSAMPLE_CLASSES = (3, 4)  # train.py --oversample: ảnh có xe buýt hoặc xe tải được bốc nhiều lần hơn
VAL_FRACTION = 0.1          # tỉ lệ nhóm ảnh dành cho validation
TEST_FRACTION = 0.15        # tỉ lệ nhóm ảnh dành cho test

# ---- Đánh giá ----------------------------------------------------------------------------------
MATCH_CELLS = 1             # dự đoán đúng nếu cùng lớp và lệch không quá 1 ô theo mỗi chiều
```

- `STORE_SIZE = 128` lớn hơn `IMG_SIZE = 96`, để khi huấn luyện còn chỗ cắt ngẫu nhiên rồi thu nhỏ (tăng cường dữ liệu).
- `STRIDE = 8` là hệ quả của 3 lần MaxPool 2×2 (2³ = 8): mỗi ô lưới ứng với 8×8 điểm ảnh.
- `MIN_OBJ_PX = 4`: xe nhỏ hơn 4 điểm ảnh ở ảnh vào mạng gần như không nhìn thấy. Bắt mạng học những xe này chỉ làm loss nhiễu, nên ô của chúng bị bỏ qua.
- `ARCHS` chứa hai cấu hình để so sánh ở Giai đoạn 1. `run_name` ghép tên lượt chạy, ví dụ `F8_96g`; tên này dùng làm tên checkpoint và thư mục export.
- `OBJ_WEIGHT = 10`: ô có xe nặng gấp 10 lần ô nền trong loss (giải thích ở mục 11).
- `OVERSAMPLE_CLASSES = (3, 4)`: lớp xe buýt và xe tải, dùng khi chạy `train.py --oversample` (mục 11).
- `MATCH_CELLS = 1`: luật chấm, lệch tối đa 1 ô mỗi chiều vẫn tính là đúng vị trí.

---

## 2. `model/preprocess.py`

**File này làm gì.** Cắt, thu nhỏ, đổi sang ảnh xám. Đây là file **Pi và Python cùng import**. Nếu hai bên xử lý ảnh khác nhau (khác công thức xám, khác cách thu nhỏ), ảnh gửi sang FPGA sẽ khác ảnh mô hình đã học, và độ chính xác trên board tụt mà không rõ lý do. File chỉ dùng NumPy và Pillow, nên Pi không cần PyTorch.

<details><summary>Phần đầu <code>model/preprocess.py</code>: docstring và import (dòng 1–9), bấm để xem</summary>

```python
"""Tiền xử lý ảnh dùng chung cho huấn luyện, đánh giá và chương trình trên Raspberry Pi.

Pi và Python phải xử lý ảnh GIỐNG HỆT nhau (cùng cách cắt, cùng cách thu nhỏ, cùng công thức ảnh xám),
nếu không ảnh gửi sang FPGA sẽ khác ảnh mà mô hình đã học. Vì vậy cả hai cùng import file này.
Chỉ dùng NumPy và Pillow (Pi cài sẵn được, không cần PyTorch).
"""

import numpy as np
from PIL import Image
```

</details>

`model/preprocess.py` – `to_gray` (dòng 12–18):

```python
def to_gray(rgb):
    """RGB uint8 (..., H, W, 3) -> ảnh xám uint8 (..., H, W) bằng số nguyên:
        Y = (77 R + 150 G + 29 B) >> 8     (xấp xỉ 0,299 R + 0,587 G + 0,114 B, tổng hệ số = 256)
    Dùng số nguyên để Pi, Python và (nếu cần) FPGA cho cùng một kết quả."""
    rgb = rgb.astype(np.uint32)
    y = (77 * rgb[..., 0] + 150 * rgb[..., 1] + 29 * rgb[..., 2]) >> 8
    return y.astype(np.uint8)
```

- Công thức chuẩn BT.601 là Y = 0,299R + 0,587G + 0,114B. Nhân các hệ số với 256 rồi làm tròn được 77, 150, 29; tổng đúng bằng 256, nên ảnh trắng (255, 255, 255) vẫn ra 255.
- Dịch phải 8 bit tức là chia 256 (bỏ phần lẻ). Mọi phép tính là số nguyên, nên Pi, Python và (nếu sau này cần) FPGA cho cùng một kết quả.
- `astype(np.uint32)` tránh tràn số: 150 × 255 đã vượt phạm vi của uint8.

`model/preprocess.py` – `resize` (dòng 21–25):

```python
def resize(img, size):
    """Thu/phóng ảnh vuông uint8 về size x size bằng nội suy song tuyến (bilinear) của Pillow."""
    if img.shape[0] == size and img.shape[1] == size:
        return img
    return np.asarray(Image.fromarray(img).resize((size, size), Image.BILINEAR), dtype=np.uint8)
```

Nội suy song tuyến của Pillow. Huấn luyện và Pi đều gọi đúng hàm này, nên cùng một khung hình cho ra cùng một ảnh 96×96.

`model/preprocess.py` – `square_tiles` (dòng 28–38):

```python
def square_tiles(w, h):
    """Chia một khung hình w x h thành các ô vuông cạnh min(w, h) phủ hết chiều dài.
    Ví dụ khung 16:9 -> 2 ô vuông chồng nhau một phần. Trả về list (x0, y0, cạnh)."""
    s = min(w, h)
    n = int(np.ceil(max(w, h) / s - 1e-9))
    if n <= 1:
        return [((w - s) // 2, (h - s) // 2, s)]
    step = (max(w, h) - s) / (n - 1)
    if w >= h:
        return [(int(round(i * step)), 0, s) for i in range(n)]
    return [(0, int(round(i * step)), s) for i in range(n)]
```

Mạng nhận ảnh vuông, còn khung camera thường 16:9. Có 3 cách xử lý:

| Cách | Hệ quả |
|---|---|
| Kéo dãn | Méo hình dạng xe |
| Cắt giữa | Mất xe ở hai bên |
| Chia thành nhiều ô vuông chồng nhau (cách được chọn) | Phủ hết khung, không méo |

Ví dụ 1280×720: n = ceil(1280/720) = 2 ô vuông cạnh 720, lệch nhau 560 điểm ảnh.

`model/preprocess.py` – `grid_tiles` (dòng 41–53):

```python
def grid_tiles(w, h, side):
    """Chia khung w x h thành lưới ô vuông cạnh `side` (điểm ảnh gốc) phủ hết khung, các ô chồng nhau đều.
    Dùng cho ảnh chụp rất cao (drone, camera trên tòa nhà) có xe rất nhỏ: cắt ô nhỏ rồi mới thu về 128,
    để xe không bị thu nhỏ quá mức. Trả về list (x0, y0, cạnh)."""
    side = min(side, w, h)

    def starts(length):
        n = int(np.ceil(length / side - 1e-9))
        if n <= 1:
            return [(length - side) // 2]
        step = (length - side) / (n - 1)
        return [int(round(i * step)) for i in range(n)]
    return [(x, y, side) for y in starts(h) for x in starts(w)]
```

`grid_tiles` dùng cho ảnh chụp rất cao (drone): thay vì một ô vuông cỡ cạnh ngắn, nó cắt lưới ô vuông cạnh `side` điểm ảnh gốc (ví dụ 320), các ô chồng nhau đều để phủ hết khung. Ví dụ ảnh 1360×765 với `side` 320: 5 cột × 3 hàng = 15 ô. Xe trong mỗi ô sau khi thu về 128 to gấp khoảng 765/320 ≈ 2,4 lần so với cách cắt mặc định.

`model/preprocess.py` – `crop_roi` (dòng 56–65):

```python
def crop_roi(frame, roi=None):
    """Cắt vùng quan sát từ khung hình RGB (H, W, 3).
    roi = (x0, y0, cạnh) theo điểm ảnh của khung gốc; None -> ô vuông ở giữa khung.
    Trả về (ảnh vuông, (x0, y0, cạnh)) để vẽ kết quả ngược lại lên khung gốc."""
    h, w = frame.shape[:2]
    if roi is None:
        s = min(w, h)
        roi = ((w - s) // 2, (h - s) // 2, s)
    x0, y0, s = roi
    return frame[y0:y0 + s, x0:x0 + s], roi
```

`model/preprocess.py` – `prepare_input` (dòng 68–73):

```python
def prepare_input(frame_rgb, img_size, gray, roi=None):
    """Khung hình RGB -> ảnh đưa vào mạng (uint8): cắt vùng quan sát, thu nhỏ, đổi sang xám nếu cần.
    Trả về (ảnh (S,S) hoặc (S,S,3), roi)."""
    sq, roi = crop_roi(frame_rgb, roi)
    small = resize(np.ascontiguousarray(sq), img_size)
    return (to_gray(small) if gray else small), roi
```

`prepare_input` là đường đi chuẩn của một khung hình: cắt vùng quan sát, thu nhỏ, đổi xám. Hàm trả thêm `roi` để vẽ chấm kết quả ngược lại đúng chỗ trên khung gốc. Lộ trình đề xuất cắt vùng quan sát (đoạn đường cần đếm) để xe không bị thu quá nhỏ; `--roi` ở `predict_image.py` và Pi đi qua hàm này.

---

## 3. `model/labels.py`

**File này làm gì.** Định nghĩa định dạng dữ liệu trung gian (một file `.npz` mỗi nguồn) và hai phép đổi quan trọng: hộp bao → tâm xe, tâm xe → lưới nhãn.

<details><summary>Phần đầu <code>model/labels.py</code>: docstring và import (dòng 1–18), bấm để xem</summary>

```python
"""Nhãn của Class 2: từ hộp bao (bounding box) sang tâm xe, rồi sang lưới ô.

Định dạng dữ liệu trung gian (một file .npz cho mỗi nguồn, ví dụ data/class2/coco.npz):
    images  uint8  (N, S, S, 3)   ảnh vuông RGB, S = config.STORE_SIZE
    objects float32 (M, 6)        mỗi xe một dòng: [chỉ số ảnh, cx, cy, w, h, lớp]
                                  cx, cy, w, h tính bằng điểm ảnh của ảnh vuông S x S; lớp theo config.CLASSES
    view    int8   (N,)           góc camera: 0 trên cao, 1 ngang tầm mắt
    group   str    (N,)           nhóm ảnh (cùng video/camera/ảnh gốc) – chia train/val/test theo nhóm
    source  str                   tên nguồn

Mọi script chuẩn bị dữ liệu (prepare_coco.py, prepare_boxes.py, make_synthetic.py) đều ghi đúng định dạng này,
nên phần huấn luyện không cần biết dữ liệu đến từ đâu.
"""

import numpy as np

import config
import preprocess
```

</details>

- Docstring mô tả các mảng trong file `.npz`. Mọi script chuẩn bị dữ liệu đều ghi đúng định dạng này. Nhờ vậy phần huấn luyện không cần biết dữ liệu đến từ COCO, VinaDeveS22 hay ảnh tự chụp.
- `objects` gom xe của mọi ảnh vào một mảng, cột đầu là chỉ số ảnh. Cách này gọn hơn lưu danh sách lồng nhau trong `.npz`.

`model/labels.py` – `class_index` (dòng 21–25):

```python
def class_index(name):
    """Tên lớp ở bộ dữ liệu nguồn -> chỉ số lớp của mình (1..4), hoặc None nếu bỏ qua."""
    key = str(name).strip().lower().replace("_", " ").replace("-", " ")
    mapped = config.CLASS_MAP.get(key)
    return config.CLASSES.index(mapped) if mapped else None
```

Chuẩn hóa tên trước khi tra bảng: chữ thường, đổi `_` và `-` thành dấu cách. Nhờ vậy "Fire_Truck", "fire-truck" và "fire truck" đều khớp.

`model/labels.py` – `tile_and_resize` (dòng 28–49):

```python
def tile_and_resize(img, boxes, store_size=config.STORE_SIZE, tile=None):
    """Cắt một ảnh gốc thành các ô vuông và thu về store_size x store_size.

    tile=None: ô vuông cạnh bằng cạnh ngắn của ảnh, phủ hết chiều dài (preprocess.square_tiles).
    tile=N:    lưới ô vuông cạnh N điểm ảnh gốc (preprocess.grid_tiles), cho ảnh chụp rất cao có xe nhỏ.
    img: RGB uint8 (H, W, 3); boxes: list (cx, cy, w, h, lớp) theo điểm ảnh của ảnh gốc.
    Xe được giữ cho ô vuông nào chứa TÂM của nó. Trả về list (ảnh vuông, mảng (k, 5))."""
    h, w = img.shape[:2]
    out = []
    boxes = np.asarray(boxes, dtype=np.float32).reshape(-1, 5)
    tiles = preprocess.square_tiles(w, h) if tile is None else preprocess.grid_tiles(w, h, tile)
    for x0, y0, s in tiles:
        k = store_size / s
        inside = ((boxes[:, 0] >= x0) & (boxes[:, 0] < x0 + s) &
                  (boxes[:, 1] >= y0) & (boxes[:, 1] < y0 + s))
        b = boxes[inside].copy()
        b[:, 0] = (b[:, 0] - x0) * k
        b[:, 1] = (b[:, 1] - y0) * k
        b[:, 2:4] *= k
        tile = preprocess.resize(np.ascontiguousarray(img[y0:y0 + s, x0:x0 + s]), store_size)
        out.append((tile, b))
    return out
```

- Ảnh gốc được chia thành các ô vuông (`square_tiles`). Xe thuộc ô vuông nào chứa **tâm** của nó, kể cả khi thân xe tràn sang ô bên cạnh.
- Toạ độ được dịch về gốc của ô vuông, rồi nhân với `k = store_size / s` vì ô vuông bị thu từ cạnh `s` xuống 128. Kích thước hộp nhân cùng hệ số.

`model/labels.py` – `save_source` (dòng 52–58):

```python
def save_source(path, name, images, objects, view, group):
    """Ghi một nguồn dữ liệu theo định dạng trung gian ở đầu file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, images=np.asarray(images, dtype=np.uint8),
                        objects=np.asarray(objects, dtype=np.float32).reshape(-1, 6),
                        view=np.asarray(view, dtype=np.int8), group=np.asarray(group, dtype=str),
                        source=np.asarray(name))
```

`savez_compressed` nén ảnh lại: dữ liệu giả 2.000 ảnh chỉ vài chục MB.

`model/labels.py` – `centers_to_grid` (dòng 61–87):

```python
def centers_to_grid(objs, img_size, stride=config.STRIDE, min_px=config.MIN_OBJ_PX):
    """Tâm xe của MỘT ảnh -> nhãn lưới (G, G) int64.

    objs: mảng (k, 5) [cx, cy, w, h, lớp] theo điểm ảnh của ảnh vào mạng (img_size x img_size).
    - Ô chứa tâm xe nhận chỉ số lớp của xe; các ô còn lại là 0 (nền).
    - Hai xe rơi vào cùng một ô: giữ xe có hộp lớn hơn (đếm số lần trùng để báo cáo).
    - Xe quá nhỏ (cạnh lớn nhất < min_px): ô đó nhận IGNORE (loss bỏ qua, mạng đoán gì cũng không phạt).
    Trả về (lưới, số xe hợp lệ, số lần trùng ô)."""
    g = img_size // stride
    grid = np.zeros((g, g), dtype=np.int64)
    n_valid = n_collide = 0
    order = np.argsort(-(objs[:, 2] * objs[:, 3])) if len(objs) else []
    for i in order:                                     # xe lớn trước -> xe nhỏ cùng ô bị tính là trùng
        cx, cy, w, h, c = objs[i]
        gx, gy = int(cx // stride), int(cy // stride)
        if not (0 <= gx < g and 0 <= gy < g):
            continue
        if max(w, h) < min_px:
            if grid[gy, gx] == 0:
                grid[gy, gx] = config.IGNORE
            continue
        if grid[gy, gx] > 0:
            n_collide += 1
            continue
        grid[gy, gx] = int(c)
        n_valid += 1
    return grid, n_valid, n_collide
```

Đây là hàm tạo **đáp án** cho mạng học. Ví dụ ảnh 96, `stride` 8, lưới 12×12. Xe có tâm (37, 50) rơi vào ô cột 37 // 8 = 4, hàng 50 // 8 = 6, nên `grid[6, 4]` = lớp của xe.

- **Xe lớn xử lý trước** (`argsort` theo diện tích giảm dần). Khi hai xe rơi cùng một ô, ô đó giữ xe lớn hơn, xe nhỏ bị đếm vào `n_collide`. Tỉ lệ trùng ô là căn cứ để chọn giữa ảnh 96 và 128 (mục 7, hàm `stats`).
- **Xe quá nhỏ** làm ô nhận `IGNORE`: mạng đoán gì ở ô đó cũng không bị phạt. Điều kiện `grid[gy, gx] == 0` giữ cho xe nhỏ không đè lên nhãn của một xe đủ lớn cùng ô.

`model/labels.py` – `split_objects` (dòng 90–93):

```python
def split_objects(objs, min_px=config.MIN_OBJ_PX):
    """Tách xe hợp lệ và xe quá nhỏ (dùng khi đánh giá: dự đoán trùng xe quá nhỏ không tính là sai)."""
    big = np.maximum(objs[:, 2], objs[:, 3]) >= min_px
    return objs[big], objs[~big]
```

Dùng khi đánh giá: xe quá nhỏ không tính vào số xe cần tìm. Dự đoán trùng vị trí xe quá nhỏ cũng không bị tính là thừa (mục 10).

---

## 4. `model/prepare_boxes.py`

**File này làm gì.** Đọc 5 kiểu nhãn (YOLO, Pascal VOC, COCO, CSV điểm, VisDrone), đổi tên lớp, cắt ảnh rồi ghi `.npz`. Đây là cửa vào cho UVH-26, bộ Đà Nẵng và ảnh nhóm tự gán nhãn.

<details><summary>Phần đầu <code>model/prepare_boxes.py</code>: docstring và import (dòng 1–43), bấm để xem</summary>

```python
"""Chuyển một bộ dữ liệu có nhãn hộp bao (hoặc nhãn điểm) sang định dạng trung gian của Class 2.

Dùng cho UVH-26 (camera giao thông Ấn Độ), bộ CCTV Đà Nẵng, ảnh nhóm tự chụp rồi gán nhãn bằng CVAT / Label Studio...
Hỗ trợ 5 kiểu nhãn:

  --format yolo   mỗi ảnh một file .txt cùng tên: "lớp cx cy w h" (chuẩn hóa 0..1); tên lớp lấy từ --names
  --format voc    mỗi ảnh một file .xml (Pascal VOC): <object><name>..</name><bndbox>xmin ymin xmax ymax
  --format coco   một file .json kiểu COCO (images, annotations, categories)
  --format csv    một file .csv nhãn ĐIỂM: image,x,y,class  (thêm cột w,h nếu có; không có thì lấy --point-size)
  --format visdrone  bộ VisDrone2019-DET (ảnh drone nhìn từ trên cao): mỗi ảnh một .txt
                  "trái,trên,rộng,cao,điểm,lớp,bị_cắt,bị_che"; lớp 4 car, 5 van, 6 truck, 9 bus, 10 motor

Ví dụ:
  python model/prepare_boxes.py --format coco --images ../data/class2/uvh26/UVH-26-Val/data \\
      --ann ../data/class2/uvh26/UVH-26-Val/UVH-26-MV-Val.json --view top --tile 720 --every 2 \\
      --group-by image --name uvh26_val
  python model/prepare_boxes.py --format yolo --images ~/datasets/xyz/images --labels ~/datasets/xyz/labels \\
      --names bicycle,motorcycle,car,van,truck,bus --view top --name xyz
  python model/prepare_boxes.py --format csv --images ~/anh_tu_chup --csv ~/anh_tu_chup/tam_xe.csv \\
      --view top --name tu_chup
  python model/prepare_boxes.py --format visdrone --images ~/datasets/VisDrone2019-DET-val/images \\
      --labels ~/datasets/VisDrone2019-DET-val/annotations --view top --tile 400 --name visdrone_val

Ảnh chụp rất cao (drone) có xe chỉ vài chục điểm ảnh: dùng --tile N để cắt lưới ô vuông cạnh N điểm ảnh
gốc trước khi thu về 128, nếu không xe sẽ nhỏ hơn 4 điểm ảnh và bị bỏ qua hết.

Tên lớp nguồn đổi sang 4 lớp của mình theo config.CLASS_MAP (bicycle không có trong bảng nên bị bỏ).
Thêm/sửa ánh xạ bằng --map "ten_nguon=car,ten_khac=truck".
Kết quả: data/class2/<name>.npz (định dạng mô tả trong labels.py).
"""

import argparse
import csv
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image

import config
import labels
```

</details>

`model/prepare_boxes.py` – đoạn (dòng 45):

```python
EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
```

`model/prepare_boxes.py` – `default_group` (dòng 48–52):

```python
def default_group(path):
    """Nhóm ảnh mặc định: tên file bỏ số khung ở cuối, ví dụ 'cam03_000123.jpg' -> 'cam03'.
    Các khung của cùng một video vì vậy rơi vào cùng train hoặc cùng test."""
    stem = re.sub(r"[_\-\s]*\d+$", "", path.stem)
    return stem or path.parent.name
```

Nhóm quyết định cách chia train/test. Khung thứ 123 và 124 của cùng một video gần như giống nhau. Nếu một khung ở train, khung kia ở test, mạng "đã thấy" ảnh test và điểm bị đẹp giả. Regex `[_\-\s]*\d+$` bỏ số khung ở cuối tên: `cam03_000123` → `cam03`, nên mọi khung của camera 03 chung một nhóm.

`model/prepare_boxes.py` – `write_dataset` (dòng 55–97):

```python
def write_dataset(entries, name, view, store_size=config.STORE_SIZE, max_images=None, tile=None):
    """entries: lặp qua (đường dẫn ảnh, list (cx, cy, w, h, tên lớp nguồn), nhóm).
    Đổi tên lớp, cắt ảnh thành ô vuông, thu nhỏ, rồi ghi data/class2/<name>.npz."""
    images, objects, views, groups = [], [], [], []
    n_src = n_skip_cls = 0
    skipped = {}
    for path, boxes, group in entries:
        if max_images and n_src >= max_images:
            break
        try:
            img = np.asarray(Image.open(path).convert("RGB"))
        except (OSError, FileNotFoundError) as e:
            print(f"  bỏ qua {path}: {e}")
            continue
        n_src += 1
        mapped = []
        for cx, cy, w, h, src_cls in boxes:
            c = labels.class_index(src_cls)
            if c is None:
                n_skip_cls += 1
                skipped[str(src_cls)] = skipped.get(str(src_cls), 0) + 1
                continue
            mapped.append((cx, cy, w, h, c))
        for sq, objs in labels.tile_and_resize(img, mapped, store_size, tile):
            i = len(images)
            images.append(sq)
            objects += [(i, *o) for o in objs]
            views.append(view)
            groups.append(group)
        if n_src % 500 == 0:
            print(f"  ... {n_src} ảnh gốc")
    if not images:
        raise SystemExit("Không đọc được ảnh nào – kiểm tra lại đường dẫn và định dạng nhãn.")
    out = config.DATA_DIR / f"{name}.npz"
    labels.save_source(out, name, images, objects, views, groups)
    cls = np.bincount(np.asarray(objects, dtype=np.float32).reshape(-1, 6)[:, 5].astype(int),
                      minlength=config.NUM_CLASSES)
    print(f"✓ {out}: {n_src} ảnh gốc -> {len(images)} ô vuông {store_size}x{store_size}, "
          f"{len(objects)} xe ({', '.join(f'{config.CLASS_VI[c]} {cls[c]}' for c in range(1, config.NUM_CLASSES))}), "
          f"{len(set(groups))} nhóm")
    if skipped:
        print(f"  bỏ {n_skip_cls} đối tượng không thuộc 4 lớp: {skipped}")
    return out
```

- Nhận một bộ lặp `(ảnh, hộp, nhóm)`, nên mọi định dạng nhãn đều dùng chung hàm này.
- Đối tượng không thuộc 4 lớp được đếm vào `skipped` và in ra cuối. Nhờ đó bạn biết bộ dữ liệu có lớp nào bị bỏ (ví dụ bicycle), và có thể thêm ánh xạ bằng `--map` nếu cần.
- Dòng tổng kết in số xe mỗi lớp và số nhóm. Số nhóm quá ít (1–2) là dấu hiệu cách gom nhóm không hợp với bộ dữ liệu.

`model/prepare_boxes.py` – `list_images` (dòng 101–102):

```python
def list_images(folder):
    return sorted(p for p in Path(folder).expanduser().rglob("*") if p.suffix.lower() in EXTS)
```

`model/prepare_boxes.py` – `read_yolo` (dòng 105–118):

```python
def read_yolo(images_dir, labels_dir, names):
    labels_dir = Path(labels_dir).expanduser()
    for p in list_images(images_dir):
        txt = labels_dir / (p.stem + ".txt")
        if not txt.exists():
            continue
        w, h = Image.open(p).size
        boxes = []
        for line in txt.read_text().split("\n"):
            parts = line.split()
            if len(parts) >= 5:
                k, cx, cy, bw, bh = int(parts[0]), *map(float, parts[1:5])
                boxes.append((cx * w, cy * h, bw * w, bh * h, names[k] if k < len(names) else str(k)))
        yield p, boxes
```

YOLO lưu tâm và kích thước **chuẩn hóa** về 0..1 theo kích thước ảnh, nên phải nhân với `w`, `h` thật. Chỉ số lớp đổi sang tên qua `names`, vì mỗi bộ dữ liệu đánh số lớp khác nhau.

`model/prepare_boxes.py` – `read_voc` (dòng 121–132):

```python
def read_voc(images_dir, labels_dir):
    labels_dir = Path(labels_dir).expanduser()
    for p in list_images(images_dir):
        xml = labels_dir / (p.stem + ".xml")
        if not xml.exists():
            continue
        boxes = []
        for obj in ET.parse(xml).getroot().iter("object"):
            bb = obj.find("bndbox")
            x0, y0, x1, y1 = (float(bb.find(t).text) for t in ("xmin", "ymin", "xmax", "ymax"))
            boxes.append(((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, obj.find("name").text))
        yield p, boxes
```

VOC lưu hai góc `xmin ymin xmax ymax`. Tâm là trung bình hai góc, kích thước là hiệu của chúng.

`model/prepare_boxes.py` – `read_coco` (dòng 135–163):

```python
def read_coco(ann_file, images_dir, skip_crowd=True):
    """Trả về (đường dẫn ảnh, hộp) cho mọi ảnh có ít nhất một đối tượng thuộc 4 lớp.
    Ảnh có vùng 'đám đông' (iscrowd) của lớp xe bị bỏ, vì không biết chính xác có bao nhiêu xe."""
    d = json.loads(Path(ann_file).expanduser().read_text())
    cat = {c["id"]: c["name"] for c in d["categories"]}
    per, crowd = {}, set()
    for a in d["annotations"]:
        name = cat[a["category_id"]]
        if labels.class_index(name) is None:
            continue
        if a.get("iscrowd", 0):
            crowd.add(a["image_id"])
            continue
        x, y, w, h = a["bbox"]
        per.setdefault(a["image_id"], []).append((x + w / 2, y + h / 2, w, h, name))
    info = {im["id"]: im for im in d["images"]}
    root = Path(images_dir).expanduser()
    by_name = None          # ảnh có thể nằm trong thư mục con (UVH-26: data/000/, data/001/): tìm theo tên file
    for iid in sorted(per):
        if skip_crowd and iid in crowd:
            continue
        path = root / info[iid]["file_name"]
        if not path.exists():
            if by_name is None:
                by_name = {q.name: q for q in list_images(root)}
            path = by_name.get(Path(info[iid]["file_name"]).name)
            if path is None:
                continue    # ảnh chưa tải về: bỏ qua
        yield path, per[iid], info[iid]
```

- COCO lưu `bbox = [x, y, w, h]` với `(x, y)` là góc trên trái.
- Ảnh có đối tượng `iscrowd` (một vùng đánh dấu cả đám xe, không tách từng chiếc) bị bỏ, vì không biết chính xác có bao nhiêu xe để làm nhãn đếm.
- Hàm trả thêm `info` (có `coco_url`) để `prepare_coco.py` tự tải ảnh.
- Nếu không thấy ảnh ở `images_dir/file_name`, hàm tìm theo tên file trong mọi thư mục con (UVH-26 chia ảnh vào `data/000/`, `data/001/`). Ảnh chưa tải về thì bỏ qua, nên chuyển được cả khi mới tải một phần.

`model/prepare_boxes.py` – đoạn (dòng 166):

```python
VISDRONE_NAMES = {4: "car", 5: "van", 6: "truck", 9: "bus", 10: "motorcycle"}   # các lớp khác bị bỏ
```

`model/prepare_boxes.py` – `read_visdrone` (dòng 169–185):

```python
def read_visdrone(images_dir, labels_dir):
    """VisDrone2019-DET: mỗi dòng "trái,trên,rộng,cao,điểm,lớp,bị_cắt,bị_che". Lớp 0 là "vùng bỏ qua"
    (đám đông vật thể không gán nhãn) – không dùng được làm nhãn nên bỏ; tricycle (7, 8) và others (11) bỏ."""
    labels_dir = Path(labels_dir).expanduser()
    for p in list_images(images_dir):
        txt = labels_dir / (p.stem + ".txt")
        if not txt.exists():
            continue
        boxes = []
        for line in txt.read_text().split("\n"):
            parts = line.strip().strip(",").split(",")
            if len(parts) < 6:
                continue
            x, y, w, h, _, k = (int(v) for v in parts[:6])
            if k in VISDRONE_NAMES and w > 0 and h > 0:
                boxes.append((x + w / 2, y + h / 2, w, h, VISDRONE_NAMES[k]))
        yield p, boxes
```

VisDrone ghi mỗi đối tượng một dòng gồm góc trên trái, kích thước, điểm, lớp, mức bị cắt, mức bị che. Chỉ giữ 5 lớp xe; "van" sau đó thành ô tô qua `CLASS_MAP`. Lớp 0 ("vùng bỏ qua", nơi có quá nhiều vật thể nên không gán nhãn từng cái) bị bỏ. Vì vậy trong những vùng đó có thể còn xe không có nhãn, một nguồn nhiễu nhỏ cần biết khi đọc kết quả.

`model/prepare_boxes.py` – `read_csv` (dòng 188–206):

```python
def read_csv(csv_file, images_dir, point_size, include_unreviewed=False):
    csv_file = Path(csv_file).expanduser()
    rows = {}
    with open(csv_file, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            w = float(r.get("w") or point_size)
            h = float(r.get("h") or point_size)
            rows.setdefault(r["image"], []).append((float(r["x"]), float(r["y"]), w, h, r["class"]))
    # label_points.py ghi danh sách ảnh người đã xem vào <csv>_da_xem.txt. Nếu có file này, chỉ dùng ảnh đã xem,
    # để nhãn sơ bộ của prelabel.py chưa được sửa không lọt vào dữ liệu.
    seen_file = csv_file.with_name(csv_file.stem + "_da_xem.txt")
    if seen_file.exists() and not include_unreviewed:
        seen = set(seen_file.read_text(encoding="utf-8").split())
        skipped = [n for n in rows if n not in seen]
        if skipped:
            print(f"Bỏ {len(skipped)} ảnh chưa xem trong label_points.py (thêm --include-unreviewed để vẫn dùng)")
        rows = {n: b for n, b in rows.items() if n in seen}
    for name, boxes in rows.items():
        yield Path(images_dir).expanduser() / name, boxes
```

- Điểm bấm tay không có kích thước, nên lấy `--point-size` làm cạnh giả định. Điểm do `prelabel.py` tạo thì có sẵn cột `w`, `h` (kích thước hộp YOLO). Kích thước chỉ dùng để quyết định xe có "quá nhỏ" hay không.
- Nếu cạnh file CSV có `<tên>_da_xem.txt` (do `label_points.py` hoặc `prelabel.py` tạo), chỉ giữ ảnh có tên trong danh sách đó, tức ảnh người đã xem lại. Nhờ vậy nhãn sơ bộ chưa sửa không lọt vào dữ liệu. `--include-unreviewed` bỏ bộ lọc này, nhưng `main` từ chối dùng nó cho tập `test_`.

`model/prepare_boxes.py` – `main` (dòng 209–259):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--format", required=True, choices=["yolo", "voc", "coco", "csv", "visdrone"])
    ap.add_argument("--images", required=True, help="thư mục ảnh")
    ap.add_argument("--labels", help="thư mục nhãn (yolo/voc/visdrone)")
    ap.add_argument("--ann", help="file .json (coco)")
    ap.add_argument("--csv", help="file .csv nhãn điểm (csv)")
    ap.add_argument("--names", help="tên lớp theo chỉ số (yolo), cách nhau dấu phẩy, hoặc đường dẫn classes.txt")
    ap.add_argument("--point-size", type=float, default=24, help="cạnh xe giả định khi nhãn chỉ có điểm (px gốc)")
    ap.add_argument("--include-unreviewed", action="store_true",
                    help="csv: dùng cả ảnh chưa xem lại trong label_points.py (nhãn sơ bộ); không dùng cho tập test_")
    ap.add_argument("--view", required=True, choices=list(config.VIEWS), help="top: trên cao, eye: ngang tầm mắt")
    ap.add_argument("--name", required=True, help="tên nguồn -> data/class2/<name>.npz")
    ap.add_argument("--group-by", default=None, choices=["name", "prefix", "folder", "image"],
                    help="cách gom nhóm khi chia train/test: tên file bỏ số khung (mặc định), phần tên trước "
                         "dấu _ đầu tiên (mặc định của visdrone: mã video), thư mục cha, hoặc mỗi ảnh một nhóm")
    ap.add_argument("--map", default="", help="thêm ánh xạ lớp, ví dụ 'tricycle=truck,sedan=car'")
    ap.add_argument("--max-images", type=int, default=None)
    ap.add_argument("--every", type=int, default=1,
                    help="chỉ lấy 1 trong mỗi K ảnh (lấy rải đều mọi video, giảm RAM khi bộ dữ liệu lớn)")
    ap.add_argument("--store-size", type=int, default=config.STORE_SIZE)
    ap.add_argument("--tile", type=int, default=None,
                    help="cắt lưới ô vuông cạnh N điểm ảnh gốc (ảnh drone/chụp rất cao), mặc định: ô cạnh ngắn")
    a = ap.parse_args()

    for pair in filter(None, a.map.split(",")):
        src, dst = pair.split("=")
        config.CLASS_MAP[src.strip().lower().replace("_", " ")] = dst.strip()

    if a.format == "yolo":
        if not a.names:
            raise SystemExit("--format yolo cần --names")
        p = Path(a.names).expanduser()
        names = p.read_text().split() if p.exists() else [s.strip() for s in a.names.split(",")]
        pairs = read_yolo(a.images, a.labels, names)
    elif a.format == "voc":
        pairs = read_voc(a.images, a.labels)
    elif a.format == "coco":
        pairs = ((pth, b) for pth, b, _ in read_coco(a.ann, a.images))
    elif a.format == "visdrone":
        pairs = read_visdrone(a.images, a.labels)
    else:
        pairs = read_csv(a.csv, a.images, a.point_size, a.include_unreviewed)

    if a.include_unreviewed and a.name.startswith("test_"):
        raise SystemExit("Tập test_ phải được người xem lại hết: bỏ --include-unreviewed")
    group_by = a.group_by or ("prefix" if a.format == "visdrone" else "name")
    grouper = {"name": default_group, "prefix": lambda q: q.stem.split("_")[0],
               "folder": lambda q: q.parent.name, "image": lambda q: q.stem}[group_by]
    entries = ((pth, b, grouper(pth)) for i, (pth, b) in enumerate(pairs) if i % a.every == 0)
    write_dataset(entries, a.name, config.VIEWS[a.view], a.store_size, a.max_images, a.tile)
```

`model/prepare_boxes.py` – khối chạy chính (dòng 262–263):

```python
if __name__ == "__main__":
    main()
```

`--map` sửa thẳng `config.CLASS_MAP` trong bộ nhớ trước khi đọc nhãn. Cách này đơn giản và chỉ có tác dụng trong lần chạy đó.

- `--group-by`: mặc định gom theo tên file bỏ số khung; riêng VisDrone mặc định là `prefix`, tức mã video đứng trước dấu `_` đầu tiên.
- `--every K` chỉ giữ ảnh có thứ tự chia hết cho K. Vì ảnh đã sắp theo tên, cách này lấy rải đều mọi video, tốt hơn `--max-images` (chỉ lấy N ảnh đầu, tức vài video đầu).

---

## 5. `model/prepare_coco.py`

**File này làm gì.** Chọn ảnh COCO có xe, chỉ tải đúng những ảnh đó (qua `coco_url` trong file nhãn), rồi gọi `write_dataset`. Cả bộ ảnh COCO khoảng 19 GB; ảnh có xe chỉ là một phần nhỏ.

<details><summary>Phần đầu <code>model/prepare_coco.py</code>: docstring và import (dòng 1–24), bấm để xem</summary>

```python
"""Lấy ảnh có xe từ COCO 2017 và chuyển sang định dạng trung gian của Class 2 (góc chủ yếu ngang tầm mắt).

COCO có sẵn 4 lớp trùng với đề tài: car, motorcycle, bus, truck. Không cần tải cả bộ ảnh (~19 GB):
chỉ cần file nhãn, script tự tải đúng những ảnh có xe qua đường dẫn coco_url ghi trong file nhãn.

Chuẩn bị (xem docs/HUONG_DAN_MAY_BAN.md):
    tải annotations_trainval2017.zip (khoảng 240 MB) từ cocodataset.org, giải nén vào data/class2/coco/

Chạy:
    python model/prepare_coco.py --split val2017 --download                    # ~5 nghìn ảnh gốc, chạy thử nhanh
    python model/prepare_coco.py --split train2017 --download --max-images 6000 --name coco_train

Ảnh tải về nằm ở data/class2/coco/<split>/ (không commit). Kết quả: data/class2/<name>.npz.
Ảnh nào có vùng "đám đông" (iscrowd) của lớp xe thì bỏ, vì không biết chính xác bao nhiêu xe.
"""

import argparse
import concurrent.futures as cf
import socket
import urllib.request
from pathlib import Path

import config
import prepare_boxes
```

</details>

`model/prepare_coco.py` – đoạn (dòng 26–27):

```python
COCO_DIR = config.DATA_DIR / "coco"
socket.setdefaulttimeout(30)    # kết nối treo quá 30 giây (ví dụ sau khi máy ngủ dậy) thì bỏ, thử lại
```

`socket.setdefaulttimeout(30)`: nếu một kết nối tải ảnh treo quá 30 giây (thường gặp sau khi máy ngủ dậy), nó báo lỗi để hàm `get` thử lại, thay vì treo mãi.

`model/prepare_coco.py` – `download` (dòng 30–58):

```python
def download(items, out_dir, workers=8):
    """Tải song song các ảnh chưa có. items: list (url, đường dẫn đích)."""
    todo = [(u, p) for u, p in items if not p.exists()]
    if not todo:
        return
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"Tải {len(todo)} ảnh vào {out_dir} ...")

    def get(item):
        url, path = item
        for _ in range(3):
            try:
                tmp = path.with_suffix(".part")
                urllib.request.urlretrieve(url, tmp)
                tmp.rename(path)
                return True
            except OSError:
                continue
        return False

    done = 0
    with cf.ThreadPoolExecutor(workers) as ex:
        for ok in ex.map(get, todo):
            done += 1
            if done % 200 == 0:
                print(f"  ... {done}/{len(todo)}")
    missing = sum(not p.exists() for _, p in todo)
    if missing:
        print(f"  {missing} ảnh tải lỗi (bỏ qua). Chạy lại lệnh để tải tiếp.")
```

- Bỏ qua ảnh đã có, nên tải bị ngắt thì chạy lại lệnh là tải tiếp.
- Ghi ra file `.part` rồi mới đổi tên, để file tải dở không bị coi là ảnh hợp lệ.
- `ThreadPoolExecutor(8)` tải 8 ảnh cùng lúc. Nút thắt là mạng chứ không phải CPU, nên dùng luồng là đủ.

`model/prepare_coco.py` – `main` (dòng 61–86):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="val2017", choices=["val2017", "train2017"])
    ap.add_argument("--ann", default=None, help="file nhãn (mặc định data/class2/coco/annotations/instances_<split>.json)")
    ap.add_argument("--images", default=None, help="thư mục ảnh (mặc định data/class2/coco/<split>/)")
    ap.add_argument("--download", action="store_true", help="tự tải ảnh còn thiếu qua coco_url")
    ap.add_argument("--max-images", type=int, default=None, help="giới hạn số ảnh gốc (ảnh có xe)")
    ap.add_argument("--name", default=None, help="tên nguồn (mặc định coco_val hoặc coco_train)")
    ap.add_argument("--store-size", type=int, default=config.STORE_SIZE)
    a = ap.parse_args()

    ann = Path(a.ann) if a.ann else COCO_DIR / "annotations" / f"instances_{a.split}.json"
    img_dir = Path(a.images) if a.images else COCO_DIR / a.split
    if not ann.exists():
        raise SystemExit(f"Chưa có {ann}. Tải annotations_trainval2017.zip và giải nén vào {COCO_DIR}/")
    print(f"Đọc {ann} ...")
    picked = list(prepare_boxes.read_coco(ann, img_dir))
    if a.max_images:
        picked = picked[:a.max_images]
    print(f"{len(picked)} ảnh có ô tô / xe máy / xe buýt / xe tải (đã bỏ ảnh có vùng đám đông)")
    if a.download:
        download([(info["coco_url"], path) for path, _, info in picked], img_dir)

    name = a.name or ("coco_val" if a.split == "val2017" else "coco_train")
    entries = ((path, boxes, f"img{info['id']}") for path, boxes, info in picked if path.exists())
    prepare_boxes.write_dataset(entries, name, config.VIEWS["eye"], a.store_size)
```

`model/prepare_coco.py` – khối chạy chính (dòng 89–90):

```python
if __name__ == "__main__":
    main()
```

Mỗi ảnh COCO là một nhóm riêng (`img<id>`): ảnh COCO độc lập nhau, không có khung liên tiếp. Góc camera đặt là "ngang tầm mắt", vì phần lớn ảnh COCO chụp ở độ cao người đứng.

---

## 6. `model/make_synthetic.py`

**File này làm gì.** Vẽ ảnh đường có xe bằng hình chữ nhật, để chạy thử toàn bộ pipeline trong vài phút khi chưa có dữ liệu thật. Điểm trên dữ liệu giả **không** nói gì về độ chính xác thật.

<details><summary>Phần đầu <code>model/make_synthetic.py</code>: docstring và import (dòng 1–21), bấm để xem</summary>

```python
"""Tạo bộ dữ liệu GIẢ (ảnh đường và xe vẽ bằng hình chữ nhật) để chạy thử toàn bộ pipeline trong vài phút,
trước khi có dữ liệu thật. Kết quả trên dữ liệu giả KHÔNG nói gì về độ chính xác thật; nó chỉ chứng minh
code chạy đúng từ đầu đến cuối (đổi nhãn, huấn luyện, đánh giá, lượng tử hóa, golden, xuất .mem).

Chạy:  python model/make_synthetic.py [--n 2000]      -> data/class2/synthetic.npz
       (kèm 10 ảnh PNG 640x320 ở data/class2/synthetic_png/ để thử chương trình Pi và predict_image.py)

Mỗi loại xe có hình dạng riêng để mạng phân biệt được:
    ô tô    hình chữ nhật vừa, màu ngẫu nhiên, có dải kính tối
    xe máy  hình nhỏ, tối, có chấm sáng (người lái)
    xe buýt hình dài, có dãy cửa sổ
    xe tải  hình dài vừa, đầu xe khác màu thùng xe
Góc "trên cao": xe cùng cỡ; góc "ngang tầm mắt": xe ở gần (phía dưới ảnh) to hơn xe ở xa.
"""

import argparse

import numpy as np

import config
import labels
```

</details>

`model/make_synthetic.py` – đoạn (dòng 23):

```python
BASE = {1: (12, 7), 2: (7, 4), 3: (26, 9), 4: (20, 9)}      # (dài, rộng) điểm ảnh ở ảnh 128
```

`model/make_synthetic.py` – `draw_vehicle` (dòng 26–57):

```python
def draw_vehicle(img, cls, cx, cy, length, width, horizontal, rng):
    w, h = (length, width) if horizontal else (width, length)
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    x1, y1 = x0 + max(int(round(w)), 2), y0 + max(int(round(h)), 2)
    s = img.shape[0]
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x1, s), min(y1, s)
    if xa >= xb or ya >= yb:
        return
    body = rng.integers(40, 230, 3)
    if cls == 2:
        body = rng.integers(10, 60, 3)
    img[ya:yb, xa:xb] = body
    if cls == 1:                                            # dải kính
        if horizontal:
            k = xa + (xb - xa) // 3
            img[ya:yb, k:k + max(1, (xb - xa) // 6)] = 25
        else:
            k = ya + (yb - ya) // 3
            img[k:k + max(1, (yb - ya) // 6), xa:xb] = 25
    elif cls == 2:                                          # người lái
        img[(ya + yb) // 2, (xa + xb) // 2] = 230
    elif cls == 3:                                          # cửa sổ
        if horizontal:
            img[ya + 1:yb - 1, xa:xb:3] = 30
        else:
            img[ya:yb:3, xa + 1:xb - 1] = 30
    elif cls == 4:                                          # đầu xe khác màu
        cab = 255 - body
        if horizontal:
            img[ya:yb, xa:xa + max(2, (xb - xa) // 4)] = cab
        else:
            img[ya:ya + max(2, (yb - ya) // 4), xa:xb] = cab
```

Mỗi lớp có một chi tiết riêng để mạng phân biệt được: ô tô có dải kính, xe máy có chấm sáng, xe buýt có dãy cửa sổ, xe tải có đầu xe khác màu. Toạ độ được kẹp vào khung ảnh (`xa, ya, xb, yb`) để xe sát biên không làm lỗi chỉ số mảng.

`model/make_synthetic.py` – `make_image` (dòng 60–86):

```python
def make_image(rng, view, s=config.STORE_SIZE):
    img = np.full((s, s, 3), rng.integers(70, 120), dtype=np.float32)
    img += rng.normal(0, 6, img.shape)
    horizontal_road = rng.random() < 0.5
    for k in range(1, 4):                                   # vạch kẻ đường
        p = k * s // 4
        if horizontal_road:
            img[p, ::6] = 210
        else:
            img[::6, p] = 210
    img = np.clip(img, 0, 255).astype(np.uint8)
    objs, boxes = [], []
    for _ in range(rng.integers(3, 16)):
        cls = int(rng.choice([1, 1, 1, 2, 2, 2, 2, 3, 4]))
        cx, cy = rng.uniform(4, s - 4), rng.uniform(4, s - 4)
        scale = rng.uniform(0.8, 1.3) if view == 0 else 0.4 + 1.3 * cy / s
        length, width = BASE[cls][0] * scale, BASE[cls][1] * scale
        horizontal = horizontal_road if view == 0 else True
        w, h = (length, width) if horizontal else (width, length)
        box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
        if any(not (box[2] < b[0] - 1 or box[0] > b[2] + 1 or box[3] < b[1] - 1 or box[1] > b[3] + 1)
               for b in boxes):
            continue                                        # bỏ xe chồng lên xe khác
        boxes.append(box)
        draw_vehicle(img, cls, cx, cy, length, width, horizontal, rng)
        objs.append((cx, cy, w, h, cls))
    return img, objs
```

- Góc trên cao: xe cùng cỡ (hệ số 0,8–1,3) và nằm theo hướng đường.
- Góc ngang tầm mắt: hệ số cỡ tăng theo `cy`, nên xe ở dưới ảnh (gần camera) to hơn. Đây chính là khó khăn của góc ngang tầm mắt mà lộ trình nêu ở mục Rủi ro.
- Xe chồng lên xe khác bị bỏ, để nhãn sạch.

`model/make_synthetic.py` – `main` (dòng 89–111):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=2000, help="số ảnh")
    ap.add_argument("--seed", type=int, default=config.SEED)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    images, objects, view, group = [], [], [], []
    for i in range(a.n):
        v = i % 2
        img, objs = make_image(rng, v)
        images.append(img)
        objects += [(i, *o) for o in objs]
        view.append(v)
        group.append(f"video{i // 20:03d}")                # 20 ảnh liên tiếp coi như cùng một video
    out = config.DATA_DIR / "synthetic.npz"
    labels.save_source(out, "synthetic", images, objects, view, group)
    png = config.DATA_DIR / "synthetic_png"
    png.mkdir(parents=True, exist_ok=True)
    from PIL import Image
    for k in range(min(10, a.n // 2)):                     # ghép 2 ảnh cạnh nhau thành khung 2:1
        Image.fromarray(np.concatenate([images[2 * k], images[2 * k + 1]], 1)).resize((640, 320)).save(
            png / f"khung{k:02d}.png")
    print(f"✓ Đã ghi {out} : {a.n} ảnh, {len(objects)} xe; ảnh mẫu ở {png}")
```

`model/make_synthetic.py` – khối chạy chính (dòng 114–115):

```python
if __name__ == "__main__":
    main()
```

Cứ 20 ảnh liên tiếp được coi là một "video" (cùng nhóm), để thử luôn cách chia theo nhóm. Hàm còn ghi 10 ảnh PNG mẫu để thử `predict_image.py` và chương trình Pi.

---

## 7. `model/data.py`

**File này làm gì.** Gộp các nguồn `.npz`, chia train/val/test theo nhóm, tăng cường dữ liệu, tạo tensor ảnh và nhãn lưới cho PyTorch. Chạy riêng file này để xem thống kê dữ liệu.

<details><summary>Phần đầu <code>model/data.py</code>: docstring và import (dòng 1–19), bấm để xem</summary>

```python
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
```

</details>

`model/data.py` – `available_sources` (dòng 23–24):

```python
def available_sources():
    return sorted(p.stem for p in config.DATA_DIR.glob("*.npz"))
```

`model/data.py` – `load_sources` (dòng 27–46):

```python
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
```

Tên nhóm được ghép thêm tên nguồn (`coco_val:img123`), để hai nguồn trùng tên nhóm không bị gộp nhầm. `objs` là danh sách, mỗi ảnh một mảng (k, 5), vì mỗi ảnh có số xe khác nhau.

`model/data.py` – `split_of` (dòng 49–56):

```python
def split_of(group, seed=config.SEED):
    """Gán nhóm ảnh vào train / val / test bằng hàm băm (ổn định: thêm dữ liệu mới không xáo trộn nhóm cũ)."""
    u = (zlib.crc32(f"{seed}:{group}".encode()) % 10_000) / 10_000
    if u < config.TEST_FRACTION:
        return "test"
    if u < config.TEST_FRACTION + config.VAL_FRACTION:
        return "val"
    return "train"
```

`model/data.py` – đoạn (dòng 59):

```python
TEST_ONLY_PREFIX = "test_"     # nguồn có tên bắt đầu bằng test_ chỉ dùng để chấm, không bao giờ để huấn luyện
```

`model/data.py` – `split` (dòng 62–67):

```python
def split(ds):
    """Trả về dict 'train'/'val'/'test' -> mảng chỉ số ảnh.
    Ảnh của nguồn tên bắt đầu bằng "test_" (ví dụ test_cauvuot, tập test giống cảnh demo) luôn vào 'test'."""
    tags = np.array(["test" if str(s).startswith(TEST_ONLY_PREFIX) else split_of(g)
                     for g, s in zip(ds["group"], ds["source"])])
    return {k: np.flatnonzero(tags == k) for k in ("train", "val", "test")}
```

**Nguồn chỉ dùng để chấm.** Nguồn có tên bắt đầu bằng `test_` (hằng `TEST_ONLY_PREFIX`) luôn vào tập test, bất kể nhóm. Đây là cách giữ tập test giống cảnh demo (video Việt Nam do nhóm gán nhãn) tách hẳn khỏi huấn luyện: dù chạy `train.py` với mọi nguồn trong `data/class2/`, ảnh của `test_...` cũng không bao giờ lọt vào train hay val.

- Mỗi nhóm được băm (CRC32 của seed + tên nhóm) thành một số u trong [0, 1). u < 0,15 vào test; u < 0,25 vào val; còn lại vào train.
- So với xáo trộn ngẫu nhiên, cách này có hai lợi ích:
  1. Kết quả **không đổi** giữa các lần chạy và giữa các máy.
  2. Thêm nguồn mới **không làm xáo trộn** nhóm cũ: ảnh test hôm nay vẫn là ảnh test tuần sau, nên so sánh giữa các lượt chạy công bằng.

`model/data.py` – `crop_resize` (dòng 71–82):

```python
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
```

Pillow cắt và thu nhỏ trong một bước (`resize(..., box=...)`), chấp nhận toạ độ thực nên vùng cắt không bị làm tròn. Tâm và kích thước xe biến đổi theo đúng hệ số `k = size / c`. Xe có tâm rơi ra ngoài vùng cắt bị bỏ.

`model/data.py` – `augment` (dòng 85–100):

```python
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
```

- Cắt 75–100% cạnh rồi thu về `size`: xe to lên tối đa 1/0,75 ≈ 1,33 lần và dịch vị trí ngẫu nhiên.
- Lật ngang: toạ độ x đổi thành `size − x`. Không lật dọc, vì cảnh ngang tầm mắt lộn ngược không có ngoài đời.
- Độ sáng, độ tương phản, nhiễu áp lên ảnh RGB **trước** khi đổi xám, nên giống thay đổi ánh sáng thật.

`model/data.py` – `plain` (dòng 103–105):

```python
def plain(img, objs, size):
    """Không tăng cường (val/test): lấy cả ảnh lưu, thu về size."""
    return crop_resize(img, objs, 0, 0, img.shape[0], size)
```

`model/data.py` – `to_tensor` (dòng 108–112):

```python
def to_tensor(img_u8, gray):
    """uint8 (S,S,3) -> tensor float (C,S,S) = pixel/256 (cùng thang với golden model: f = 8 bit phần lẻ)."""
    from preprocess import to_gray
    x = to_gray(img_u8)[None] if gray else img_u8.transpose(2, 0, 1)
    return torch.from_numpy(np.ascontiguousarray(x)).float() / 256.0
```

Chia 256 (không phải 255) để khớp quy ước số của golden model: ảnh vào có f = 8 bit phần lẻ, tức x = pixel/256. Mạng float và mạng số nguyên nhìn cùng một thang.

`model/data.py` – `GridDataset` (dòng 115–136):

```python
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
```

- `item()` trả ảnh uint8 và danh sách xe, dùng cho cả đánh giá. `__getitem__` thêm bước tạo lưới nhãn và tensor cho huấn luyện.
- Nhãn lưới được tạo **sau** tăng cường, từ tâm xe đã biến đổi. Vì vậy nhãn luôn khớp ảnh.

`model/data.py` – `stats` (dòng 140–154):

```python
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
```

`model/data.py` – `main` (dòng 157–178):

```python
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
```

`model/data.py` – khối chạy chính (dòng 181–182):

```python
if __name__ == "__main__":
    main()
```

Bảng thống kê trả lời ba câu hỏi trước khi huấn luyện:
1. Lớp nào ít mẫu? Có cần `--balance` không?
2. Bao nhiêu phần trăm xe quá nhỏ ở ảnh 96?
3. Bao nhiêu phần trăm xe bị trùng ô?

Hai câu sau là căn cứ chọn 96 hay 128.

---

## 8. `model/net.py`

**File này làm gì.** Định nghĩa mạng FOMO và các hàm đếm tham số, MAC, trường tiếp nhận (những con số trong lộ trình và `model_spec.md`).

<details><summary>Phần đầu <code>model/net.py</code>: docstring và import (dòng 1–18), bấm để xem</summary>

```python
"""Mạng FOMO cho Class 2: chỉ có tích chập, đầu ra là một lưới, mỗi ô cho điểm của 5 lớp (nền + 4 loại xe).

    ảnh (C, S, S) --conv3x3+BN+ReLU+pool--> (c1, S/2) --...+pool--> (c2, S/4) --...+pool--> (c3, S/8)
                  --conv3x3+BN+ReLU--> (c4, S/8) --conv1x1--> (5, S/8, S/8)

Không có lớp Linear ở cuối, nên đầu ra giữ bố cục không gian: ô (i, j) của lưới ứng với vùng 8x8 điểm ảnh
(8i..8i+7, 8j..8j+7) của ảnh vào. Head conv 1x1 chính là một lớp Linear c4 -> 5 dùng chung cho mọi ô.
BatchNorm chỉ dùng lúc huấn luyện; quantize.py gộp nó vào trọng số conv trước khi lượng tử hóa.

Chạy:  python model/net.py [--arch F8] [--img 96] [--rgb]   -> in số tham số, số MAC và trường tiếp nhận
"""

import argparse

import torch
import torch.nn as nn

import config
```

</details>

`model/net.py` – `FomoNet` (dòng 21–34):

```python
class FomoNet(nn.Module):
    def __init__(self, channels=config.ARCHS[config.DEFAULT_ARCH], in_ch=1, num_classes=config.NUM_CLASSES):
        super().__init__()
        layers, c_in = [], in_ch
        for i, c in enumerate(channels):
            layers += [nn.Conv2d(c_in, c, 3, padding=1, bias=False), nn.BatchNorm2d(c), nn.ReLU(inplace=True)]
            if i < 3:                                   # 3 lần pool -> stride 8
                layers.append(nn.MaxPool2d(2))
            c_in = c
        self.features = nn.Sequential(*layers)
        self.head = nn.Conv2d(c_in, num_classes, 1)    # conv 1x1, có bias, không ReLU (ra logit)

    def forward(self, x):
        return self.head(self.features(x))
```

- Mỗi tầng là Conv 3×3 (không bias, vì BN đã có bias) + BN + ReLU. Ba tầng đầu có thêm MaxPool 2×2, nên ảnh 96 → 48 → 24 → 12.
- `head` là Conv 1×1 có bias, **không** ReLU, vì đầu ra là logit (điểm có thể âm), sau đó lấy argmax.
- So với mạng phân loại của Class 1, ở đây **không có** `flatten` và Linear: đầu ra vẫn là ảnh 5 kênh kích thước 12×12, mỗi điểm là một ô lưới.

`model/net.py` – `build` (dòng 37–38):

```python
def build(arch, gray):
    return FomoNet(config.ARCHS[arch], in_ch=1 if gray else 3)
```

`model/net.py` – `count_params` (dòng 41–42):

```python
def count_params(model):
    return sum(p.numel() for p in model.parameters())
```

`model/net.py` – `deploy_params` (dòng 45–51):

```python
def deploy_params(arch, gray):
    """Số tham số sau khi gộp BN (con số phần cứng phải lưu): trọng số conv + bias mỗi kênh + head."""
    chans, c_in, n = config.ARCHS[arch], 1 if gray else 3, 0
    for c in chans:
        n += c_in * c * 9 + c
        c_in = c
    return n + c_in * config.NUM_CLASSES + config.NUM_CLASSES
```

Số tham số phần cứng phải lưu (sau khi gộp BN): mỗi tầng `c_in × c × 9` trọng số cộng `c` bias. Với F8 xám: 80 + 1.168 + 4.640 + 9.248 + 165 = 15.301.

`model/net.py` – `mac_per_layer` (dòng 54–63):

```python
def mac_per_layer(arch, img_size, gray):
    """Số phép nhân-cộng (MAC) từng tầng cho một ảnh. Conv tính ở độ phân giải TRƯỚC pool."""
    chans, c_in, s, out = config.ARCHS[arch], 1 if gray else 3, img_size, []
    for i, c in enumerate(chans):
        out.append((f"conv{i + 1}", s * s * c * c_in * 9))
        c_in = c
        if i < 3:
            s //= 2
    out.append(("head", s * s * config.NUM_CLASSES * c_in))
    return out
```

Conv tính MAC ở độ phân giải **trước** pool, vì pool đứng sau conv. Ví dụ conv1: 96 × 96 × 8 × 1 × 9 = 663.552.

`model/net.py` – `receptive_field` (dòng 66–74):

```python
def receptive_field():
    """Trường tiếp nhận của một ô đầu ra (điểm ảnh): conv3x3 cộng 2*bước nhảy, pool cộng 1*bước nhảy."""
    rf, jump = 1, 1
    for i in range(4):
        rf += 2 * jump
        if i < 3:
            rf += jump
            jump *= 2
    return rf
```

Mỗi conv 3×3 nới vùng nhìn thêm 2 bước nhảy, mỗi pool thêm 1 bước nhảy rồi nhân đôi bước nhảy: 1 → 3 → 4 → 8 → 10 → 18 → 22 → 38. Một ô đầu ra "nhìn" vùng 38×38 điểm ảnh, đủ bao một chiếc xe cỡ vài chục điểm ảnh.

`model/net.py` – `main` (dòng 77–95):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", default=config.DEFAULT_ARCH, choices=list(config.ARCHS))
    ap.add_argument("--img", type=int, default=config.IMG_SIZE)
    ap.add_argument("--rgb", action="store_true")
    a = ap.parse_args()
    gray = not a.rgb
    m = build(a.arch, gray)
    y = m(torch.zeros(1, 1 if gray else 3, a.img, a.img))
    macs = mac_per_layer(a.arch, a.img, gray)
    total = sum(v for _, v in macs)
    print(f"{a.arch}, ảnh {a.img}x{a.img} {'xám' if gray else 'RGB'} -> đầu ra {tuple(y.shape[1:])}")
    print(f"Tham số khi huấn luyện (có BN): {count_params(m):,}   sau khi gộp BN: {deploy_params(a.arch, gray):,}")
    for name, v in macs:
        print(f"  {name:6s} {v:>12,} MAC")
    print(f"  tổng   {total:>12,} MAC")
    for dsp in (16, 32):
        print(f"  thời gian tính cận dưới @20 MHz, {dsp} DSP: {total / dsp / 20e6 * 1e3:.1f} ms")
    print(f"Trường tiếp nhận mỗi ô: {receptive_field()} x {receptive_field()} điểm ảnh")
```

`model/net.py` – khối chạy chính (dòng 98–99):

```python
if __name__ == "__main__":
    main()
```

---

## 9. `model/postprocess.py`

**File này làm gì.** Từ lưới mã lớp ra danh sách xe và số xe. Pi dùng y hệt file này, nên con số đếm trên màn hình demo trùng với con số khi đánh giá.

<details><summary>Phần đầu <code>model/postprocess.py</code>: docstring và import (dòng 1–15), bấm để xem</summary>

```python
"""Hậu xử lý: từ lưới mã lớp (FPGA hoặc mô hình trả về) ra danh sách xe và số xe theo lớp.

Dùng chung cho đánh giá trên máy tính và chương trình trên Raspberry Pi, nên chỉ dùng NumPy.

Mỗi ô có một mã lớp (0 nền, 1..4 loại xe), là argmax của 5 điểm ở ô đó. Có hai cách đổi lưới ra xe:
  - Mặc định (merge=False): mỗi ô sáng là một xe, vị trí = tâm ô. Mạng được huấn luyện để chỉ sáng ở ô
    chứa TÂM xe, nên đây là cách đọc khớp với nhãn.
  - merge=True: các ô CÙNG LỚP nằm kề nhau (8 hướng) gộp thành một cụm = một xe, vị trí = trọng tâm cụm.
    Sửa được lỗi xe to sáng 2–3 ô, nhưng gộp nhầm các xe đứng sát nhau thành một.
Thử trên dữ liệu thật (COCO val + VisDrone val, 08/12/2026): bỏ gộp tăng F1 test từ 0,362 lên 0,398 (Recall
0,33 -> 0,56), vì ở cảnh đông xe các xe sát nhau bị gộp rất nhiều. Vì vậy mặc định là không gộp; nên thử lại
với dữ liệu camera giao thông giống cảnh demo bằng --merge.
"""

import numpy as np
```

</details>

`model/postprocess.py` – đoạn (dòng 17):

```python
NEIGHBORS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
```

`model/postprocess.py` – `components` (dòng 20–42):

```python
def components(class_map):
    """class_map: (G, G) số nguyên. Trả về list (lớp, trọng tâm hàng, trọng tâm cột, số ô) cho từng cụm."""
    g_h, g_w = class_map.shape
    seen = np.zeros(class_map.shape, dtype=bool)
    out = []
    for r in range(g_h):
        for c in range(g_w):
            k = int(class_map[r, c])
            if k <= 0 or seen[r, c]:
                continue
            stack, cells = [(r, c)], []
            seen[r, c] = True
            while stack:                                    # tìm theo chiều sâu, không đệ quy
                y, x = stack.pop()
                cells.append((y, x))
                for dy, dx in NEIGHBORS:
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < g_h and 0 <= nx < g_w and not seen[ny, nx] and class_map[ny, nx] == k:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
            ys, xs = zip(*cells)
            out.append((k, float(np.mean(ys)) + 0.5, float(np.mean(xs)) + 0.5, len(cells)))
    return out
```

- Tìm thành phần liên thông (connected components) theo 8 hướng, chỉ nối các ô **cùng lớp**.
- Dùng ngăn xếp thay cho đệ quy để không lo tràn ngăn xếp.
- Trọng tâm cụm = trung bình chỉ số ô + 0,5 (tâm của ô). Lưới 12×12 nhỏ, nên vòng lặp Python vẫn nhanh: khoảng 0,2 ms mỗi khung khi chạy thử.

`model/postprocess.py` – `detect` (dòng 45–53):

```python
def detect(class_map, merge=False):
    """Lưới mã lớp -> mảng (n, 3) [lớp, cx, cy] với cx, cy tính bằng ô (tâm ô (i, j) là (j+0.5, i+0.5)).
    merge=False (mặc định): mỗi ô sáng là một xe. merge=True: gộp các ô cùng lớp kề nhau thành một xe."""
    if merge:
        dets = [(k, cx, cy) for k, cy, cx, _ in components(class_map)]
    else:
        ys, xs = np.nonzero(class_map > 0)
        dets = [(int(class_map[y, x]), x + 0.5, y + 0.5) for y, x in zip(ys, xs)]
    return np.array(dets, dtype=np.float32).reshape(-1, 3)
```

Mặc định (`merge=False`) mỗi ô sáng là một xe. `merge=True` gộp các ô cùng lớp kề nhau: sửa được lỗi xe to sáng nhiều ô, nhưng gộp nhầm các xe đứng sát nhau. Lần thử đầu trên dữ liệu thật (COCO val + VisDrone val), bỏ gộp cho F1 test 0,398 so với 0,362 khi gộp: Recall tăng từ 0,33 lên 0,56, vì ở cảnh drone đông xe, cả hàng xe đỗ sát nhau bị gộp thành một. Vì vậy mặc định là không gộp. Hàm `components` vẫn giữ lại để thử với `--merge` trên dữ liệu camera giao thông giống cảnh demo.

`model/postprocess.py` – `count` (dòng 56–58):

```python
def count(dets, num_classes=5):
    """Số xe mỗi lớp: mảng độ dài num_classes (phần tử 0 luôn bằng 0)."""
    return np.bincount(dets[:, 0].astype(int), minlength=num_classes)[:num_classes]
```

`model/postprocess.py` – `argmax_map` (dòng 61–64):

```python
def argmax_map(logits):
    """logits (K, G, G) -> mã lớp (G, G). Khi hai lớp bằng điểm, chọn chỉ số NHỎ hơn
    (np.argmax lấy vị trí lớn nhất đầu tiên). RTL phải theo đúng quy tắc này để khớp từng bit."""
    return np.argmax(logits, axis=0)
```

Quy tắc bằng điểm phải ghi ra rõ, vì RTL dùng phép so sánh và phải chọn cùng một chỉ số. Ví dụ RTL dùng `>=` (lấy chỉ số lớn hơn khi bằng điểm) thì sẽ lệch vài ô so với golden, dù mọi phép nhân cộng đều đúng.

---

## 10. `model/evaluate.py`

**File này làm gì.** Chấm điểm: ghép dự đoán với xe có nhãn, tính P/R/F1 theo lớp và theo góc camera, cùng sai số đếm. `train.py` gọi nó mỗi epoch trên tập val; `quantize.py` gọi nó để so float với số nguyên.

<details><summary>Phần đầu <code>model/evaluate.py</code>: docstring và import (dòng 1–29), bấm để xem</summary>

```python
"""Đánh giá mô hình đếm xe: Precision / Recall / F1 theo lớp và theo góc camera, sai số đếm (MAE).

Chạy:
    python model/evaluate.py --run F8_96g                 # mô hình float, tập test
    python model/evaluate.py --run F8_96g --int           # mô hình số nguyên (golden_int, cần quantize.py trước)
    python model/evaluate.py --run F8_96g --write         # ghi bảng vào model/results.md

Quy tắc chấm (giống mục "Đánh giá" của lộ trình):
  - Dự đoán = các ô sáng (postprocess.detect; --merge: gộp ô kề nhau thành cụm). Nhãn = tâm xe đủ lớn.
  - Một dự đoán ĐÚNG (TP) khi cùng lớp với một xe và ô của hai bên lệch không quá MATCH_CELLS ô theo
    mỗi chiều. Mỗi xe chỉ ghép với một dự đoán (ghép tham lam theo khoảng cách gần nhất).
  - Dự đoán thừa (FP): không ghép được với xe nào. Riêng dự đoán nằm cạnh một xe quá nhỏ thì bỏ qua.
  - Xe bị sót (FN): không có dự đoán nào ghép được.
  - P = TP/(TP+FP), R = TP/(TP+FN), F1 = 2PR/(P+R).
  - MAE theo lớp: trung bình mỗi ảnh của tổng |số xe đếm được − số xe thật| qua 4 lớp (nhầm loại bị tính 2 lần).
  - MAE tổng: trung bình |tổng số xe đếm được − tổng số xe thật| mỗi ảnh, không xét loại xe. So với "TB xe/ảnh"
    (số xe có nhãn trung bình mỗi ảnh): đoán 0 xe cho mọi ảnh thì MAE tổng bằng đúng con số này.
"""

import argparse

import numpy as np
import torch

import config
import data
import labels
import net
import postprocess
```

</details>

`model/evaluate.py` – `match` (dòng 33–62):

```python
def match(dets, gt, ignored, radius=config.MATCH_CELLS, class_aware=True):
    """dets, gt: (n, 3) [lớp, cx, cy] tính bằng ô; ignored: (q, 2) [cx, cy] của xe quá nhỏ.
    Trả về (tp, fp, fn) là mảng độ dài NUM_CLASSES (theo lớp của nhãn với tp/fn, của dự đoán với fp)."""
    k = config.NUM_CLASSES
    tp, fp, fn = np.zeros(k, int), np.zeros(k, int), np.zeros(k, int)
    dc, gc = np.floor(dets[:, 1:3]).astype(int), np.floor(gt[:, 1:3]).astype(int)
    pairs = []
    for i in range(len(dets)):
        for j in range(len(gt)):
            if class_aware and dets[i, 0] != gt[j, 0]:
                continue
            if np.abs(dc[i] - gc[j]).max() <= radius:
                pairs.append((float(np.hypot(*(dets[i, 1:3] - gt[j, 1:3]))), i, j))
    used_d, used_g = set(), set()
    for _, i, j in sorted(pairs):
        if i not in used_d and j not in used_g:
            used_d.add(i)
            used_g.add(j)
            tp[int(gt[j, 0])] += 1
    ic = np.floor(ignored).astype(int).reshape(-1, 2)
    for i in range(len(dets)):
        if i in used_d:
            continue
        if len(ic) and (np.abs(ic - dc[i]).max(axis=1) <= radius).any():
            continue                                    # nằm cạnh xe quá nhỏ: không tính là sai
        fp[int(dets[i, 0])] += 1
    for j in range(len(gt)):
        if j not in used_g:
            fn[int(gt[j, 0])] += 1
    return tp, fp, fn
```

- Tạo mọi cặp (dự đoán, xe) cùng lớp, lệch không quá `radius` ô theo mỗi chiều (khoảng cách Chebyshev trên chỉ số ô), rồi ghép tham lam từ cặp gần nhất. Mỗi dự đoán và mỗi xe chỉ dùng một lần, nên 2 dự đoán cho 1 xe thì có 1 TP và 1 FP.
- Dự đoán không ghép được nhưng nằm cạnh một xe quá nhỏ thì bỏ qua. Mạng thấy một chiếc xe thật mà nhãn không bắt buộc, nên không nên phạt.
- `class_aware=False` cho F1 "chỉ xét vị trí": cho biết lỗi nằm ở **tìm** xe hay ở **phân loại** xe.

`model/evaluate.py` – `prf` (dòng 65–68):

```python
def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)
```

`model/evaluate.py` – `load_model` (dòng 72–77):

```python
def load_model(run):
    ck = torch.load(config.CKPT_DIR / f"{run}.pt", map_location="cpu", weights_only=False)
    model = net.build(ck["arch"], ck["gray"])
    model.load_state_dict(ck["state_dict"])
    model.eval()
    return model, ck
```

`model/evaluate.py` – `float_predictor` (dòng 80–86):

```python
def float_predictor(model):
    def run(batch_imgs, gray):
        x = torch.stack([data.to_tensor(im, gray) for im in batch_imgs])
        with torch.no_grad():
            logits = model(x).numpy()
        return [postprocess.argmax_map(l) for l in logits]
    return run
```

`model/evaluate.py` – `int_predictor` (dòng 89–94):

```python
def int_predictor(qlayers):
    import golden_int

    def run(batch_imgs, gray):
        return list(golden_int.class_maps(np.stack(batch_imgs), qlayers, gray))
    return run
```

Hai hàm "predictor" có cùng giao diện (nhận danh sách ảnh uint8, trả danh sách lưới mã lớp). Vì vậy `evaluate()` chấm được cả mô hình float lẫn golden số nguyên mà không cần sửa gì.

`model/evaluate.py` – `evaluate` (dòng 97–125):

```python
def evaluate(ds, idx, predictor, size, gray, merge=False, batch=128):
    """Chấm trên các ảnh idx. Trả về dict kết quả tổng, theo lớp, theo góc camera, MAE và danh sách lưới."""
    k = config.NUM_CLASSES
    agg = {v: np.zeros((3, k), int) for v in ("all", *config.VIEW_VI)}
    loc = np.zeros(3, int)                              # bỏ qua loại xe, chỉ xét vị trí
    abs_err, abs_total, n_gt, maps = [], [], [], []
    for s in range(0, len(idx), batch):
        part = idx[s:s + batch]
        items = [data.plain(ds["images"][j], ds["objs"][j], size) for j in part]
        cmaps = predictor([im for im, _ in items], gray)
        for j, (_, objs), cm in zip(part, items, cmaps):
            maps.append(cm)
            big, small = labels.split_objects(objs)
            gt = np.c_[big[:, 4], big[:, :2] / config.STRIDE].astype(np.float32)
            ign = small[:, :2] / config.STRIDE
            dets = postprocess.detect(cm, merge)
            tp, fp, fn = match(dets, gt, ign)
            for key in ("all", int(ds["view"][j])):
                if key in agg:
                    agg[key] += np.stack([tp, fp, fn])
            loc += np.array(match(dets, gt, ign, class_aware=False)).sum(1)
            pc = postprocess.count(dets, k)[1:]
            gc = np.bincount(gt[:, 0].astype(int), minlength=k)[1:k]
            abs_err.append(np.abs(pc - gc).sum())
            abs_total.append(abs(int(pc.sum()) - int(gc.sum())))
            n_gt.append(int(gc.sum()))
    return {"agg": agg, "loc": loc, "mae": float(np.mean(abs_err)) if abs_err else 0.0,
            "mae_total": float(np.mean(abs_total)) if abs_total else 0.0,
            "gt_mean": float(np.mean(n_gt)) if n_gt else 0.0, "n": len(idx), "maps": maps}
```

- Ảnh đánh giá không tăng cường (`data.plain`).
- Toạ độ xe đổi sang đơn vị ô (chia `STRIDE`) để so với dự đoán.
- Kết quả cộng dồn vào `"all"` và vào góc camera của ảnh.
- MAE theo lớp cộng sai số của cả 4 lớp mỗi ảnh. Ví dụ đếm 3 ô tô, 5 xe máy trong khi thật là 4 ô tô, 5 xe máy thì sai số ảnh đó là 1. Nếu một ô tô bị đoán thành xe máy thì sai số là 2 (thiếu 1 ô tô, thừa 1 xe máy).
- MAE tổng số xe bỏ qua loại: chỉ so tổng số xe đếm được với tổng số xe thật. `gt_mean` là số xe có nhãn trung bình mỗi ảnh; đoán 0 xe cho mọi ảnh thì MAE tổng bằng đúng `gt_mean`, nên đây là mốc để biết mô hình đếm có tốt hơn "không làm gì" hay không.

`model/evaluate.py` – `table` (dòng 128–149):

```python
def table(res):
    """Bảng markdown: F1 theo lớp (cột) và theo góc camera (dòng)."""
    k = config.NUM_CLASSES
    head = "| Góc camera | Số xe có nhãn | " + " | ".join(f"F1 {config.CLASS_VI[c]}" for c in range(1, k)) \
           + " | P chung | R chung | F1 chung |\n|" + "---|" * (k + 4) + "\n"
    rows = []
    for key, name in [("all", "tất cả"), *config.VIEW_VI.items()]:
        a = res["agg"][key]
        if a.sum() == 0:
            continue
        f1s = []
        for c in range(1, k):
            tp, fp, fn = a[:, c]
            f1s.append("–" if tp + fp + fn == 0 else f"{prf(tp, fp, fn)[2]:.3f}")
        p, r, f = prf(*a[:, 1:].sum(1))
        rows.append(f"| {name} | {int(a[[0, 2], 1:].sum())} | " + " | ".join(f1s)
                    + f" | {p:.3f} | {r:.3f} | **{f:.3f}** |")
    p, r, f = prf(*res["loc"])
    foot = (f"\n\nChỉ xét vị trí, bỏ qua loại xe: P {p:.3f}, R {r:.3f}, "
            f"F1 {f:.3f}.\n\nSai số đếm trên {res['n']} ảnh: MAE theo lớp {res['mae']:.2f}, "
            f"MAE tổng số xe {res['mae_total']:.2f} (trung bình {res['gt_mean']:.2f} xe có nhãn mỗi ảnh).")
    return head + "\n".join(rows) + foot
```

`model/evaluate.py` – `main` (dòng 152–179):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="tên lượt chạy, ví dụ F8_96g")
    ap.add_argument("--int", action="store_true", help="dùng mô hình số nguyên (golden_int)")
    ap.add_argument("--split", default="test", choices=["train", "val", "test"])
    ap.add_argument("--sources", default=None, help="mặc định: các nguồn đã dùng khi huấn luyện")
    ap.add_argument("--merge", action="store_true", help="gộp các ô cùng lớp kề nhau thành một xe")
    ap.add_argument("--write", action="store_true", help="ghi bảng vào model/results.md")
    a = ap.parse_args()

    model, ck = load_model(a.run)
    sources = a.sources.split(",") if a.sources else ck["sources"]
    ds = data.load_sources(sources)
    idx = data.split(ds)[a.split]
    if a.int:
        import golden_int
        predictor = int_predictor(golden_int.load_qparams(config.export_dir_for(a.run) / "qparams.npz"))
    else:
        predictor = float_predictor(model)
    res = evaluate(ds, idx, predictor, ck["img"], ck["gray"], merge=a.merge)
    kind = ("số nguyên" if a.int else "float") + (", gộp ô" if a.merge else "")
    title = f"Đánh giá {a.run} ({kind}, tập {a.split}, nguồn {','.join(sources)})"
    print(title)
    print(table(res))
    if a.write:
        import report
        report.update_section(title, table(res))
        print(f"✓ Đã ghi vào {config.RESULTS_FILE.relative_to(config.REPO_ROOT)}")
```

`model/evaluate.py` – khối chạy chính (dòng 182–183):

```python
if __name__ == "__main__":
    main()
```

---

## 11. `model/train.py`

**File này làm gì.** Huấn luyện mạng, lưu checkpoint tốt nhất theo F1 trên tập val, vẽ đồ thị, ghi `results.md`.

<details><summary>Phần đầu <code>model/train.py</code>: docstring và import (dòng 1–30), bấm để xem</summary>

```python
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
```

</details>

`model/train.py` – `class_weights` (dòng 33–46):

```python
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
```

Vì sao cần trọng số lớp:
- Ảnh có 8 xe trên lưới 144 ô thì 136 ô là nền (94%). Nếu mọi ô nặng như nhau, mạng trả "nền" ở mọi ô đã đúng 94% ô, loss đã thấp, nên mạng không có động lực tìm xe.
- Nhân loss của ô có xe với `obj_weight` (mặc định 10) cân lại điều đó.
- `--balance` thêm hệ số căn bậc hai, chặn trên 4 lần, cho lớp hiếm (xe buýt, xe tải). Không dùng tỉ lệ thẳng vì lớp rất hiếm sẽ nhận trọng số quá lớn và làm mạng báo nhầm nhiều.

`model/train.py` – `sample_weights` (dòng 49–53):

```python
def sample_weights(ds, idx, factor):
    """Trọng số bốc mẫu cho từng ảnh train: ảnh có ít nhất một xe thuộc config.OVERSAMPLE_CLASSES (xe buýt,
    xe tải) nặng gấp `factor` lần ảnh khác. Trả về (trọng số, tỉ lệ ảnh có xe hiếm)."""
    rare = np.array([np.isin(ds["objs"][j][:, 4].astype(int), config.OVERSAMPLE_CLASSES).any() for j in idx])
    return torch.as_tensor(np.where(rare, factor, 1.0), dtype=torch.double), float(rare.mean())
```

`--oversample K` là cách thứ hai để giúp lớp hiếm, khác `--balance`:
- `--balance` giữ nguyên ảnh, chỉ tăng trọng số loss của ô xe buýt, xe tải. Thử ngày 08/12: không giúp, F1 chung còn giảm.
- `--oversample K` đổi **ảnh nào được đưa vào mỗi epoch**: ảnh có ít nhất một xe buýt hoặc xe tải được bốc nhiều gấp K lần ảnh khác (`WeightedRandomSampler`, bốc có lặp lại). Mỗi epoch vẫn bốc đúng bằng số ảnh train, nên thời gian không đổi. Ví dụ ảnh có xe hiếm chiếm 10% tập train, `--oversample 3` nâng lên khoảng 25% mỗi epoch.
- Ảnh bốc lặp vẫn qua tăng cường dữ liệu ngẫu nhiên (cắt, lật), nên mỗi lần mạng thấy một bản hơi khác.

`model/train.py` – `plot` (dòng 56–75):

```python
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
```

`model/train.py` – `main` (dòng 78–176):

```python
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
```

`model/train.py` – khối chạy chính (dòng 179–180):

```python
if __name__ == "__main__":
    main()
```

- `F.cross_entropy(logits, y, ...)` nhận logit (N, 5, G, G) và nhãn (N, G, G): PyTorch tự hiểu đây là phân loại **từng ô**. `ignore_index` bỏ các ô xe quá nhỏ.
- `OneCycleLR` tăng tốc độ học trong 10% đầu rồi giảm dần, thường hội tụ nhanh và ổn định với mạng nhỏ.
- Mỗi epoch đánh giá F1 trên val bằng chính luật chấm cuối cùng (mỗi ô sáng là một xe, ghép trong 1 ô). Checkpoint được lưu theo F1 chứ không theo loss, vì loss thấp không đảm bảo đếm đúng.
- Checkpoint lưu kèm `arch`, `img`, `gray`, `sources`, nên các script sau tự biết dựng lại đúng mạng và dùng đúng dữ liệu.
- `--tag X` thêm hậu tố vào tên lượt chạy (ví dụ `F8_96g_os3`), để thử một tùy chọn mới mà không ghi đè checkpoint gốc. Các script sau chỉ cần `--run F8_96g_os3`.

---

## 12. `model/report.py`

**File này làm gì.** Ghi hoặc thay một mục `## <tiêu đề>` trong `model/results.md`, giống Class 1. Chạy lại cùng lượt thì mục cũ được thay chứ không nhân đôi.

<details><summary>Phần đầu <code>model/report.py</code>: docstring và import (dòng 1–3), bấm để xem</summary>

```python
"""Tiện ích nhỏ: ghi/thay một mục (section) trong model/results.md (giống Class 1)."""

import config
```

</details>

`model/report.py` – `update_section` (dòng 6–18):

```python
def update_section(title, body):
    """Thay nội dung mục '## <title>' trong results.md (thêm mới nếu chưa có)."""
    f = config.RESULTS_FILE
    text = f.read_text(encoding="utf-8") if f.exists() else "# Kết quả thí nghiệm – Class 2\n"
    head = f"## {title}\n"
    if head in text:
        start = text.index(head)
        nxt = text.find("\n## ", start + len(head))
        end = len(text) if nxt == -1 else nxt + 1
        text = text[:start] + head + "\n" + body.strip() + "\n\n" + text[end:]
    else:
        text = text.rstrip() + "\n\n" + head + "\n" + body.strip() + "\n"
    f.write_text(text.rstrip() + "\n", encoding="utf-8")
```

### `model/thi_nghiem.py`

**File này làm gì.** Chạy 4 lượt so sánh của Giai đoạn 1 (xám/màu, 96/128, F8/F16), rồi ghi một bảng gồm F1, số MAC, thời gian tính ước lượng và thời gian truyền SPI ước lượng. Đây là bảng dùng để quyết định ở cổng 21/12.

<details><summary>Phần đầu <code>model/thi_nghiem.py</code>: docstring và import (dòng 1–28), bấm để xem</summary>

```python
"""Chạy loạt thí nghiệm so sánh của Giai đoạn 1 và ghi một bảng tổng hợp vào model/results.md.

Bốn câu hỏi của lộ trình:
  1. Ảnh xám hay RGB?            F8_96g  so với F8_96c
  2. Ảnh 96 hay 128?             F8_96g  so với F8_128g
  3. Mạng rộng hơn có đáng không? F8_96g  so với F16_96g
  4. (Vùng quan sát: làm ở bước chuẩn bị dữ liệu và predict_image.py --roi, không nằm trong script này.)

Chạy:
    python model/thi_nghiem.py                       # cả 4 lượt, số epoch mặc định
    python model/thi_nghiem.py --epochs 30 --only F8_96g,F8_128g
    python model/thi_nghiem.py --skip-train          # chỉ chấm lại và ghi bảng từ checkpoint đã có
    python model/thi_nghiem.py --only F8_96g --oversample 3 --tag os3   # thử bốc lại xe hiếm, lưu F8_96g_os3
    python model/thi_nghiem.py --skip-train --only F8_96g --eval-sources visdrone_val,uvh26_val --tag uvh
                                                     # chấm nhiều lượt trên CÙNG một tập test để so sánh công bằng

Mỗi lượt gọi train.py rồi đánh giá trên tập test. Thời gian: vài chục phút đến vài giờ tùy lượng dữ liệu (CPU).
"""

import argparse
import subprocess
import sys

import config
import data
import evaluate
import net
import report
```

</details>

`model/thi_nghiem.py` – đoạn (dòng 30–36):

```python
VARIANTS = {                     # tên lượt -> (arch, img, gray)
    "F8_96g": ("F8", 96, True),
    "F8_96c": ("F8", 96, False),
    "F8_128g": ("F8", 128, True),
    "F16_96g": ("F16", 96, True),
}
SPI_MHZ = 5.0                    # giả định tốc độ SPI để ước lượng thời gian truyền (đo lại trên board)
```

`model/thi_nghiem.py` – `main` (dòng 39–97):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=config.EPOCHS)
    ap.add_argument("--sources", default=None)
    ap.add_argument("--only", default=None, help="chỉ chạy các lượt này, cách nhau dấu phẩy")
    ap.add_argument("--skip-train", action="store_true")
    ap.add_argument("--obj-weight", type=float, default=None, help="chuyển tiếp cho train.py")
    ap.add_argument("--balance", action="store_true", help="chuyển tiếp cho train.py")
    ap.add_argument("--oversample", type=float, default=None, help="chuyển tiếp cho train.py")
    ap.add_argument("--tag", default="", help="chuyển tiếp cho train.py; bảng dùng checkpoint <lượt>_<tag>")
    ap.add_argument("--eval-sources", default=None,
                    help="chấm trên tập test của các nguồn này (mặc định: các nguồn lúc huấn luyện của từng lượt)")
    a = ap.parse_args()
    runs = a.only.split(",") if a.only else list(VARIANTS)

    for run in runs:
        arch, img, gray = VARIANTS[run]
        if a.skip_train:
            continue
        # "-u": train.py in tiến độ từng epoch ngay, kể cả khi log được ghi ra file (nohup ... > x.log).
        cmd = [sys.executable, "-u", str(config.CLASS_ROOT / "model" / "train.py"), "--arch", arch,
               "--img", str(img), "--epochs", str(a.epochs)] + ([] if gray else ["--rgb"]) \
            + (["--sources", a.sources] if a.sources else []) \
            + (["--obj-weight", str(a.obj_weight)] if a.obj_weight else []) + (["--balance"] if a.balance else []) \
            + (["--oversample", str(a.oversample)] if a.oversample else []) + (["--tag", a.tag] if a.tag else [])
        print("\n$ " + " ".join(cmd[2:]), flush=True)
        subprocess.run(cmd, check=True)

    rows = []
    for name in runs:
        arch, img, gray = VARIANTS[name]
        run = f"{name}_{a.tag}" if a.tag else name
        if not (config.CKPT_DIR / f"{run}.pt").exists():
            print(f"(bỏ qua {run}: chưa có checkpoint)")
            continue
        model, ck = evaluate.load_model(run)
        ds = data.load_sources(a.eval_sources.split(",") if a.eval_sources else ck["sources"])
        res = evaluate.evaluate(ds, data.split(ds)["test"], evaluate.float_predictor(model), img, gray)
        f1 = evaluate.prf(*res["agg"]["all"][:, 1:].sum(1))[2]
        f1_view = {v: evaluate.prf(*res["agg"][v][:, 1:].sum(1))[2] for v in config.VIEW_VI}
        macs = sum(v for _, v in net.mac_per_layer(arch, img, gray))
        n_bytes = img * img * (1 if gray else 3)
        rows.append(f"| {run} | {img}×{img} {'xám' if gray else 'RGB'} | {net.deploy_params(arch, gray):,} | "
                    f"{macs / 1e6:.1f} | {macs / 32 / 20e6 * 1e3:.1f} | {n_bytes * 8 / SPI_MHZ / 1e3:.1f} | "
                    f"**{f1:.3f}** | {f1_view[0]:.3f} | {f1_view[1]:.3f} | {res['mae']:.2f} | "
                    f"{res['mae_total']:.2f} ({res['gt_mean']:.2f}) |")
        print(f"{run}: F1 test {f1:.3f}")
    if rows:
        body = ("> Ghi bởi `python model/thi_nghiem.py`. F1 trên tập test, mô hình float. Thời gian tính là cận "
                f"dưới lý thuyết (32 DSP, 20 MHz); thời gian SPI giả định {SPI_MHZ:g} MHz.\n\n"
                "| Lượt | Ảnh vào | Tham số | Triệu MAC | Tính (ms) | SPI (ms) | F1 | F1 trên cao | "
                "F1 ngang tầm mắt | MAE theo lớp | MAE tổng (TB xe/ảnh) |\n|" + "---|" * 11 + "\n"
                + "\n".join(rows))
        if a.eval_sources:
            body = f"> Chấm trên tập test của: {a.eval_sources}.\n" + body
        title = ("So sánh thí nghiệm Giai đoạn 1" + (f" ({a.tag})" if a.tag else "")
                 + (f" [test: {a.eval_sources}]" if a.eval_sources else ""))
        report.update_section(title, body)
        print(f"✓ Đã ghi bảng vào {config.RESULTS_FILE.relative_to(config.REPO_ROOT)}")
```

`model/thi_nghiem.py` – khối chạy chính (dòng 100–101):

```python
if __name__ == "__main__":
    main()
```

Mỗi lượt huấn luyện gọi `train.py` bằng `subprocess` (như chạy tay từng lệnh), nên log của từng lượt giống hệt khi chạy riêng. Lệnh con có thêm `-u` để tiến độ từng epoch hiện ngay cả khi log ghi ra file bằng `nohup`; thiếu `-u`, Python gom chữ lại và file log trống rất lâu (sự cố tối 08/12). `--oversample` và `--tag` được chuyển tiếp cho `train.py`; khi có `--tag`, bảng được ghi thành mục riêng `So sánh thí nghiệm Giai đoạn 1 (<tag>)`. `--eval-sources` chấm mọi lượt trên tập test của cùng một nhóm nguồn. Cần vậy vì mỗi lượt tự chấm trên tập test của chính các nguồn nó học; hai lượt học trên hai nhóm nguồn khác nhau thì hai tập test cũng khác nhau, so F1 trực tiếp sẽ không công bằng. Việc chia train/test theo CRC32 tên nhóm không phụ thuộc nguồn nào được nạp cùng, nên tập test của một nguồn luôn cố định. `--skip-train` chỉ chấm lại từ checkpoint có sẵn, tiện khi muốn đổi luật chấm hoặc thêm cột.

---

## 13. `model/quantize.py`

**File này làm gì.** Giống Class 1: gộp BN, hiệu chuẩn, chọn thang lũy thừa của 2, làm tròn về số nguyên, kiểm tra. Điểm khác: tầng cuối là head conv 1×1 thay cho Linear, và chất lượng đo bằng F1 thay cho accuracy.

<details><summary>Phần đầu <code>model/quantize.py</code>: docstring và import (dòng 1–31), bấm để xem</summary>

```python
"""Gộp BatchNorm và lượng tử hóa mạng đếm xe về số nguyên (cùng cách làm với Class 1).

Chạy:  python model/quantize.py --run F8_96g [--conv1-bits 16]

Các bước:
  1. Gộp BN vào trọng số/bias của conv đứng trước -> mạng chỉ còn Conv 3x3, ReLU, MaxPool, Conv 1x1.
  2. Hiệu chuẩn: chạy 1.000 ảnh train qua mạng float, đo phân vị 99,99% của activation từng tầng.
  3. Chọn số bit phần lẻ là LŨY THỪA CỦA 2 cho trọng số và activation từng tầng, nên phép đổi thang
     trong phần cứng chỉ là dịch phải (không cần bộ nhân).
  4. Làm tròn trọng số về int8 (conv1 có thể int16), bias về int32; tính shift từng tầng.
  5. Kiểm tra: F1 của bản số nguyên so với bản float, và so khớp từng bit giữa golden_int.py với một cách
     tính thứ hai bằng PyTorch.

Kết quả:
  model/export_<run>/qparams.npz    tham số số nguyên (golden_int.py, export.py đọc file này)
  model/export_<run>/qparams.json   bản dễ đọc
  model/results.md                  mục "Lượng tử hóa <run>"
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

`model/quantize.py` – đoạn (dòng 33):

```python
PERCENTILE = 99.99      # bỏ 0,01% giá trị lớn bất thường khi chọn thang activation
```

`model/quantize.py` – `fold_bn` (dòng 36–56):

```python
def fold_bn(model):
    """Trả về list tầng float64 sau khi gộp BN.
    BN lúc suy luận: y = gamma * (z - mean) / sqrt(var + eps) + beta. Đặt k = gamma / sqrt(var + eps):
        W' = k * W,   b' = k * (b - mean) + beta     (mỗi kênh ra một hệ số k)."""
    mods, layers, i, idx = list(model.features), [], 0, 1
    while i < len(mods):
        conv, bn = mods[i], mods[i + 1]
        w = conv.weight.detach().double().numpy()
        b = conv.bias.detach().double().numpy() if conv.bias is not None else np.zeros(w.shape[0])
        k = (bn.weight / torch.sqrt(bn.running_var + bn.eps)).detach().double().numpy()
        w = w * k[:, None, None, None]
        b = k * (b - bn.running_mean.detach().double().numpy()) + bn.bias.detach().double().numpy()
        i += 3                                          # conv, bn, relu
        pool = i < len(mods) and isinstance(mods[i], torch.nn.MaxPool2d)
        i += int(pool)
        layers.append({"name": f"conv{idx}", "type": "conv", "w": w, "b": b, "pool": pool})
        idx += 1
    h = model.head
    layers.append({"name": "head", "type": "head", "w": h.weight.detach().double().numpy()[:, :, 0, 0],
                   "b": h.bias.detach().double().numpy()})
    return layers
```

Gộp BN: W' = k·W, b' = k·(b − mean) + beta với k = gamma / sqrt(var + eps). Sau bước này mạng chỉ còn conv có bias, ReLU, pool và head. Trọng số head (5, C, 1, 1) được bỏ hai chiều 1×1, còn lại ma trận (5, C).

`model/quantize.py` – `float_forward` (dòng 59–69):

```python
def float_forward(layers, x):
    """Mạng đã gộp BN chạy bằng số thực. x: (N,C,S,S) float64 = pixel/256. Trả về logit (N,5,G,G)."""
    for L in layers:
        w, b = torch.from_numpy(L["w"]), torch.from_numpy(L["b"])
        if L["type"] == "conv":
            x = F.relu(F.conv2d(x, w, b, padding=1))
            if L["pool"]:
                x = F.max_pool2d(x, 2)
        else:
            x = torch.einsum("nchw,kc->nkhw", x, w) + b[None, :, None, None]
    return x
```

`model/quantize.py` – `calib_amax` (dòng 72–81):

```python
def calib_amax(layers, x):
    out = []
    with torch.no_grad():
        for L in layers:
            if L["type"] != "conv":
                break
            y = F.relu(F.conv2d(x, torch.from_numpy(L["w"]), torch.from_numpy(L["b"]), padding=1))
            out.append(float(np.percentile(y.numpy(), PERCENTILE)))
            x = F.max_pool2d(y, 2) if L["pool"] else y
    return out
```

`model/quantize.py` – `frac_bits_for` (dòng 84–86):

```python
def frac_bits_for(max_abs, q_max):
    """Số bit phần lẻ f lớn nhất sao cho max_abs * 2^f <= q_max."""
    return int(np.floor(np.log2(q_max / max(max_abs, 1e-12))))
```

`model/quantize.py` – `quantize` (dòng 89–108):

```python
def quantize(layers, calib_x, conv1_bits=8):
    a_maxes = calib_amax(layers, calib_x)
    q_layers, f_in = [], 8                              # ảnh vào: pixel/256 -> 8 bit phần lẻ
    for i, L in enumerate(layers):
        wbits = conv1_bits if i == 0 else 8
        w_max = 2 ** (wbits - 1) - 1
        fw = frac_bits_for(np.abs(L["w"]).max(), w_max)
        wq = np.clip(np.round(L["w"] * 2.0 ** fw), -w_max - 1, w_max).astype(np.int8 if wbits == 8 else np.int16)
        f_acc = f_in + fw
        bq = np.round(L["b"] * 2.0 ** f_acc).astype(np.int64)
        assert np.abs(bq).max() < 2 ** 31, f"bias tầng {L['name']} tràn int32"
        q = {"name": L["name"], "type": L["type"], "wbits": wbits, "f_in": f_in, "fw": fw, "f_acc": f_acc,
             "w": wq, "b": bq.astype(np.int32)}
        if L["type"] == "conv":
            f_out = frac_bits_for(a_maxes[i], 255)
            q.update(f_out=f_out, shift=f_acc - f_out, a_max=a_maxes[i], pool=bool(L["pool"]))
            assert q["shift"] > 0, f"shift tầng {L['name']} không dương"
            f_in = f_out
        q_layers.append(q)
    return q_layers
```

- `fw` lớn nhất sao cho trọng số lớn nhất × 2^fw vẫn ≤ 127 (int8) hoặc 32767 (int16).
- `f_out` lớn nhất sao cho activation lớn (phân vị 99,99%) × 2^f_out ≤ 255.
- `shift = f_acc − f_out` là số bit dịch phải ở phần cứng. Head không có `f_out` và `shift`, vì logit giữ nguyên int32 để so sánh.
- Ví dụ khi chạy thử trên dữ liệu giả: conv1 có fw = 3, f_out = 5, nên shift = 8 + 3 − 5 = 6.

`model/quantize.py` – `save_qparams` (dòng 111–120):

```python
def save_qparams(q_layers, meta_extra, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = {**meta_extra, "layers": [{k: v for k, v in q.items() if k not in ("w", "b")} for q in q_layers]}
    arrays = {}
    for i, q in enumerate(q_layers):
        arrays[f"w{i}"], arrays[f"b{i}"] = q["w"], q["b"]
        meta["layers"][i].update(w_shape=list(q["w"].shape), w_range=[int(q["w"].min()), int(q["w"].max())],
                                 b_range=[int(q["b"].min()), int(q["b"].max())])
    np.savez(out_dir / "qparams.npz", meta=json.dumps(meta), **arrays)
    (out_dir / "qparams.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
```

`meta` lưu thêm `img`, `gray`, `sources`, `classes`. Nhờ vậy `golden_int.py`, `export.py` và chương trình Pi chỉ cần file `qparams.npz`, không cần checkpoint PyTorch. Pi không cài PyTorch vẫn chạy được chế độ `golden`.

`model/quantize.py` – `torch_int_forward` (dòng 123–136):

```python
def torch_int_forward(q_layers, x_int):
    """Cách tính thứ hai, độc lập với golden_int.py: conv2d của PyTorch trên float64.
    Số nguyên nhỏ hơn 2^53 biểu diễn chính xác trong float64, nên kết quả phải trùng từng bit."""
    x = torch.from_numpy(x_int.astype(np.float64))
    for q in q_layers:
        w, b = torch.from_numpy(q["w"].astype(np.float64)), torch.from_numpy(q["b"].astype(np.float64))
        if q["type"] == "conv":
            s = q["shift"]
            x = torch.floor((F.conv2d(x, w, b, padding=1) + 2 ** (s - 1)) / 2 ** s).clamp(0, 255)
            if q["pool"]:
                x = F.max_pool2d(x, 2)
        else:
            x = torch.einsum("nchw,kc->nkhw", x, w) + b[None, :, None, None]
    return x.numpy().astype(np.int64)
```

Cách tính thứ hai, độc lập với `golden_int.py`: dùng `conv2d` của PyTorch trên float64. Mọi giá trị trung gian là số nguyên nhỏ hơn 2^53, nên float64 biểu diễn chính xác, và hai cách phải cho kết quả **trùng từng bit**. Nếu không trùng, một trong hai cách có lỗi (sai thứ tự chiều, sai làm tròn...), và phải sửa trước khi đưa cho RTL.

`model/quantize.py` – `main` (dòng 139–200):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="tên lượt chạy, ví dụ F8_96g")
    ap.add_argument("--conv1-bits", type=int, choices=[8, 16], default=8)
    ap.add_argument("--split", default="test", choices=["val", "test"], help="tập dùng để so F1")
    a = ap.parse_args()

    model, ck = evaluate.load_model(a.run)
    size, gray = ck["img"], ck["gray"]
    ds = data.load_sources(ck["sources"])
    parts = data.split(ds)
    idx = parts[a.split]
    to_x = lambda ids: torch.stack([data.to_tensor(data.plain(ds["images"][j], ds["objs"][j], size)[0], gray)
                                    for j in ids]).double()

    # 1) Gộp BN và kiểm tra
    layers = fold_bn(model)
    with torch.no_grad():
        x = to_x(idx[:64])
        diff = (model(x.float()).double() - float_forward(layers, x)).abs().max().item()
    print(f"[1] Gộp BN: sai khác logit lớn nhất {diff:.2e}")

    # 2–4) Hiệu chuẩn + lượng tử hóa
    rng = np.random.default_rng(config.SEED)
    calib = to_x(rng.choice(parts["train"], min(1000, len(parts["train"])), replace=False))
    q_layers = quantize(layers, calib, a.conv1_bits)
    meta = {"run": a.run, "arch": ck["arch"], "img": size, "gray": gray, "stride": config.STRIDE,
            "classes": config.CLASSES, "sources": ck["sources"],
            "input": f"pixel uint8, f=8 (x = pixel/256), {'ảnh xám Y=(77R+150G+29B)>>8' if gray else 'R,G,B'}"}
    out_dir = config.export_dir_for(a.run)
    save_qparams(q_layers, meta, out_dir)
    print("[2-4] Tham số từng tầng:")
    rows = []
    for q in q_layers:
        extra = (f"f_out {q['f_out']:2d} shift {q['shift']:2d}{' +pool' if q['pool'] else ''}"
                 if q["type"] == "conv" else "(logit int32)")
        print(f"   {q['name']:6s} int{q['wbits']:<2d} f_in {q['f_in']:2d} fw {q['fw']:2d} -> {extra}")
        rows.append(f"| {q['name']} | int{q['wbits']} | {q['f_in']} | {q['fw']} | "
                    f"{q.get('f_out', '–')} | {q.get('shift', '–')} | {'có' if q.get('pool') else 'không'} |")

    # 5) Kiểm tra: F1 float (đã gộp BN) và F1 số nguyên; so khớp từng bit
    ql = golden_int.load_qparams(out_dir / "qparams.npz")
    res_f = evaluate.evaluate(ds, idx, evaluate.float_predictor(model), size, gray)
    res_i = evaluate.evaluate(ds, idx, evaluate.int_predictor(ql), size, gray)
    f1_f = evaluate.prf(*res_f["agg"]["all"][:, 1:].sum(1))[2]
    f1_i = evaluate.prf(*res_i["agg"]["all"][:, 1:].sum(1))[2]
    imgs = np.stack([data.plain(ds["images"][j], ds["objs"][j], size)[0] for j in idx[:50]])
    g = golden_int.infer(imgs, ql, gray)
    t = torch_int_forward(q_layers, golden_int.to_nchw(imgs, gray))
    same = bool((g == t).all())
    same_maps = float(np.mean([(a_ == b_).all() for a_, b_ in zip(res_f["maps"], res_i["maps"])]))
    print(f"[5] F1 tập {a.split}: float {f1_f:.3f}  số nguyên {f1_i:.3f}  (chênh {f1_i - f1_f:+.3f})")
    print(f"    golden_int và PyTorch khớp từng bit trên 50 ảnh: {'CÓ' if same else 'KHÔNG'}")
    print(f"    tỉ lệ ảnh có lưới mã lớp float và số nguyên giống hệt: {same_maps:.1%}")

    body = (f"> Ghi bởi `python model/quantize.py --run {a.run} --conv1-bits {a.conv1_bits}`.\n\n"
            "| Tầng | Trọng số | f_in | fw | f_out | shift | Pool |\n|---|---|---|---|---|---|---|\n"
            + "\n".join(rows) +
            f"\n\nF1 tập {a.split}: float {f1_f:.3f}, số nguyên {f1_i:.3f} (chênh {f1_i - f1_f:+.3f}). "
            f"golden_int khớp từng bit với cách tính PyTorch: {'có' if same else 'KHÔNG'}.")
    report.update_section(f"Lượng tử hóa {a.run}", body)
    print(f"✓ Đã ghi {out_dir.relative_to(config.CLASS_ROOT).as_posix()}/qparams.npz và mục trong results.md")
```

`model/quantize.py` – khối chạy chính (dòng 203–204):

```python
if __name__ == "__main__":
    main()
```

Dòng "tỉ lệ ảnh có lưới mã lớp float và số nguyên giống hệt" thường dưới 100%: lượng tử hóa đổi vài ô sát ngưỡng. Con số quyết định là **F1 chênh bao nhiêu**. Khi chạy thử trên dữ liệu giả, F1 float và số nguyên bằng nhau dù chỉ khoảng 72% ảnh có lưới giống hệt.

---

## 14. `model/golden_int.py`

**File này làm gì.** Chạy mạng chỉ bằng số nguyên (nhân, cộng, dịch, so sánh). Đây là **đáp án chuẩn cho RTL**: RTL phải cho kết quả giống hệt từng bit.

<details><summary>Phần đầu <code>model/golden_int.py</code>: docstring và import (dòng 1–30), bấm để xem</summary>

```python
"""Mô hình tham chiếu chỉ dùng số nguyên (golden model) của mạng đếm xe.

Đây là "đáp án chuẩn" cho phần cứng: RTL phải cho ra KẾT QUẢ GIỐNG HỆT TỪNG BIT với file này.
Chỉ dùng NumPy và số nguyên (nhân, cộng, dịch bit, so sánh), không có số thực.

Quy ước số (fixed-point), giống Class 1:
    Số thực v được lưu bằng số nguyên q với  v ≈ q × 2^(-f)   (f = số bit phần lẻ)
    Ảnh vào:      q = pixel (uint8 0..255),        f = 8          (v = pixel/256)
    Trọng số:     int8 (riêng conv1 có thể int16), f = fw          (riêng mỗi tầng)
    Bias:         int32,                           f = f_in + fw  (cùng thang với tổng tích lũy)
    Activation:   uint8 (0..255) sau ReLU,         f = f_out      (riêng mỗi tầng)

Tầng conv 3x3 (padding 1 bằng số 0), với mỗi kênh ra o và vị trí (h, w):
    acc = Σ_{c, ky, kx} W[o, c, ky, kx] × x[c, h+ky-1, w+kx-1] + b[o]      (int32)
    y   = (acc + 2^(s-1)) >> s,   s = f_in + fw - f_out                    (chia 2^s, làm tròn)
    y   = min(max(y, 0), 255)                                              (ReLU + bão hòa 8 bit)
    rồi MaxPool 2x2 nếu tầng có pool (conv1..conv3), conv4 không pool.
Head conv 1x1:  logit[k, h, w] = Σ_c W[k, c] × x[c, h, w] + b[k]   (int32, không dịch, không ReLU)
Mã lớp của ô:   argmax_k logit[k, h, w]; bằng điểm thì lấy chỉ số NHỎ hơn.

Chạy:  python model/golden_int.py --run F8_96g     -> F1 số nguyên trên tập test + in khoảng giá trị từng tầng
(cần model/export_<run>/qparams.npz, tạo bởi: python model/quantize.py --run <run>)
"""

import argparse
import json

import numpy as np

import config
```

</details>

`model/golden_int.py` – `load_qparams` (dòng 33–38):

```python
def load_qparams(path):
    """Đọc tham số số nguyên. Trả về list các tầng (dict), trọng số và bias đổi sang int64."""
    d = np.load(path)
    meta = json.loads(str(d["meta"]))
    return [{**m, "w": d[f"w{i}"].astype(np.int64), "b": d[f"b{i}"].astype(np.int64)}
            for i, m in enumerate(meta["layers"])]
```

`model/golden_int.py` – `load_meta` (dòng 41–42):

```python
def load_meta(path):
    return json.loads(str(np.load(path)["meta"]))
```

`model/golden_int.py` – `requant_relu` (dòng 45–49):

```python
def requant_relu(acc, shift):
    """Dịch phải có làm tròn, rồi ReLU + bão hòa về 0..255."""
    if shift > 0:
        acc = (acc + (1 << (shift - 1))) >> shift       # >> của NumPy trên số âm là dịch số học (giữ dấu)
    return np.clip(acc, 0, 255)
```

Cộng `2^(s−1)` trước khi dịch phải là làm tròn đến số gần nhất. Ví dụ s = 6: acc = 95 → (95 + 32) >> 6 = 1, vì 95/64 ≈ 1,48 làm tròn thành 1. Trong RTL đây là một bộ cộng, một phép dịch dây, và so sánh để bão hòa.

`model/golden_int.py` – `conv3x3_int` (dòng 52–61):

```python
def conv3x3_int(x, w, b):
    """x: (N, C, H, W) int64, w: (O, C, 3, 3), b: (O,) -> acc (N, O, H, W) int64."""
    n, c, h, wd = x.shape
    xp = np.zeros((n, c, h + 2, wd + 2), dtype=np.int64)
    xp[:, :, 1:-1, 1:-1] = x
    acc = np.zeros((n, w.shape[0], h, wd), dtype=np.int64)
    for ky in range(3):
        for kx in range(3):
            acc += np.einsum("nchw,oc->nohw", xp[:, :, ky:ky + h, kx:kx + wd], w[:, :, ky, kx])
    return acc + b[None, :, None, None]
```

Thay vì 4 vòng lặp lồng nhau, hàm lặp qua 9 vị trí của bộ lọc. Mỗi vị trí nhân cả khối ảnh đã dịch với ma trận trọng số (`einsum`). Kết quả giống hệt phép tích chập từng điểm, chỉ nhanh hơn vì NumPy làm phần nặng.

`model/golden_int.py` – `maxpool2` (dòng 64–66):

```python
def maxpool2(x):
    n, c, h, w = x.shape
    return x.reshape(n, c, h // 2, 2, w // 2, 2).max(axis=(3, 5))
```

`model/golden_int.py` – `to_nchw` (dòng 69–77):

```python
def to_nchw(images, gray):
    """Ảnh uint8 (N,S,S) xám hoặc (N,S,S,3) màu -> (N,C,S,S) int64. Ảnh màu đưa vào mạng xám thì đổi sang xám."""
    x = np.asarray(images)
    if gray and x.ndim == 4:
        from preprocess import to_gray
        x = to_gray(x)
    if x.ndim == 3:
        return x.astype(np.int64)[:, None]
    return x.astype(np.int64).transpose(0, 3, 1, 2)
```

Ảnh màu đưa vào mạng xám thì đổi bằng đúng `preprocess.to_gray`, nên golden, mô hình float và Pi dùng cùng một ảnh xám.

`model/golden_int.py` – `infer` (dòng 80–92):

```python
def infer(images, layers, gray=True, keep=False):
    """Trả về logit int64 (N, 5, G, G) và (nếu keep=True) đầu ra từng tầng để làm vector kiểm thử cho RTL."""
    x = to_nchw(images, gray)
    trace = [("input", x)]
    for L in layers:
        if L["type"] == "conv":
            x = requant_relu(conv3x3_int(x, L["w"], L["b"]), L["shift"])
            if L["pool"]:
                x = maxpool2(x)
        else:                                           # head conv 1x1
            x = np.einsum("nchw,kc->nkhw", x, L["w"]) + L["b"][None, :, None, None]
        trace.append((L["name"], x))
    return (x, trace) if keep else x
```

`model/golden_int.py` – `class_maps` (dòng 95–99):

```python
def class_maps(images, layers, gray=True, batch=256):
    """Mã lớp từng ô (N, G, G): argmax theo kênh, bằng điểm lấy chỉ số nhỏ hơn."""
    images = np.asarray(images)
    return np.concatenate([np.argmax(infer(images[i:i + batch], layers, gray), axis=1)
                           for i in range(0, len(images), batch)])
```

`model/golden_int.py` – `main` (dòng 102–120):

```python
def main():
    import data
    import evaluate
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--split", default="test", choices=["train", "val", "test"])
    a = ap.parse_args()
    qfile = config.export_dir_for(a.run) / "qparams.npz"
    meta, layers = load_meta(qfile), load_qparams(qfile)
    ds = data.load_sources(meta["sources"])
    idx = data.split(ds)[a.split]
    res = evaluate.evaluate(ds, idx, evaluate.int_predictor(layers), meta["img"], meta["gray"])
    print(f"Golden model số nguyên {a.run} – tập {a.split}")
    print(evaluate.table(res))
    img, _ = data.plain(ds["images"][idx[0]], ds["objs"][idx[0]], meta["img"])
    _, trace = infer(img[None], layers, meta["gray"], keep=True)
    print("\nKhoảng giá trị từng tầng (ảnh test đầu tiên):")
    for name, t in trace:
        print(f"  {name:6s} shape {str(t.shape[1:]):15s} min {t.min():9d} max {t.max():9d}")
```

`model/golden_int.py` – khối chạy chính (dòng 123–124):

```python
if __name__ == "__main__":
    main()
```

Bảng "khoảng giá trị từng tầng" là thông tin cho người viết RTL. Activation luôn trong 0..255 (8 bit). Logit head có thể vài chục nghìn, vẫn vừa int32, nhưng thanh ghi so sánh của `head_argmax` phải đủ rộng.

---

## 15. `model/export.py`

**File này làm gì.** Ghi trọng số và vector kiểm thử ra file `.mem` (hex, bù 2) để Verilog đọc bằng `$readmemh`. Kèm `README.md` mô tả từng tầng.

<details><summary>Phần đầu <code>model/export.py</code>: docstring và import (dòng 1–31), bấm để xem</summary>

```python
"""Xuất tham số số nguyên và vector kiểm thử cho RTL (Verilog) của mạng đếm xe.

Chạy:  python model/export.py --run F8_96g [--n 20]

Định dạng .mem: mỗi dòng một số hệ 16 (hex), dạng bù 2, đọc bằng $readmemh trong Verilog.
    int8 / uint8 -> 2 chữ số hex   (ví dụ -3 -> "fd", 200 -> "c8")
    int16        -> 4 chữ số hex   (conv1 nếu lượng tử hóa int16)
    int32        -> 8 chữ số hex   (bias, logit của head)

Thứ tự phần tử (rất quan trọng khi viết RTL):
    trọng số conv 3x3   W[o][c][ky][kx]   (kênh ra, kênh vào, hàng, cột của bộ lọc)
    trọng số head 1x1   W[k][c]           (lớp, kênh vào)
    ảnh / feature map   X[c][h][w]        (kênh, hàng, cột); ảnh xám chỉ có c = 0
    lưới mã lớp         M[h][w]           (hàng, cột của lưới), mỗi ô 1 byte 0..4

Kết quả trong model/export_<run>/:
    weights/<tầng>_w.mem, weights/<tầng>_b.mem
    testvec/img<i>_input.mem, img<i>_conv1.mem … img<i>_conv4.mem, img<i>_head.mem, img<i>_classmap.mem
    testvec/labels.csv     số xe thật và số xe golden đếm được của từng ảnh kiểm thử
    README.md              mô tả các tầng, shift, kích thước, định dạng
"""

import argparse

import numpy as np

import config
import data
import golden_int
import labels
import postprocess
```

</details>

`model/export.py` – `to_hex` (dòng 34–36):

```python
def to_hex(arr, bits):
    mask, width = (1 << bits) - 1, bits // 4
    return [format(int(v) & mask, f"0{width}x") for v in np.asarray(arr).ravel()]
```

`int(v) & mask` lấy biểu diễn bù 2 của số âm. Ví dụ −3 với 8 bit: −3 & 0xFF = 253 = `fd`.

`model/export.py` – `write_mem` (dòng 39–40):

```python
def write_mem(path, arr, bits):
    path.write_text("\n".join(to_hex(arr, bits)) + "\n")
```

`model/export.py` – `main` (dòng 43–101):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--n", type=int, default=20, help="số ảnh test làm vector kiểm thử")
    a = ap.parse_args()
    out_dir = config.export_dir_for(a.run)
    qfile = out_dir / "qparams.npz"
    meta, layers = golden_int.load_meta(qfile), golden_int.load_qparams(qfile)
    size, gray = meta["img"], meta["gray"]
    wdir, tdir = out_dir / "weights", out_dir / "testvec"
    wdir.mkdir(parents=True, exist_ok=True)
    tdir.mkdir(parents=True, exist_ok=True)

    # 1) Trọng số và bias
    for L in layers:
        write_mem(wdir / f"{L['name']}_w.mem", L["w"], L["wbits"])
        write_mem(wdir / f"{L['name']}_b.mem", L["b"], 32)

    # 2) Vector kiểm thử: ảnh test (không tăng cường) qua golden model, giữ đầu ra từng tầng
    ds = data.load_sources(meta["sources"])
    idx = data.split(ds)["test"][:a.n]
    items = [data.plain(ds["images"][j], ds["objs"][j], size) for j in idx]
    imgs = np.stack([im for im, _ in items])
    logits, trace = golden_int.infer(imgs, layers, gray, keep=True)
    maps = np.argmax(logits, axis=1)
    csv = ["img,dataset_index,gt_car,gt_motorbike,gt_bus,gt_truck,pred_car,pred_motorbike,pred_bus,pred_truck"]
    for i in range(len(idx)):
        for name, t in trace:
            bits = 8 if name in ("input",) or name.startswith("conv") else 32
            write_mem(tdir / f"img{i:02d}_{name}.mem", t[i], bits)
        write_mem(tdir / f"img{i:02d}_classmap.mem", maps[i], 8)
        big, _ = labels.split_objects(items[i][1])                 # chỉ đếm xe đủ lớn (như khi đánh giá)
        gt = np.bincount(big[:, 4].astype(int), minlength=config.NUM_CLASSES)[1:]
        pc = postprocess.count(postprocess.detect(maps[i]), config.NUM_CLASSES)[1:]
        csv.append(f"{i},{idx[i]}," + ",".join(map(str, [*gt, *pc])))
    (tdir / "labels.csv").write_text("\n".join(csv) + "\n")

    # 3) README mô tả
    shapes = {name: list(t.shape[1:]) for name, t in trace}
    g = size // config.STRIDE
    lines = [f"# Tham số số nguyên cho RTL – {a.run}", "",
             "> Sinh tự động bởi `model/quantize.py` và `model/export.py` – không sửa tay.", "",
             f"- Ảnh vào: {size}×{size} {'xám' if gray else 'RGB'}, uint8, f = 8 ({meta['input']}).",
             f"- Lưới ra: {g}×{g} ô, mỗi ô 8×8 điểm ảnh; mã lớp 0..4 = {', '.join(config.CLASSES)}.",
             "- Mã lớp = argmax của 5 logit int32; bằng điểm thì lấy chỉ số nhỏ hơn.", "",
             "| Tầng | Loại | Trọng số | Kích thước trọng số | f_in | fw | f_out | shift | Pool | Đầu ra |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for L in layers:
        lines.append(f"| {L['name']} | {'conv 3×3 + ReLU' if L['type'] == 'conv' else 'conv 1×1 (logit)'} | "
                     f"int{L['wbits']} | {L['w_shape']} | {L['f_in']} | {L['fw']} | {L.get('f_out', '–')} | "
                     f"{L.get('shift', '–')} | {'có' if L.get('pool') else 'không'} | {shapes[L['name']]} |")
    lines += ["", "Công thức mỗi tầng conv: `y = clamp((acc + 2^(shift-1)) >> shift, 0, 255)`, rồi MaxPool 2×2 "
              "nếu cột Pool là \"có\". Head: `logit = Σ W·x + b` (int32).", "",
              f"Vector kiểm thử: {len(idx)} ảnh test trong `testvec/`; `labels.csv` ghi số xe thật và số xe "
              "golden đếm được (mỗi ô sáng là một xe, như mặc định của postprocess.py)."]
    (out_dir / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    n_w = sum(L["w"].size for L in layers)
    print(f"✓ Đã xuất {len(layers)} tầng ({n_w:,} trọng số) và {len(idx)} ảnh kiểm thử vào "
          f"{out_dir.relative_to(config.CLASS_ROOT).as_posix()}/")
```

`model/export.py` – khối chạy chính (dòng 104–105):

```python
if __name__ == "__main__":
    main()
```

- Với mỗi ảnh kiểm thử, file ghi đầu ra của **từng tầng** (input, conv1..conv4, head) và lưới mã lớp. Khi RTL sai, so từng tầng sẽ biết lỗi bắt đầu từ tầng nào.
- `labels.csv` ghi số xe thật (chỉ xe đủ lớn) và số xe golden đếm được. Đây là con số mà testbench cả mạng và chương trình Pi phải tái tạo được.

---

## 16. `model/predict_image.py`

**File này làm gì.** Chạy mô hình (float hoặc số nguyên) trên ảnh bất kỳ, xử lý **giống hệt Pi**, rồi vẽ chấm vị trí xe và dòng đếm. Dùng để xem mô hình làm gì trên ảnh camera thật và chọn vùng quan sát.

<details><summary>Phần đầu <code>model/predict_image.py</code>: docstring và import (dòng 1–20), bấm để xem</summary>

```python
"""Chạy mô hình trên ảnh thật (một file hoặc cả thư mục), vẽ chấm vị trí xe và số xe mỗi loại.

Chạy:
    python model/predict_image.py --run F8_96g anh.jpg            # mô hình float
    python model/predict_image.py --run F8_96g --int thu_muc/     # mô hình số nguyên (giống FPGA)
    python model/predict_image.py --run F8_96g --roi 200,0,720 anh.jpg   # chỉ xét vùng vuông x0,y0,cạnh

Ảnh được xử lý ĐÚNG như trên Pi (preprocess.prepare_input): cắt vùng quan sát vuông (mặc định ô vuông ở giữa),
thu về cạnh 96/128, đổi sang xám. Ảnh kết quả ghi vào model/out/<tên ảnh>_<run>.png (không commit).
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import config
import postprocess
import preprocess
```

</details>

`model/predict_image.py` – đoạn (dòng 22–23):

```python
EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
COLORS = {1: (255, 64, 64), 2: (255, 210, 0), 3: (0, 160, 255), 4: (60, 220, 90)}   # ô tô, xe máy, buýt, tải
```

`model/predict_image.py` – `draw` (dòng 26–40):

```python
def draw(frame, roi, dets, counts, img_size, label):
    """Vẽ lên khung gốc: khung vùng quan sát, chấm tại tâm mỗi xe, dòng đếm ở góc trên."""
    im = Image.fromarray(frame)
    d = ImageDraw.Draw(im)
    x0, y0, s = roi
    k = s / img_size * config.STRIDE                    # 1 ô lưới = k điểm ảnh của khung gốc
    d.rectangle([x0, y0, x0 + s - 1, y0 + s - 1], outline=(255, 255, 255), width=2)
    r = max(3, int(k * 0.35))
    for c, cx, cy in dets:
        px, py = x0 + cx * k, y0 + cy * k
        d.ellipse([px - r, py - r, px + r, py + r], fill=COLORS[int(c)], outline=(0, 0, 0))
    text = "  ".join(f"{config.CLASSES[c]}: {counts[c]}" for c in range(1, config.NUM_CLASSES))
    d.rectangle([0, 0, im.width, 18], fill=(0, 0, 0))
    d.text((4, 3), f"{label} | {text}", fill=(255, 255, 255))
    return im
```

Hệ số `k = s / img_size × STRIDE` đổi một ô lưới ra điểm ảnh của khung gốc. Ví dụ vùng quan sát 720 điểm ảnh, ảnh vào mạng 96: một ô = 720 / 96 × 8 = 60 điểm ảnh.

`model/predict_image.py` – `main` (dòng 43–82):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", help="file ảnh hoặc thư mục ảnh")
    ap.add_argument("--run", required=True)
    ap.add_argument("--int", action="store_true", help="dùng golden model số nguyên")
    ap.add_argument("--roi", default=None, help="vùng quan sát vuông 'x0,y0,cạnh' theo điểm ảnh khung gốc")
    ap.add_argument("--merge", action="store_true", help="gộp các ô cùng lớp kề nhau thành một xe")
    a = ap.parse_args()

    target = Path(a.path)
    files = sorted(p for p in target.rglob("*") if p.suffix.lower() in EXTS) if target.is_dir() else [target]
    roi = tuple(int(v) for v in a.roi.split(",")) if a.roi else None
    if a.int:
        import golden_int
        qfile = config.export_dir_for(a.run) / "qparams.npz"
        meta, layers = golden_int.load_meta(qfile), golden_int.load_qparams(qfile)
        size, gray = meta["img"], meta["gray"]
        predict = lambda x: golden_int.class_maps(x[None], layers, gray)[0]
    else:
        import torch
        import evaluate
        model, ck = evaluate.load_model(a.run)
        size, gray = ck["img"], ck["gray"]

        def predict(x):
            t = torch.from_numpy(np.ascontiguousarray(x[None] if x.ndim == 2 else x.transpose(2, 0, 1)))
            with torch.no_grad():
                return postprocess.argmax_map(model(t[None].float() / 256.0)[0].numpy())

    config.OUT_DIR.mkdir(parents=True, exist_ok=True)
    label = f"{a.run} ({'int' if a.int else 'float'})"
    for f in files:
        frame = np.asarray(Image.open(f).convert("RGB"))
        x, used_roi = preprocess.prepare_input(frame, size, gray, roi)
        dets = postprocess.detect(predict(x), a.merge)
        counts = postprocess.count(dets, config.NUM_CLASSES)
        out = config.OUT_DIR / f"{f.stem}_{a.run}{'_int' if a.int else ''}.png"
        draw(frame, used_roi, dets, counts, size, label).save(out)
        summary = ", ".join(f"{config.CLASS_VI[c]} {counts[c]}" for c in range(1, config.NUM_CLASSES))
        print(f"{f.name}: {summary}  -> {out.relative_to(config.CLASS_ROOT).as_posix()}")
```

`model/predict_image.py` – khối chạy chính (dòng 85–86):

```python
if __name__ == "__main__":
    main()
```

---

## 17. `pi/spi_link.py`

**File này làm gì.** Định nghĩa giao thức SPI giữa Pi (master) và FPGA (slave): 3 lệnh FRAME, STATUS, RESULT. Đây là **bản đề xuất**. Khi viết RTL `spi_slave`, hai bên phải theo đúng file này.

<details><summary>Phần đầu <code>pi/spi_link.py</code>: docstring và import (dòng 1–22), bấm để xem</summary>

```python
"""Giao thức SPI giữa Raspberry Pi 5 (master) và FPGA trên ZERO7 (slave) – BẢN ĐỀ XUẤT.

RTL spi_slave sẽ được viết theo đúng giao thức này; nếu đổi giao thức thì sửa cả hai bên.

Chân (SPI0 của Pi, theo bảng chân ZERO7): MOSI GPIO10 -> A6, MISO GPIO9 -> A7, SCLK GPIO11 -> A8, CE0 GPIO8 -> D9.
Chế độ SPI 0 (CPOL=0, CPHA=0), bit cao gửi trước. Mỗi lệnh là MỘT giao dịch (CE0 kéo xuống suốt giao dịch).

    Lệnh        Pi gửi                                   FPGA trả (trên MISO, cùng lúc)
    0x01 FRAME  0x01, rồi S*S byte ảnh xám theo hàng     (bỏ qua)
                (hàng 0 cột 0 trước); FPGA bắt đầu tính khi nhận đủ byte cuối
    0x02 STATUS 0x02, 0x00                               byte thứ 2: bit0 = 1 nếu đã tính xong khung
    0x03 RESULT 0x03, 0x00, rồi G*G + 4 byte 0x00         từ byte thứ 3: G*G mã lớp (0..4) theo hàng,
                                                         rồi 4 byte số chu kỳ clock đã tính (big-endian)

Lưu ý: driver spidev mặc định chỉ cho một giao dịch tối đa 4096 byte. Ảnh 96x96 là 9.216 byte, nên phải
tăng giới hạn: thêm "spidev.bufsiz=65536" vào cuối dòng trong /boot/firmware/cmdline.txt rồi khởi động lại
(xem docs/HUONG_DAN_MAY_BAN.md). Cần kiểm tra lại trên board thật.
"""

import time

import numpy as np
```

</details>

`pi/spi_link.py` – đoạn (dòng 24):

```python
CMD_FRAME, CMD_STATUS, CMD_RESULT = 0x01, 0x02, 0x03
```

`pi/spi_link.py` – `pack_frame` (dòng 27–29):

```python
def pack_frame(img_gray):
    """Ảnh xám uint8 (S, S) -> bytes của lệnh FRAME."""
    return bytes([CMD_FRAME]) + np.ascontiguousarray(img_gray, dtype=np.uint8).tobytes()
```

`pi/spi_link.py` – `parse_result` (dòng 32–37):

```python
def parse_result(raw, grid):
    """Bytes trả về của lệnh RESULT -> (lưới mã lớp (G, G), số chu kỳ)."""
    body = bytes(raw[2:])
    cmap = np.frombuffer(body[:grid * grid], dtype=np.uint8).reshape(grid, grid).astype(np.int64)
    cycles = int.from_bytes(body[grid * grid:grid * grid + 4], "big")
    return cmap, cycles
```

`pi/spi_link.py` – `SpiLink` (dòng 40–62):

```python
class SpiLink:
    """Gửi ảnh và đọc kết quả qua /dev/spidev0.0."""

    def __init__(self, grid, speed_hz=5_000_000, bus=0, device=0, timeout_s=0.5):
        import spidev                                   # chỉ có trên Pi: sudo apt install python3-spidev
        self.spi = spidev.SpiDev()
        self.spi.open(bus, device)
        self.spi.mode = 0
        self.spi.max_speed_hz = speed_hz
        self.grid, self.timeout_s = grid, timeout_s

    def infer(self, img_gray):
        """Gửi một khung, chờ FPGA tính xong, đọc lưới mã lớp. Trả về (lưới, số chu kỳ FPGA)."""
        self.spi.writebytes2(pack_frame(img_gray))
        t0 = time.perf_counter()
        while not (self.spi.xfer2([CMD_STATUS, 0])[1] & 1):
            if time.perf_counter() - t0 > self.timeout_s:
                raise TimeoutError("FPGA không báo xong – kiểm tra bitstream, dây nối và jumper JP9/JP11")
        raw = self.spi.xfer2([CMD_RESULT, 0] + [0] * (self.grid * self.grid + 4))
        return parse_result(raw, self.grid)

    def close(self):
        self.spi.close()
```

- Giao thức tách FRAME và RESULT thay vì gửi rồi đọc ngay. FPGA cần vài ms để tính, và Pi hỏi trạng thái (STATUS) đến khi xong, nên không cần thêm dây báo hiệu.
- RESULT trả thêm số chu kỳ clock FPGA đã dùng. Pi đổi ra ms (chia 20.000 với clock 20 MHz) để in thời gian tính thật trên màn hình demo, đúng yêu cầu "trình bày tốc độ trả kết quả" của đề thi.
- `import spidev` đặt trong hàm khởi tạo, nên file vẫn import được trên laptop (để chạy thử `pack_frame`, `parse_result`).

---

## 18. `pi/vehicle_counter.py`

**File này làm gì.** Chương trình chạy trên Pi: lấy khung hình (camera, video hoặc thư mục ảnh), tiền xử lý, suy luận (fake, golden hoặc SPI), gộp ô, đếm, vẽ, và đo thời gian từng khâu.

<details><summary>Phần đầu <code>pi/vehicle_counter.py</code>: docstring và import (dòng 1–26), bấm để xem</summary>

```python
"""Chương trình chạy trên Raspberry Pi 5: lấy khung hình -> tiền xử lý -> suy luận -> đổi ô ra xe, đếm -> hiển thị.

Ba chế độ suy luận (--backend), để phần mềm Pi làm được TRƯỚC khi có RTL:
    fake    lưới ngẫu nhiên vài xe: chỉ để thử camera, hiển thị, đo thời gian
    golden  chạy golden_int.py trên CPU của Pi: kết quả giống hệt FPGA sẽ cho, nhưng chậm hơn
    spi     gửi ảnh sang FPGA qua SPI (spi_link.py) – dùng khi đã nạp bitstream

Nguồn khung hình (--source):
    camera              Camera Module của Pi (thư viện picamera2)
    duong/dan/video.mp4 file video
    duong/dan/thu_muc   thư mục ảnh (đọc lần lượt; dùng làm phương án dự phòng khi demo)

Ví dụ (chạy trong thư mục class2_vehicle/):
    python pi/vehicle_counter.py --source camera --backend fake --show
    python pi/vehicle_counter.py --source ~/anh_test --backend golden --run F8_96g --save pi/captures
    python pi/vehicle_counter.py --source camera --backend spi --run F8_96g --show --spi-mhz 8

Trên máy tính cũng chạy được với --source thư mục ảnh/video và --backend fake/golden để thử trước.
"""

import argparse
import sys
import time
from pathlib import Path

import numpy as np
```

</details>

`pi/vehicle_counter.py` – đoạn (dòng 27–33):

```python

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "model"))
import config  # noqa: E402
import postprocess  # noqa: E402
import preprocess  # noqa: E402

COLORS_BGR = {1: (64, 64, 255), 2: (0, 210, 255), 3: (255, 160, 0), 4: (90, 220, 60)}
```

Thêm thư mục `../model` vào đường dẫn tìm module, để Pi dùng chung `config`, `preprocess`, `postprocess` (và `golden_int` khi cần) với phần huấn luyện, không phải chép file.

`pi/vehicle_counter.py` – `frames` (dòng 37–61):

```python
def frames(source, size=(640, 480)):
    if source == "camera":
        from picamera2 import Picamera2                 # sudo apt install python3-picamera2
        cam = Picamera2()
        cam.configure(cam.create_preview_configuration(main={"format": "RGB888", "size": size}))
        cam.start()
        try:
            while True:
                yield cam.capture_array()[..., ::-1]    # "RGB888" của picamera2 xếp byte theo B,G,R
        finally:
            cam.stop()
    p = Path(source).expanduser()
    if p.is_dir():
        from PIL import Image
        files = sorted(f for f in p.rglob("*") if f.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp"})
        for f in files:
            yield np.asarray(Image.open(f).convert("RGB"))
        return
    import cv2
    cap = cv2.VideoCapture(str(p))
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        yield bgr[..., ::-1]
```

- Hàm sinh (generator) trả từng khung RGB, bất kể nguồn. Phần còn lại của chương trình không cần biết khung đến từ camera, video hay thư mục ảnh.
- Định dạng "RGB888" của picamera2 thực ra xếp byte theo thứ tự B, G, R, nên phải đảo `[..., ::-1]`. OpenCV cũng đọc video theo BGR.

`pi/vehicle_counter.py` – `make_backend` (dòng 65–82):

```python
def make_backend(name, run, grid, spi_mhz):
    if name == "fake":
        rng = np.random.default_rng(0)

        def fake(_):
            cmap = np.zeros((grid, grid), dtype=np.int64)
            for _ in range(rng.integers(2, 8)):
                cmap[rng.integers(grid), rng.integers(grid)] = rng.integers(1, config.NUM_CLASSES)
            return cmap, None
        return fake
    if name == "golden":
        import golden_int
        qfile = config.export_dir_for(run) / "qparams.npz"
        layers, gray = golden_int.load_qparams(qfile), golden_int.load_meta(qfile)["gray"]
        return lambda x: (golden_int.class_maps(x[None], layers, gray)[0], None)
    from spi_link import SpiLink
    link = SpiLink(grid, speed_hz=int(spi_mhz * 1e6))
    return link.infer
```

Ba chế độ có cùng giao diện: nhận ảnh vào mạng, trả (lưới, số chu kỳ). Nhờ vậy:
- `fake` thử camera và màn hình từ tuần đầu.
- `golden` cho kết quả giống hệt FPGA trước khi có RTL.
- `spi` thay vào khi đã có bitstream, phần còn lại không đổi một dòng.

`pi/vehicle_counter.py` – `draw` (dòng 85–98):

```python
def draw(frame_rgb, roi, dets, counts, img_size, info):
    """Vẽ bằng OpenCV lên khung (BGR) để hiển thị/ghi file."""
    import cv2
    img = np.ascontiguousarray(frame_rgb[..., ::-1])
    x0, y0, s = roi
    k = s / img_size * config.STRIDE
    cv2.rectangle(img, (x0, y0), (x0 + s - 1, y0 + s - 1), (255, 255, 255), 2)
    for c, cx, cy in dets:
        cv2.circle(img, (int(x0 + cx * k), int(y0 + cy * k)), max(4, int(k * 0.35)), COLORS_BGR[int(c)], -1)
    text = "  ".join(f"{config.CLASSES[c]} {counts[c]}" for c in range(1, config.NUM_CLASSES))
    cv2.rectangle(img, (0, 0), (img.shape[1], 40), (0, 0, 0), -1)
    cv2.putText(img, text, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    cv2.putText(img, info, (6, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
    return img
```

`pi/vehicle_counter.py` – `main` (dòng 101–166):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="camera")
    ap.add_argument("--backend", default="fake", choices=["fake", "golden", "spi"])
    ap.add_argument("--run", default="F8_96g", help="lượt chạy có qparams (golden) và kích thước ảnh")
    ap.add_argument("--img", type=int, default=None, help="cạnh ảnh vào mạng (mặc định lấy từ qparams, không có thì 96)")
    ap.add_argument("--roi", default=None, help="vùng quan sát vuông 'x0,y0,cạnh' (mặc định ô vuông giữa khung)")
    ap.add_argument("--show", action="store_true", help="mở cửa sổ hiển thị (cần màn hình)")
    ap.add_argument("--save", default=None, help="thư mục ghi ảnh kết quả")
    ap.add_argument("--frames", type=int, default=0, help="dừng sau N khung (0 = không giới hạn)")
    ap.add_argument("--spi-mhz", type=float, default=5.0)
    ap.add_argument("--merge", action="store_true", help="gộp các ô cùng lớp kề nhau thành một xe")
    a = ap.parse_args()

    size, gray = a.img, True
    qfile = config.export_dir_for(a.run) / "qparams.npz"
    if qfile.exists():
        import golden_int
        meta = golden_int.load_meta(qfile)
        size, gray = size or meta["img"], meta["gray"]
    size = size or config.IMG_SIZE
    if a.backend == "spi" and not gray:
        raise SystemExit("Giao thức SPI hiện chỉ gửi ảnh xám: dùng lượt chạy ảnh xám (tên kết thúc bằng g).")
    grid = size // config.STRIDE
    infer = make_backend(a.backend, a.run, grid, a.spi_mhz)
    roi = tuple(int(v) for v in a.roi.split(",")) if a.roi else None
    save_dir = Path(a.save) if a.save else None
    if save_dir:
        save_dir.mkdir(parents=True, exist_ok=True)

    times, n = {"pre": [], "infer": [], "post": [], "draw": []}, 0
    t_start = time.perf_counter()
    for frame in frames(a.source):
        t0 = time.perf_counter()
        x, used_roi = preprocess.prepare_input(frame, size, gray, roi)
        t1 = time.perf_counter()
        cmap, cycles = infer(x)
        t2 = time.perf_counter()
        dets = postprocess.detect(cmap, a.merge)
        counts = postprocess.count(dets, config.NUM_CLASSES)
        t3 = time.perf_counter()
        fpga = f", FPGA {cycles / 20e3:.1f} ms" if cycles else ""
        info = f"{a.backend}: suy luan {1e3 * (t2 - t1):.1f} ms{fpga}"
        if a.show or save_dir:
            out = draw(frame, used_roi, dets, counts, size, info)
            if save_dir:
                import cv2
                cv2.imwrite(str(save_dir / f"frame{n:05d}.png"), out)
            if a.show:
                import cv2
                cv2.imshow("Dem xe - ZERO7", out)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
        t4 = time.perf_counter()
        for key, dt in zip(times, (t1 - t0, t2 - t1, t3 - t2, t4 - t3)):
            times[key].append(dt * 1e3)
        n += 1
        if n % 30 == 0 or a.frames:
            print(f"khung {n}: " + ", ".join(f"{config.CLASS_VI[c]} {counts[c]}" for c in range(1, 5)))
        if a.frames and n >= a.frames:
            break
    total = time.perf_counter() - t_start
    if n:
        print(f"\n{n} khung trong {total:.1f} s -> {n / total:.1f} khung/giây")
        for key, v in times.items():
            print(f"  {key:5s} trung bình {np.mean(v):6.1f} ms")
```

`pi/vehicle_counter.py` – khối chạy chính (dòng 169–170):

```python
if __name__ == "__main__":
    main()
```

Bảng thời gian cuối chương trình (`pre`, `infer`, `post`, `draw`) là số liệu cho mục "Đo đạc trên board" của báo cáo. Với `--backend spi`, `infer` gồm thời gian truyền SPI cộng thời gian FPGA tính; số chu kỳ FPGA tách riêng phần tính.

---

## 19. `model/extract_frames.py`

**File này làm gì.** Lấy khung hình từ video (tự quay hoặc tải trên mạng) để gán nhãn. Dùng OpenCV có sẵn, không cần cài ffmpeg.

<details><summary>Phần đầu <code>model/extract_frames.py</code>: docstring và import (dòng 1–21), bấm để xem</summary>

```python
"""Trích khung hình từ video (tự quay hoặc tải trên mạng) để gán nhãn tâm xe.

Chạy (trong class2_vehicle/):
    python model/extract_frames.py ~/video/cau01.mp4 --out ../data/class2/video_frames/cau01
    python model/extract_frames.py cau01.mp4 --out ... --every 2 --start 30 --end 150
    python model/extract_frames.py cau01.mp4 --out ... --roi 600,200,720 --size 512

  --every S      lấy 1 khung mỗi S giây (mặc định 1). Khung liên tiếp gần giống nhau, lấy dày không có thêm thông tin.
  --start/--end  chỉ lấy trong khoảng giây này. Đoạn để CHIẾU LÚC DEMO thì không trích, giữ nguyên để mạng chưa từng thấy.
  --roi x0,y0,c  cắt sẵn vùng quan sát vuông (điểm ảnh của khung gốc), giống vùng Pi sẽ cắt lúc demo.
  --size N       thu ảnh đã cắt về N x N (mặc định giữ nguyên), cho nhẹ ổ đĩa và dễ gán nhãn.

Tên file: <prefix>_<số khung>.jpg, prefix mặc định là tên video. prepare_boxes.py gom nhóm theo phần tên trước số
khung, nên mọi khung của cùng một video rơi vào cùng train hoặc cùng test (không rò rỉ).
Không cần ffmpeg: dùng OpenCV có sẵn trong requirements.txt.
"""

import argparse
from pathlib import Path

import cv2
```

</details>

`model/extract_frames.py` – `main` (dòng 24–63):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--out", required=True, help="thư mục ghi ảnh")
    ap.add_argument("--every", type=float, default=1.0, help="số giây giữa hai khung lấy ra")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--roi", default=None, help="vùng vuông 'x0,y0,cạnh' theo điểm ảnh khung gốc")
    ap.add_argument("--size", type=int, default=None, help="thu ảnh về size x size")
    ap.add_argument("--prefix", default=None, help="tiền tố tên file (mặc định: tên video)")
    a = ap.parse_args()

    src = Path(a.video).expanduser()
    cap = cv2.VideoCapture(str(src))
    if not cap.isOpened():
        raise SystemExit(f"Không mở được video {src}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    out = Path(a.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    prefix = a.prefix or src.stem
    roi = tuple(int(v) for v in a.roi.split(",")) if a.roi else None
    step = max(1, int(round(a.every * fps)))
    first = int(a.start * fps)
    last = int(a.end * fps) if a.end else total
    n, shape = 0, (0, 0)
    for idx in range(first, last, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, frame = cap.read()
        if not ok:
            break
        if roi:
            x0, y0, s = roi
            frame = frame[y0:y0 + s, x0:x0 + s]
        if a.size:
            frame = cv2.resize(frame, (a.size, a.size), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(out / f"{prefix}_{idx:06d}.jpg"), frame, [cv2.IMWRITE_JPEG_QUALITY, 92])
        n, shape = n + 1, frame.shape[:2]
    h, w = shape
    print(f"✓ {src.name}: {total / fps:.0f} giây, {fps:.0f} khung/giây -> {n} ảnh {w}x{h} trong {out}")
```

`model/extract_frames.py` – khối chạy chính (dòng 66–67):

```python
if __name__ == "__main__":
    main()
```

- `step = every × fps`: với video 30 khung/giây và `--every 2`, cứ 60 khung lấy 1. Khung liên tiếp gần như giống nhau, lấy dày chỉ tốn công gán nhãn mà không có thêm thông tin.
- `cap.set(CAP_PROP_POS_FRAMES, idx)` nhảy thẳng tới khung cần lấy thay vì đọc tuần tự.
- `--start/--end` để chừa ra đoạn dành cho demo: đoạn đó không được trích, nên mạng chưa từng thấy.
- Tên file là `<tên video>_<số khung>`. `prepare_boxes.py` gom nhóm bằng cách bỏ số khung ở cuối, nên mọi khung của một video chung một nhóm và không rò rỉ giữa train và test.

## 20. `model/label_points.py`

**File này làm gì.** Công cụ gán nhãn tâm xe có cửa sổ đồ họa: mỗi xe một cú bấm chuột, chọn loại bằng phím số, lưu CSV đúng định dạng `prepare_boxes.py --format csv` đọc được.

<details><summary>Phần đầu <code>model/label_points.py</code>: docstring và import (dòng 1–31), bấm để xem</summary>

```python
"""Công cụ gán nhãn TÂM XE: mở từng ảnh, bấm chuột vào giữa mỗi xe, chọn loại xe bằng phím số.

Mạng FOMO chỉ cần biết tâm xe nằm ở đâu, nên mỗi xe chỉ cần MỘT cú bấm (nhanh hơn nhiều so với vẽ hộp bao).
Kết quả là file CSV "image,x,y,class,w,h" (w, h để trống nếu bấm tay) đọc thẳng được bằng:
    python model/prepare_boxes.py --format csv --images <thư mục ảnh> --csv <file csv> --view top --name <tên>

Chạy (trong class2_vehicle/, cần cửa sổ đồ họa: WSL trên Windows 11 có sẵn WSLg):
    python model/label_points.py ../data/class2/video_frames/cau01
    python model/label_points.py <thư mục ảnh> --csv <file csv> --zoom 1.5

Phím:
    1 ô tô   2 xe máy   3 xe buýt   4 xe tải        (chọn loại cho các cú bấm tiếp theo)
    chuột trái   thêm một xe tại vị trí bấm
    chuột phải   xóa xe gần vị trí bấm nhất
    Shift + chuột trái (hoặc chuột giữa)   đổi xe gần nhất sang loại đang chọn (sửa nhãn sơ bộ sai loại)
    x            xóa chấm gần CON TRỎ CHUỘT nhất (dùng khi chuột phải không xóa được)
    c            đổi chấm gần con trỏ chuột nhất sang loại đang chọn (dùng khi Shift + chuột trái không được)
    z            hoàn tác cú bấm cuối của ảnh này
    n / Space    xong ảnh này (đánh dấu ĐÃ XEM), sang ảnh tiếp theo
    p            ảnh trước              s   lưu ngay               q / Esc   lưu và thoát
File CSV được lưu mỗi khi chuyển ảnh. Danh sách ảnh đã xem lưu riêng trong <tên csv>_da_xem.txt; mở lại công cụ thì
tiếp tục từ ảnh đầu tiên CHƯA XEM. prepare_boxes.py chỉ dùng ảnh đã xem, nên nhãn sơ bộ của prelabel.py chưa sửa
sẽ không lọt vào dữ liệu.
Ảnh không có xe nào: cứ bấm n để qua (ảnh đó không có dòng nào trong CSV và không được dùng).
"""

import argparse
import csv
from pathlib import Path

import cv2
```

</details>

`model/label_points.py` – đoạn (dòng 31–36):

```python
import cv2

CLASSES = {1: "car", 2: "motorbike", 3: "bus", 4: "truck"}
NAMES_VI = {1: "o to", 2: "xe may", 3: "xe buyt", 4: "xe tai"}       # OpenCV không vẽ được dấu tiếng Việt
COLORS = {1: (64, 64, 255), 2: (0, 210, 255), 3: (255, 160, 0), 4: (90, 220, 60)}   # BGR
EXTS = {".jpg", ".jpeg", ".png", ".bmp"}
```

`model/label_points.py` – `load_csv` (dòng 39–49):

```python
def load_csv(path):
    """{tên ảnh: [(x, y, mã lớp 1..4, w, h), ...]}; w, h là None khi điểm được bấm tay."""
    pts = {}
    if path.exists():
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                k = next(k for k, v in CLASSES.items() if v == r["class"])
                w, h = r.get("w") or None, r.get("h") or None
                pts.setdefault(r["image"], []).append((float(r["x"]), float(r["y"]), k,
                                                       float(w) if w else None, float(h) if h else None))
    return pts
```

`model/label_points.py` – `save_csv` (dòng 52–59):

```python
def save_csv(path, pts):
    with open(path, "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["image", "x", "y", "class", "w", "h"])
        for name in sorted(pts):
            for x, y, k, w, h in pts[name]:
                wr.writerow([name, f"{x:.1f}", f"{y:.1f}", CLASSES[k],
                             f"{w:.1f}" if w else "", f"{h:.1f}" if h else ""])
```

`model/label_points.py` – `reviewed_path` (dòng 62–65):

```python
def reviewed_path(csv_path):
    """File ghi danh sách ảnh người đã xem xong, nằm cạnh file CSV: tam_xe.csv -> tam_xe_da_xem.txt."""
    csv_path = Path(csv_path)
    return csv_path.with_name(csv_path.stem + "_da_xem.txt")
```

`model/label_points.py` – `load_reviewed` (dòng 68–70):

```python
def load_reviewed(csv_path):
    p = reviewed_path(csv_path)
    return set(p.read_text(encoding="utf-8").split()) if p.exists() else set()
```

`model/label_points.py` – `save_reviewed` (dòng 73–74):

```python
def save_reviewed(csv_path, names):
    reviewed_path(csv_path).write_text("".join(f"{n}\n" for n in sorted(names)), encoding="utf-8")
```

`model/label_points.py` – `nearest` (dòng 77–79):

```python
def nearest(points, ox, oy):
    d = [(px - ox) ** 2 + (py - oy) ** 2 for px, py, *_ in points]
    return d.index(min(d))
```

`model/label_points.py` – `main` (dòng 82–172):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("images", help="thư mục ảnh")
    ap.add_argument("--csv", default=None, help="file nhãn (mặc định <thư mục ảnh>/tam_xe.csv)")
    ap.add_argument("--zoom", type=float, default=1.0, help="phóng to ảnh khi hiển thị")
    a = ap.parse_args()

    folder = Path(a.images).expanduser()
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in EXTS)
    if not files:
        raise SystemExit(f"Không có ảnh trong {folder}")
    out = Path(a.csv).expanduser() if a.csv else folder / "tam_xe.csv"
    pts = load_csv(out)
    seen = load_reviewed(out)
    i = next((j for j, p in enumerate(files) if p.name not in seen), len(files) - 1)
    state = {"cls": 1}
    win = "Gan nhan tam xe"
    try:
        # WINDOW_GUI_NORMAL: bỏ thanh công cụ và menu chuột phải của bản OpenCV dùng Qt, để chuột phải xóa được chấm
        cv2.namedWindow(win, cv2.WINDOW_NORMAL | getattr(cv2, "WINDOW_GUI_NORMAL", 0))
    except cv2.error:
        raise SystemExit("OpenCV đang là bản không có cửa sổ (opencv-python-headless). Cài bản có cửa sổ:\n"
                         "  pip uninstall -y opencv-python-headless\n"
                         "  pip install --force-reinstall --no-deps opencv-python")

    def on_mouse(event, x, y, flags, param):
        name = files[i].name
        ox, oy = x / a.zoom, y / a.zoom                     # đổi về tọa độ ảnh gốc
        state["mouse"] = (ox, oy)                          # nhớ vị trí con trỏ cho phím x, c
        change = event == cv2.EVENT_MBUTTONDOWN or (event == cv2.EVENT_LBUTTONDOWN and flags & cv2.EVENT_FLAG_SHIFTKEY)
        if change and pts.get(name):
            j = nearest(pts[name], ox, oy)
            px, py, _, w, h = pts[name][j]
            pts[name][j] = (px, py, state["cls"], w, h)
        elif event == cv2.EVENT_LBUTTONDOWN:
            pts.setdefault(name, []).append((ox, oy, state["cls"], None, None))
        elif event == cv2.EVENT_RBUTTONDOWN and pts.get(name):
            pts[name].pop(nearest(pts[name], ox, oy))

    cv2.setMouseCallback(win, on_mouse)
    while True:
        img = cv2.imread(str(files[i]))
        if a.zoom != 1.0:
            img = cv2.resize(img, None, fx=a.zoom, fy=a.zoom, interpolation=cv2.INTER_LINEAR)
        for x, y, k, *_ in pts.get(files[i].name, []):
            cv2.circle(img, (int(x * a.zoom), int(y * a.zoom)), 5, COLORS[k], -1)
            cv2.circle(img, (int(x * a.zoom), int(y * a.zoom)), 6, (0, 0, 0), 1)
        n = len(pts.get(files[i].name, []))
        tt = "DA XEM" if files[i].name in seen else "CHUA XEM"
        info = (f"[{i + 1}/{len(files)}] {files[i].name} {tt}  xe: {n}  dang chon: {state['cls']} "
                f"{NAMES_VI[state['cls']]}   1-4 loai, x xoa, c doi loai (cham gan chuot), n xong, p lui, z hoan tac, q thoat")
        cv2.rectangle(img, (0, 0), (img.shape[1], 22), (0, 0, 0), -1)
        cv2.putText(img, info, (5, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, COLORS[state["cls"]], 1)
        cv2.imshow(win, img)
        key = cv2.waitKey(30) & 0xFF
        if key in (ord("1"), ord("2"), ord("3"), ord("4")):
            state["cls"] = key - ord("0")
        elif key in (ord("x"), ord("c")) and pts.get(files[i].name) and "mouse" in state:
            j = nearest(pts[files[i].name], *state["mouse"])
            if key == ord("x"):
                pts[files[i].name].pop(j)
            else:
                px, py, _, w, h = pts[files[i].name][j]
                pts[files[i].name][j] = (px, py, state["cls"], w, h)
        elif key == ord("z") and pts.get(files[i].name):
            pts[files[i].name].pop()
        elif key in (ord("n"), ord(" ")):
            seen.add(files[i].name)
            save_csv(out, pts)
            save_reviewed(out, seen)
            i = min(i + 1, len(files) - 1)
        elif key == ord("p"):
            save_csv(out, pts)
            i = max(i - 1, 0)
        elif key == ord("s"):
            save_csv(out, pts)
            save_reviewed(out, seen)
        elif key in (ord("q"), 27):
            break
        try:                                    # bấm nút X đóng cửa sổ: OpenCV bản Qt báo lỗi thay vì trả về 0
            closed = cv2.getWindowProperty(win, cv2.WND_PROP_VISIBLE) < 1
        except cv2.error:
            closed = True
        if closed:
            break
    save_csv(out, pts)
    save_reviewed(out, seen)
    cv2.destroyAllWindows()
    done = [n for n in pts if n in seen]
    total = sum(len(pts[n]) for n in done)
    print(f"✓ Đã lưu {out}: đã xem {len(seen)}/{len(files)} ảnh; {len(done)} ảnh đã xem có xe, tổng {total} xe")
```

`model/label_points.py` – khối chạy chính (dòng 175–176):

```python
if __name__ == "__main__":
    main()
```

- `on_mouse` là hàm OpenCV gọi mỗi khi có sự kiện chuột. Tọa độ trên cửa sổ được chia cho `zoom` để đổi về điểm ảnh của ảnh gốc, nên phóng to khi gán nhãn không làm sai nhãn.
- Vòng `while` vẽ lại ảnh khoảng 30 lần mỗi giây (`waitKey(30)`), nên chấm vừa bấm hiện ngay.
- Mỗi điểm lưu là `(x, y, mã lớp, w, h)`. Điểm bấm tay có `w = h = None`; điểm do YOLO đánh dấu giữ kích thước hộp.
- Shift + chuột trái (hoặc chuột giữa) đổi điểm gần nhất sang loại đang chọn: cách nhanh nhất để sửa nhãn sơ bộ bị nhầm loại.
- `state["mouse"]` nhớ vị trí con trỏ ở mọi sự kiện chuột, để phím `x` (xóa) và `c` (đổi loại) tác động lên chấm gần con trỏ nhất. Hai phím này là đường dự phòng khi chuột phải hoặc Shift + chuột trái không tới được hàm `on_mouse`.
- `WINDOW_GUI_NORMAL` bỏ thanh công cụ và menu chuột phải mà bản OpenCV dùng Qt tự thêm vào cửa sổ; nếu không, chuột phải có thể mở menu thay vì xóa chấm.
- Bấm `n` nghĩa là "xong ảnh này": tên ảnh được thêm vào `seen` và ghi ra `tam_xe_da_xem.txt`. Mở lại công cụ thì nhảy tới ảnh đầu tiên **chưa xem**, nên 3 người chia nhau gán nhãn theo từng thư mục là tiện nhất. `p` (lùi lại) không đánh dấu đã xem.
- `cv2.namedWindow` báo lỗi nếu OpenCV là bản không có cửa sổ (`opencv-python-headless`); khi đó script in lệnh cài bản có cửa sổ.
- Chữ trên ảnh viết không dấu vì `cv2.putText` không vẽ được tiếng Việt có dấu.

## 21. `model/prelabel.py`

**File này làm gì.** Chạy một mạng YOLO đã huấn luyện sẵn trên COCO để đánh dấu trước tâm xe trên từng khung, ghi vào `tam_xe.csv` đúng định dạng của `label_points.py`. Người chỉ cần sửa lại thay vì bấm từ đầu.

<details><summary>Phần đầu <code>model/prelabel.py</code>: docstring và import (dòng 1–23), bấm để xem</summary>

```python
"""Gán nhãn SƠ BỘ tâm xe bằng mạng YOLO có sẵn (huấn luyện trên COCO), để người chỉ cần SỬA LẠI bằng label_points.py.

Cảnh đông có 50–100 xe mỗi khung; bấm tay từng xe từ đầu rất lâu. Ở đây YOLO đánh dấu trước, người chỉ thêm xe bị
sót, xóa chỗ sai và đổi loại xe. Cách bán tự động này cũng là cách nhiều bộ dữ liệu giao thông được làm.

Cài một lần (trong venv):
    pip install ultralytics
Chạy (trong class2_vehicle/):
    python model/prelabel.py ../data/class2/video_frames/pexels
    python model/prelabel.py <thư mục ảnh> --model yolo11s.pt --conf 0.3 --imgsz 1280

Kết quả: <thư mục ảnh>/tam_xe.csv, cùng định dạng với label_points.py (thêm cột w, h là kích thước hộp YOLO thấy).
- Chỉ gán cho ảnh CHƯA có dòng nào trong CSV, nên không ghi đè nhãn đã sửa tay (trừ khi --overwrite).
- Trọng số YOLO tự tải ở lần chạy đầu, lưu trong model/checkpoints/ (thư mục này không commit).
- Nhãn sơ bộ CHƯA được tính là "đã xem": script tạo file <tên csv>_da_xem.txt rỗng, và prepare_boxes.py chỉ dùng
  ảnh đã được người xem lại (bấm n) trong label_points.py.
"""

import argparse
from pathlib import Path

import config
from label_points import CLASSES, EXTS, load_csv, reviewed_path, save_csv, save_reviewed
```

</details>

`model/prelabel.py` – đoạn (dòng 25–26):

```python
COCO_TO_OURS = {2: "car", 3: "motorbike", 5: "bus", 7: "truck"}   # chỉ số lớp COCO trong YOLO -> lớp của mình
OURS_TO_KEY = {v: k for k, v in CLASSES.items()}                  # "car" -> 1 (mã dùng trong label_points.py)
```

`model/prelabel.py` – `detect` (dòng 29–43):

```python
def detect(model, paths, imgsz, conf, batch):
    """Chạy YOLO trên danh sách ảnh; trả về {tên ảnh: [(x, y, mã lớp, w, h), ...]} theo điểm ảnh gốc."""
    out = {}
    for s in range(0, len(paths), batch):
        chunk = paths[s:s + batch]
        results = model.predict([str(p) for p in chunk], imgsz=imgsz, conf=conf, classes=list(COCO_TO_OURS),
                                device="cpu", verbose=False)
        for p, r in zip(chunk, results):
            boxes = r.boxes
            xywh = boxes.xywh.cpu().numpy() if len(boxes) else []
            cls = boxes.cls.cpu().numpy().astype(int) if len(boxes) else []
            out[p.name] = [(float(x), float(y), OURS_TO_KEY[COCO_TO_OURS[c]], float(w), float(h))
                           for (x, y, w, h), c in zip(xywh, cls)]
        print(f"  {min(s + batch, len(paths))}/{len(paths)} ảnh", flush=True)
    return out
```

- COCO có 80 lớp; trong YOLO, chỉ số 2, 3, 5, 7 là car, motorcycle, bus, truck. `classes=list(COCO_TO_OURS)` bảo YOLO chỉ trả 4 lớp này.
- `boxes.xywh` cho tâm và kích thước hộp theo điểm ảnh gốc, nên ghi thẳng vào CSV, không cần đổi tọa độ.
- Chạy theo lô 4 ảnh để in tiến độ đều đặn; trên CPU, mỗi khung 1080p mất vài giây với `yolo11m.pt`.

`model/prelabel.py` – `main` (dòng 46–91):

```python
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("images", help="thư mục ảnh (khung trích từ video)")
    ap.add_argument("--csv", default=None, help="file nhãn (mặc định <thư mục ảnh>/tam_xe.csv)")
    ap.add_argument("--model", default="yolo11m.pt", help="trọng số YOLO: yolo11s.pt nhanh hơn, yolo11m.pt bắt xe nhỏ tốt hơn")
    ap.add_argument("--imgsz", type=int, default=1280, help="cạnh ảnh đưa vào YOLO; lớn hơn thì bắt xe nhỏ tốt hơn nhưng chậm")
    ap.add_argument("--conf", type=float, default=0.25, help="ngưỡng tin cậy; thấp hơn thì ít sót nhưng nhiều chỗ sai")
    ap.add_argument("--batch", type=int, default=4)
    ap.add_argument("--overwrite", action="store_true", help="gán lại cả ảnh đã có nhãn (mất phần đã sửa tay)")
    a = ap.parse_args()

    try:
        from ultralytics import YOLO
    except ImportError:
        raise SystemExit("Chưa cài ultralytics. Chạy: pip install ultralytics")

    folder = Path(a.images).expanduser()
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in EXTS)
    if not files:
        raise SystemExit(f"Không có ảnh trong {folder}")
    out = Path(a.csv).expanduser() if a.csv else folder / "tam_xe.csv"
    pts = load_csv(out)
    todo = files if a.overwrite else [p for p in files if p.name not in pts]
    print(f"{len(files)} ảnh, {len(files) - len(todo)} ảnh đã có nhãn (giữ nguyên), gán sơ bộ {len(todo)} ảnh")
    if not todo:
        return

    weights = Path(a.model)
    if weights.parent == Path("."):                # tên trơn -> tải/lưu trong model/checkpoints/ (không commit)
        config.CKPT_DIR.mkdir(parents=True, exist_ok=True)
        weights = config.CKPT_DIR / weights.name
    model = YOLO(str(weights))
    found = detect(model, todo, a.imgsz, a.conf, a.batch)
    pts.update({k: v for k, v in found.items() if v})
    save_csv(out, pts)
    if not reviewed_path(out).exists():           # file rỗng: chưa ảnh nào được xem, prepare_boxes.py bỏ hết nhãn sơ bộ
        save_reviewed(out, set())

    counts = {CLASSES[k]: 0 for k in CLASSES}
    for name in found:
        for p in found[name]:
            counts[CLASSES[p[2]]] += 1
    n_xe = sum(counts.values())
    print(f"✓ {out}: thêm {n_xe} xe sơ bộ trên {sum(1 for v in found.values() if v)} ảnh "
          f"({', '.join(f'{k} {v}' for k, v in counts.items())})")
    print(f"  Bước tiếp: python model/label_points.py {folder}   (sửa lại từng ảnh, bấm n khi xong ảnh đó)")
```

`model/prelabel.py` – khối chạy chính (dòng 94–95):

```python
if __name__ == "__main__":
    main()
```

- Chỉ gán cho ảnh chưa có dòng nào trong CSV (`todo`), nên chạy lại không làm mất phần đã sửa tay.
- Tên trọng số trơn (`yolo11m.pt`) được đổi thành đường dẫn trong `model/checkpoints/`. Ultralytics tự tải file vào đúng chỗ đó, và thư mục này không commit.
- Nếu chưa có `tam_xe_da_xem.txt`, script tạo file rỗng. Từ đó `prepare_boxes.py` chỉ dùng ảnh người đã bấm `n` trong `label_points.py`.
- Vì sao không dùng thẳng YOLO làm nhãn: YOLO huấn luyện trên ảnh ngang tầm mắt, hay sót xe máy nhỏ nhìn từ trên cao và nhầm xe tải nhỏ với ô tô. Nhãn chưa sửa sẽ dạy mạng FOMO đúng những lỗi đó, nhất là trên tập test.

## Tổng kết: một khung hình đi qua toàn bộ code

1. **Pi** (`vehicle_counter.frames`) lấy khung 640×480 từ camera.
2. `preprocess.prepare_input` cắt vùng quan sát vuông, thu về 96×96 bằng nội suy song tuyến, đổi xám bằng `(77R + 150G + 29B) >> 8`. Kết quả là 9.216 byte.
3. `spi_link.SpiLink.infer` gửi lệnh FRAME + 9.216 byte, hỏi STATUS đến khi xong, đọc RESULT: 144 mã lớp và số chu kỳ.
4. Trên **FPGA**, mạch tính đúng các bước của `golden_int.infer`, giống hệt từng bit:
   - Ảnh qua conv1 → requant → pool → … → conv4.
   - Head cho 5 logit int32 mỗi ô; argmax từng ô (bằng điểm lấy chỉ số nhỏ hơn).
5. `postprocess.detect` đổi mỗi ô sáng thành một xe (hoặc gộp ô kề nhau nếu chạy với `--merge`), `postprocess.count` đếm theo lớp.
6. `vehicle_counter.draw` vẽ chấm tại tâm từng xe, dòng đếm và thời gian lên màn hình.

Những con số mạch FPGA dùng đến từ đâu:

| Con số | Tạo bởi |
|---|---|
| Trọng số và bias | `train.py` → `quantize.py` |
| shift từng tầng | `quantize.py` |
| File `.mem` và vector kiểm thử | `export.py` |
| Độ chính xác kỳ vọng | `evaluate.py --int` trên tập test |
