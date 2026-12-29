# figures/ – hình của đề tài đọc tiền

| Thư mục | Hình | Script sinh |
|---|---|---|
| `so_do/` | `bd_*` (biểu đồ tổng hợp từ kết quả), `hd_*` (hình cho file hướng dẫn 00), `so_sanh_kien_truc.png`, `tang_cuong_mau.png` | `model/ve_hinh/ve_bieu_do.py`, `model/ve_hinh/ve_bieu_do_huong_dan.py`, `model/huan_luyen/thi_nghiem.py`, `model/chung/data.py --save-aug` |
| `huan_luyen/` | `train_<run>.png`: loss và độ chính xác theo epoch | `model/huan_luyen/train.py` |
| `rui_ro/` | `risk_coverage_<run>.png`: tỉ lệ đọc sai theo ngưỡng | `model/danh_gia/chon_nguong.py` |
| `nham_lan/` | `nham_<run>_<nguồn>_<tập>.png`, `confusion_*.png`: ma trận nhầm lẫn | `model/danh_gia/phan_tich.py`, `model/chung/evaluate.py --write` |
| `vivado/` | ảnh chụp Vivado của bản bitstream 27/12: chip tô màu, tài nguyên, từng khối, timing, công suất, sơ đồ khối | chụp tay từ `money_top_route.dcp` |

Đường dẫn các thư mục đặt trong `model/chung/config.py` (`FIG_DIR`, `FIG_TRAIN`, `FIG_RISK`, `FIG_CONF`).
