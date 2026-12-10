"""Cấu hình chung của đề tài đọc tiền Việt Nam (class2_money), chế độ 1: phân loại MỘT tờ tiền.

Mọi script trong model/ và chương trình trên Pi (pi/) import file này. Muốn đổi gì chung (lớp, kích thước ảnh,
siêu tham số, ngưỡng bỏ phiếu mặc định) thì sửa ở đây.
Lệnh chạy trong thư mục class2_money/:   python model/<script>.py ...

Dựa trên class2_vehicle/model/config.py (cùng cách đặt đường dẫn, tên lượt chạy, siêu tham số).
File này chỉ dùng thư viện chuẩn để Pi import được mà không cần PyTorch.
"""

from pathlib import Path

# ---- Đường dẫn ---------------------------------------------------------------------------------
CLASS_ROOT = Path(__file__).resolve().parents[1]        # class2_money/
REPO_ROOT = CLASS_ROOT.parent                           # gốc repo
DATA_DIR = REPO_ROOT / "data" / "class2_money"          # dữ liệu của đề tài (không commit)
CKPT_DIR = CLASS_ROOT / "model" / "checkpoints"         # trọng số float (không commit)
FIG_DIR = CLASS_ROOT / "model" / "figures"              # hình cho báo cáo (commit)
OUT_DIR = CLASS_ROOT / "model" / "out"                  # ảnh đã vẽ kết quả (không commit)
RESULTS_FILE = CLASS_ROOT / "model" / "results.md"      # bảng kết quả thí nghiệm


def export_dir_for(run):
    """Tham số số nguyên + file .mem + ngưỡng bỏ phiếu của một lượt chạy (commit được, vài chục KB)."""
    return CLASS_ROOT / "model" / f"export_{run}"


# ---- Bài toán ----------------------------------------------------------------------------------
# Chỉ số 0 là "nền" (không có tiền): thiết bị IM LẶNG. Các chỉ số 1..9 là mệnh giá tăng dần.
DENOMS = [0, 1000, 2000, 5000, 10000, 20000, 50000, 100000, 200000, 500000]
CLASSES = ["nen"] + [str(d) for d in DENOMS[1:]]        # tên lớp dùng trong tên file, bảng kết quả
CLASS_VI = ["nền", "1.000", "2.000", "5.000", "10.000", "20.000", "50.000", "100.000", "200.000", "500.000"]
NUM_CLASSES = len(CLASSES)                              # 10 logit ở lớp cuối
BG = 0


def class_of(denom_text):
    """'20000' -> 5, 'nen' -> 0. Dùng khi đọc nhãn từ tên file video."""
    return CLASSES.index(str(denom_text))


# ---- Ảnh ---------------------------------------------------------------------------------------
STORE_SIZE = 96             # cạnh ảnh vuông lưu trong .npz (lớn hơn IMG_SIZE để cắt ngẫu nhiên khi tăng cường)
IMG_SIZE = 64               # cạnh ảnh vào mạng
GRAYSCALE = False           # mặc định ẢNH MÀU: màu là đặc trưng mạnh nhất của tiền Việt
FRAME_FPS = 4               # số khung mỗi giây khi trích từ video (extract_frames --every 0.25)

# ---- Kiến trúc ---------------------------------------------------------------------------------
# Số kênh của 4 tầng conv 3x3; mỗi tầng có MaxPool 2x2 -> ảnh 64 còn 4x4 -> Linear (c4*4*4) -> 10.
ARCHS = {
    "M8": (8, 16, 32, 32),      # đề xuất: 20.410 tham số, 3.838.976 MAC với ảnh 64 màu
    "M16": (16, 32, 64, 64),    # rộng gấp đôi: khoảng 3,5 lần MAC, để xem còn tăng được bao nhiêu
}
DEFAULT_ARCH = "M8"
N_POOL = 4                  # ảnh vào phải chia hết cho 2^4 = 16 (48, 64, 96 đều được)


def run_name(arch, img_size, gray, tag=""):
    """Tên lượt chạy, ví dụ M8_64c (ảnh 64 màu), M8_64g (xám); tag: M8_64c_w4 (QAT int4), M8_64c_q8 (QAT int8)."""
    return f"{arch}_{img_size}{'g' if gray else 'c'}" + (f"_{tag}" if tag else "")


# ---- Huấn luyện --------------------------------------------------------------------------------
SEED = 2027
BATCH_SIZE = 128
EPOCHS = 40
LR = 2e-3                   # AdamW
WEIGHT_DECAY = 1e-4
BG_SHARE = 0.25             # mỗi batch khoảng 1/4 là ảnh nền, phần còn lại chia đều 9 mệnh giá
QAT_EPOCHS = 12             # tinh chỉnh có lượng tử hóa (QAT)
QAT_LR = 2e-4

# ---- Lượng tử hóa ------------------------------------------------------------------------------
PERCENTILE = 99.99          # bỏ 0,01% giá trị lớn bất thường khi chọn thang activation
CALIB_IMAGES = 1000         # số ảnh train dùng để hiệu chuẩn

# ---- Bỏ phiếu (mặc định; chon_nguong.py chọn lại trên tập val và ghi vào export_<run>/nguong.json) ----
MARGIN_T = 2.0              # độ chênh logit nhất - nhì (đơn vị số thực) tối thiểu để một lần nhìn là "chắc"
VOTE_N = 7                  # xét N lần nhìn gần nhất
VOTE_K = 5                  # cần ít nhất K lần cùng một mệnh giá và đều chắc
LEAVE_FRAMES = 3            # thấy "nền" liên tiếp chừng này lần thì coi như tờ đã rời khung (được đọc lại)
UNSURE_FRAMES = 12          # có tiền mà chừng này lần vẫn chưa quyết được thì nói "chưa rõ, đưa lại gần"
TARGET_WRONG = 0.01         # mục tiêu tỉ lệ đọc sai (đề xuất, nhóm chốt)
