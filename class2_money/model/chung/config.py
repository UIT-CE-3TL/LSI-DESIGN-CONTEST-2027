"""Cấu hình chung của đề tài đọc tiền Việt Nam (class2_money), chế độ 1: phân loại MỘT tờ tiền.

Mọi script trong model/<thư mục con>/ và chương trình trên Pi (pi/) import file này. Muốn đổi gì chung (lớp, kích thước ảnh,
siêu tham số, ngưỡng bỏ phiếu mặc định) thì sửa ở đây.
Lệnh chạy trong thư mục class2_money/:   python model/<thư mục con>/<script>.py ...  (bảng thư mục: model/duong_dan.py)

Đường dẫn, tên lượt chạy, siêu tham số.
File này chỉ dùng thư viện chuẩn để Pi import được mà không cần PyTorch.
"""

from pathlib import Path

# ---- Đường dẫn ---------------------------------------------------------------------------------
CLASS_ROOT = Path(__file__).resolve().parents[2]        # class2_money/ (file này ở model/chung/)
REPO_ROOT = CLASS_ROOT.parent                           # gốc repo
MODEL_DIR = CLASS_ROOT / "model"
DATA_DIR = REPO_ROOT / "data" / "class2_money"          # dữ liệu của đề tài (không commit)
CKPT_DIR = MODEL_DIR / "checkpoints"                    # trọng số float (không commit)
EXPORT_ROOT = MODEL_DIR / "exports"                     # export_<run>/: tham số số nguyên, .mem, ngưỡng
KQ_DIR = MODEL_DIR / "ket_qua"                          # kết quả máy đọc: chung_ket*.json, so_sanh_*.json, logs/
OUT_DIR = MODEL_DIR / "out"                             # ảnh đã vẽ kết quả (không commit)
RESULTS_FILE = MODEL_DIR / "results.md"                 # bảng kết quả thí nghiệm
# Hình cho báo cáo (commit), chia theo loại
FIG_ROOT = CLASS_ROOT / "figures"
FIG_DIR = FIG_ROOT / "so_do"                            # sơ đồ, biểu đồ tổng hợp, hình mẫu
FIG_TRAIN = FIG_ROOT / "huan_luyen"                     # train_<run>.png: đường học
FIG_RISK = FIG_ROOT / "rui_ro"                          # risk_coverage_<run>.png
FIG_CONF = FIG_ROOT / "nham_lan"                        # ma trận nhầm lẫn
# Tài liệu
DOC_KQ = CLASS_ROOT / "docs" / "ket_qua"                # bảng tự sinh (không sửa tay)


def export_dir_for(run):
    """Tham số số nguyên + file .mem + ngưỡng bỏ phiếu của một lượt chạy (commit được, vài chục KB)."""
    return EXPORT_ROOT / f"export_{run}"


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

# ---- Phiên bản dữ liệu --------------------------------------------------------------------------
# Mọi bảng so sánh ghi rõ dữ liệu nào (cột "Dữ liệu"). Chỉ so sánh các mạng với nhau khi CÙNG phiên bản dữ liệu.
DATA_VERSIONS = {
    "D1": {"sources": ("pub_anh10010", "pub_hoang1910", "pub_monhauvd", "pub_trongdat102"),
           "mo_ta": "4 bộ công khai GitHub (12/12/2026); test = hoang1910"},
    "D2": {"sources": ("pub_anh10010", "pub_blindtrix", "pub_hoang1910", "pub_monhauvd", "pub_trongdat102"),
           "mo_ta": "D1 + Roboflow BlindTrix v2, bỏ ảnh train/val trùng ảnh test (13/12/2026); test = hoang1910"},
    "D3": {"sources": ("pub_anh10010", "pub_blindtrix", "pub_hoang1910", "pub_monhauvd", "pub_trongdat102", "single"),
           "mo_ta": "D2 + video tự quay (single.npz, 13/12/2026); test = hoang1910 + tờ test tự quay (t05, t06, khu b02)"},
    "D4": {"sources": ("pub_anh10010", "pub_blindtrix", "pub_hoang1910", "pub_monhauvd", "pub_trongdat102", "cat/single"),
           "mo_ta": "như D3 nhưng khung tự quay được CẮT SÁT TỜ theo hộp giáo viên YOLO (cat/single.npz, 14/12/2026; hướng C)"},
    "D5": {"sources": ("pub_anh10010", "pub_blindtrix", "pub_hoang1910", "pub_monhauvd", "pub_trongdat102", "single",
                       "single_b04"),
           "mo_ta": "D3 + buổi b04 (bạn quay, tường + đèn cố định, 19/12/2026; single_b04.npz); test thêm tờ t08 b04 + tờ 5.000 t07"},
    "TQ": {"sources": ("single",),
           "mo_ta": "chỉ video tự quay (single.npz); test = tờ t05, t06 quay ở khu b02 (bếp, ban công)"},
}


def data_version(sources):
    """Tên phiên bản dữ liệu của một danh sách nguồn ("D1", "D2", ...) hoặc "khác"."""
    for k, v in DATA_VERSIONS.items():
        if sorted(sources) == sorted(v["sources"]):
            return k
    return "khác"


# ---- Kiến trúc ---------------------------------------------------------------------------------
# Mỗi kiến trúc là danh sách tầng conv 3x3, mỗi tầng (số kênh ra, có MaxPool 2x2 sau tầng không), giống cách
# class1_level2/model/net.py mô tả B3c, E2_lite. Sau tầng conv cuối là Linear (kênh x cạnh x cạnh) -> 10 logit.
# Cạnh ảnh vào phải chia hết cho 2^(số tầng có pool). Bảng so sánh: docs/ket_qua/so_sanh_kien_truc.md (thi_nghiem.py sinh).
P, F = True, False
ARCHS = {
    # Họ M: 4 tầng conv, tầng nào cũng có pool. Chỉ khác độ rộng.
    "T4":  ((4, P), (8, P), (16, P), (16, P)),                 # rất nhỏ: xem mạng nhỏ nhất còn đủ tốt không
    "M8":  ((8, P), (16, P), (32, P), (32, P)),                # đề xuất ban đầu (20.410 tham số với ảnh 64 màu)
    "M12": ((12, P), (24, P), (48, P), (48, P)),               # rộng 1,5 lần
    "M16": ((16, P), (32, P), (64, P), (64, P)),               # rộng 2 lần
    # Họ D: như M8 + một conv ở độ phân giải thấp nhất (ý tưởng B3c của Class 1: thêm sức học mà ít tốn MAC).
    "D8":  ((8, P), (16, P), (32, P), (32, P), (64, F)),
    # Họ E: cặp conv kép ở 8x8 (ý tưởng E2_lite của Class 1).
    "E8":  ((8, P), (16, P), (32, P), (32, F), (64, P)),
    # Họ P5: 5 lần pool -> lớp Linear rất nhỏ (ảnh 64 còn 2x2).
    "P5":  ((8, P), (16, P), (32, P), (32, P), (64, P)),
    # B3c của Class 1, dùng nguyên kiến trúc (ảnh 32x32 màu): nếu đủ tốt thì dùng lại được gần hết RTL của Class 1.
    "B3c": ((16, P), (32, P), (64, P), (128, F)),
}
DEFAULT_ARCH = "M8"


def n_pool(arch):
    return sum(1 for _, pool in ARCHS[arch] if pool)


def run_name(arch, img_size, gray, tag=""):
    """Tên lượt chạy, ví dụ M8_64c (ảnh 64 màu), M8_64g (xám); tag: M8_64c_w4 (QAT int4), M8_64c_q8 (QAT int8)."""
    return f"{arch}_{img_size}{'g' if gray else 'c'}" + (f"_{tag}" if tag else "")


# ---- Huấn luyện --------------------------------------------------------------------------------
SEED = 2027
BATCH_SIZE = 128
NUM_WORKERS = 2             # số tiến trình tăng cường ảnh song song (0 = chạy tuần tự như trước). Laptop 8 nhân: 3
EPOCHS = 40
LR = 2e-3                   # AdamW
WEIGHT_DECAY = 1e-4
BG_SHARE = 0.25             # mỗi batch khoảng 1/4 là ảnh nền, phần còn lại chia đều 9 mệnh giá
# Tăng cường màu (data.augment). Camera khác nhau lệch cân bằng trắng rất nhiều (bộ test hoang1910 ám hồng tím): lệch
# từng kênh R, G, B theo hệ số e^u, u ∈ [−WB_JITTER, WB_JITTER], và đổi độ bão hòa, để mạng không chỉ dựa vào màu tuyệt đối.
# Thí nghiệm 12/12 (M8_32c, 15 epoch): tắt -> test khác nguồn 41,9%; bật 0,25 -> 51,1%; bật + cân bằng trắng tự động
# (gray-world) trước khi vào mạng -> 45,0% (kém hơn, bỏ). Từ 12/12 mặc định BẬT. Muốn tắt: train.py --wb 0.
WB_JITTER = 0.25            # 0 = tắt (chỉ lệch ±3% như trước 12/12)
SAT_JITTER = (0.6, 1.3)     # hệ số bão hòa khi WB_JITTER > 0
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
