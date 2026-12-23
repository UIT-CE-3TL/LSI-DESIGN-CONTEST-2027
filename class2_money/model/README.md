# model/ – Python của đề tài đọc tiền

Từ 23/12/2026 code chia thư mục theo việc. Lệnh vẫn chạy trong `class2_money/`, ví dụ
`python model/huan_luyen/train.py --sources synthetic --epochs 10`.

| Thư mục | File | Làm gì |
|---|---|---|
| `chung/` | `config.py`, `preprocess.py`, `data.py`, `net.py`, `qat.py`, `golden_int.py`, `evaluate.py`, `report.py`, `bo_phieu.py` | Thư viện dùng chung: cấu hình, tiền xử lý (giống Pi), nạp dữ liệu, mạng, QAT, golden số nguyên (chuẩn bit-exact cho RTL), đánh giá, ghi `results.md`, bỏ phiếu |
| `du_lieu/` | `xu_ly_video.py`, `tao_danh_sach.py`, `soat_dau_cuoi.py`, `danh_dau_nen.py`, `xem_khung.py`, `prepare_single.py`, `prepare_public.py`, `make_synthetic.py`, `prepare_multi.py`, `prepare_hop.py`, `make_composite.py`, `tim_to_yolo.py` | Video → khung → `.npz`; dữ liệu công khai; dữ liệu giả để chạy thử |
| `huan_luyen/` | `train.py`, `thi_nghiem.py`, `chung_ket.py` | Huấn luyện float/QAT; sàng lọc 12 kiến trúc; vòng chung kết |
| `luong_tu/` | `quantize.py`, `export.py` | Số nguyên + kiểm tra khớp từng bit; xuất `.mem` và ROM 36 bit cho RTL (`--rtl` chép vào `rtl/rom/`) |
| `danh_gia/` | `chon_nguong.py`, `kiem_tra_an_toan.py`, `phan_tich.py`, `predict_image.py` | Ngưỡng, kiểm tra an toàn theo lần giơ tờ, phân tích nhầm lẫn, đoán một ảnh |
| `ve_hinh/` | `ve_bieu_do.py`, `ve_bieu_do_huong_dan.py` | Vẽ hình cho tài liệu (`figures/so_do/`) |
| `che_do_2/` | `finder.py`, `doc_tong.py`, `doc_mot_to.py` | Thử nghiệm tìm tờ / nhiều tờ (đã dừng, giữ để tham khảo) |

Thư mục khác trong `model/`:

| Đường dẫn | Nội dung | Commit? |
|---|---|---|
| `duong_dan.py` | Thêm các thư mục con vào `sys.path` để script import lẫn nhau (`import config`, `import data`, …) | có |
| `exports/export_<run>/` | `qparams.npz`, `.mem`, `testvec/`, `nguong*.json` của một lượt chạy | chỉ mô hình chốt `export_M16_64c_ck5_s2_w4f8/` |
| `ket_qua/` | `chung_ket*.json`, `so_sanh_sang_loc*.json`, `cat_dau_cuoi.csv`, `logs/` | có |
| `results.md` | Bảng kết quả mọi thí nghiệm (script ghi từng mục) | có |
| `checkpoints/`, `out/` | Trọng số float, ảnh vẽ tạm | không |

Mỗi script mở đầu bằng hai dòng `sys.path.insert(...)` + `import duong_dan`: nhờ đó script ở thư mục con nào cũng import được
`config`, `data`, `golden_int`, … như cũ. Hình lưu ở `../figures/`, bảng tự sinh ở `../docs/ket_qua/` (đường dẫn đặt trong `chung/config.py`).

Giải thích chi tiết: [`../documentation/00_HUONG_DAN_TOAN_BO.md`](../documentation/00_HUONG_DAN_TOAN_BO.md) (A–Z),
[`../documentation/11_GIAI_THICH_CODE.md`](../documentation/11_GIAI_THICH_CODE.md) (từng hàm, viết lúc mạng còn là M8).
