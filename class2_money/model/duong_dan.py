"""Thêm mọi thư mục con của model/ vào sys.path, để script ở thư mục con nào cũng `import config`, `import data`, ... được.

Từ 23/12/2026 code trong model/ chia theo việc:
    chung/       thư viện dùng chung: config, preprocess, data, net, qat, golden_int, evaluate, report, bo_phieu
    du_lieu/     video -> khung -> .npz, dữ liệu công khai, dữ liệu giả
    huan_luyen/  train, thi_nghiem (sàng lọc kiến trúc), chung_ket
    luong_tu/    quantize (số nguyên + kiểm tra khớp bit), export (.mem cho RTL)
    danh_gia/    chon_nguong, kiem_tra_an_toan, phan_tich, predict_image
    ve_hinh/     vẽ biểu đồ cho tài liệu
    che_do_2/    thử nghiệm nhiều tờ / tìm tờ (đã dừng)

Mỗi script mở đầu bằng 2 dòng:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/
    import duong_dan                                                # file này
Lệnh chạy vẫn ở thư mục class2_money/, ví dụ: python model/huan_luyen/train.py --sources synthetic --epochs 10
"""

import sys
from pathlib import Path

MODEL_DIR = Path(__file__).resolve().parent
for _d in sorted(MODEL_DIR.iterdir()):
    if _d.is_dir() and not _d.name.startswith((".", "_")) and any(_d.glob("*.py")) and str(_d) not in sys.path:
        sys.path.insert(1, str(_d))
