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
