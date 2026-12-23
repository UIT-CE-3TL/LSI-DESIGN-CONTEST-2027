# Cấu trúc code

**Trạng thái 10/12/2026:** code **chế độ 1** đã viết (các dòng không ghi chú trong bảng). Dòng ghi *(chế độ 2, chưa viết)* là code dự kiến. Giải thích chi tiết và lệnh chạy: [`../../documentation/`](../../documentation/README.md). Cấu trúc và quy ước theo đúng `class2_vehicle/`:

- Lệnh chạy trong thư mục `class2_money/`: `python model/<script>.py ...`.
- Python PEP 8, dùng `pathlib`, seed cố định, kết quả tự ghi vào `model/results.md`.
- Pi và Python dùng **chung** file tiền xử lý và file bỏ phiếu, để Pi xử lý giống hệt lúc chấm điểm.
- `golden_int.py` là chuẩn bit-exact cho RTL.

**Ghi chú 23/12/2026:** hướng đếm xe đã gỡ khỏi repo; cột "Dựa trên" dưới đây chỉ ghi nguồn gốc lịch sử của code, mọi script cần dùng đều đã nằm trong `class2_money/model/`.

## 1. `model/` – Python trên laptop

Thứ tự theo đường đi của dữ liệu:

| File | Làm gì | Dựa trên | Lệnh mẫu |
|---|---|---|---|
| `config.py` | Đường dẫn (`data/class2_money/`), 10 lớp và mệnh giá, từ tiếng Việt cho mỗi lớp, kiến trúc `M8`/`M16`/`L8`, kích thước ảnh, siêu tham số, tên lượt chạy | `class2_vehicle/model/chung/config.py` | – |
| `preprocess.py` | Cắt ô vuông, thu nhỏ, RGB/xám (hàm cắt quanh tâm tờ cho chế độ 2: chưa viết) | `class2_vehicle/model/chung/preprocess.py` | – |
| `make_synthetic.py` | Sinh dữ liệu **giả** (tờ tiền vẽ bằng hình khối) đúng cấu trúc dữ liệu thật, để chạy thử cả quy trình | Mới | `python model/du_lieu/make_synthetic.py` |
| `xu_ly_video.py` | Trích khung từ video (cả thư mục), cắt vuông giữa, bỏ khung mờ | Mới | `python model/du_lieu/xu_ly_video.py ../data/class2_money/videos` |
| `xem_khung.py` | Xem nhanh khung của một video; phím đánh dấu khung "không thấy tờ" (khung đó thành lớp nền) | `label_points.py` (phần hiển thị) | `python model/du_lieu/xem_khung.py ../data/class2_money/frames/b02` |
| `prepare_single.py` | Đọc tên video → nhãn, mã tờ, buổi, điều kiện; đọc `split.csv`; ghi `data/class2_money/single.npz` | `prepare_boxes.py` (phần ghi `.npz`) | `python model/du_lieu/prepare_single.py` (đọc `split.csv`, chưa có thì tự tạo từ `danh_sach_to.csv`, `danh_sach_buoi.csv`) |
| `tach_to.py` *(chế độ 2, chưa viết)* | Tách tờ khỏi nền trơn (ngưỡng màu + đường viền), lưu ảnh tờ có kênh trong suốt | Mới | `python model/tach_to.py ../data/class2_money/anh_to_phang` |
| `make_composite.py` (chế độ 2, có từ 12/12) | Dán 1–5 tờ (cắt từ ảnh nhiều tờ tập train) lên ảnh nền thật; nhãn khung bao cho `L8`. Chỉ để train | `make_synthetic.py` (ý tưởng) | `python model/du_lieu/make_composite.py --n 3000` |
| `prepare_public.py` (12/12) | 4–5 bộ ảnh tiền Việt công khai → `pub_<bộ>.npz`; chia theo nhóm ảnh gần trùng; test = bộ hoang1910 | mới | `python model/du_lieu/prepare_public.py` |
| `prepare_multi.py` (12/12) | Ảnh nhiều tờ có khung bao → `multi/<bộ>.npz`, cùng cách chia tập | mới | `python model/du_lieu/prepare_multi.py` |
| `finder.py` (12/12) | Bộ tìm tờ `L8`: train, eval, quantize, show | `class2_vehicle/model/chung/net.py`, `postprocess.py` (ý tưởng) | `python model/che_do_2/finder.py train` |
| `doc_tong.py` (12/12) | Trọn chuỗi chế độ 2 → tỉ lệ đọc đúng / sai tổng / từ chối | mới | `python model/che_do_2/doc_tong.py --finder L8_96g --clf <mạng>` |
| `label_notes.py` *(chế độ 2, chưa viết)* | Gán nhãn ảnh nhiều tờ chụp thật: bấm tâm tờ, phím `1`–`9` chọn mệnh giá | `label_points.py` | `python model/label_notes.py ../data/class2_money/test_nhieu_to` |
| `data.py` | Nạp `.npz`, chia theo `split.csv`, tăng cường dữ liệu (`HUAN_LUYEN_DANH_GIA.md` mục 1), bốc cân bằng lớp, thống kê | `data.py` | `python model/chung/data.py` (in thống kê) |
| `net.py` | `MoneyNet` (`M8`, `M16`); `FomoNet` (`L8`) chưa viết; in số tham số, MAC, thời gian ước lượng | `net.py` | `python model/chung/net.py --arch M8 --img 64` |
| `qat.py` | Gộp BN, hàm làm tròn giả int8/int4 và uint8 khớp golden, mạng `FoldedNet` có lượng tử hóa giả, chọn thang lũy thừa 2 | Mới | – |
| `train.py` | Huấn luyện float; `--qat --wbits 8/4 [--first-last 8] --from <run>` để tinh chỉnh QAT (tên `_q8`, `_w4`, `_w4f8`); `--task loc` cho `L8` chưa viết | `train.py` | `python model/huan_luyen/train.py --arch M8 --img 64` |
| `bo_phieu.py` | Thuật toán bỏ phiếu K/N khung, ngưỡng margin, chống đọc lặp. **Pi import file này** | Mới | – |
| `evaluate.py` | Độ chính xác từng khung, ma trận nhầm lẫn, số tiền sai, mô phỏng bỏ phiếu trên chuỗi khung (chấm chế độ 2: chưa viết) | `evaluate.py` | `python model/chung/evaluate.py --run M8_64c --split val --write` |
| `chon_nguong.py` | Dò (T, K, N) trên val, vẽ đường risk–coverage | Mới | `python model/danh_gia/chon_nguong.py --run M8_64c` |
| `thi_nghiem.py` | So sánh 12 biến thể của 8 họ kiến trúc (`config.ARCHS`), chấm val + test khác nguồn + bỏ phiếu, ghi `docs/ket_qua/so_sanh_kien_truc.md` | `thi_nghiem.py` | `python model/huan_luyen/thi_nghiem.py --round sang_loc_b --epochs 20` |
| `quantize.py` | Gộp BN, chọn thang lũy thừa của 2, làm tròn về int8/int4, kiểm tra bit-exact (QAT dùng thang đã cố định) | `quantize.py` | `python model/luong_tu/quantize.py --run M8_64c_w4` (PTQ int4: `--run M8_64c --wbits 4`) |
| `golden_int.py` | Suy luận chỉ bằng số nguyên cho `M8` (`L8` sau), trả (lớp, margin) | `golden_int.py` | `python model/chung/golden_int.py --run M8_64c` |
| `export.py` | Xuất `weights/*.mem` (int8 hoặc int4), `testvec/*.mem` từng tầng, **bảng mô tả tầng** cho `layer_ctrl` | `export.py` | `python model/luong_tu/export.py --run M8_64c` |
| `predict_image.py` | Chạy trên ảnh hoặc thư mục ảnh, in mệnh giá + margin, vẽ kết quả | `predict_image.py` | `python model/danh_gia/predict_image.py --run M8_64c --int anh.jpg` |
| `report.py` | Ghi mục vào `results.md` | `report.py` (chép nguyên) | – |
| `results.md` | Kết quả thí nghiệm (tự sinh) | – | – |

Kết quả của một lượt chạy: `model/checkpoints/<run>.pt` (không commit), `figures/so_do/*.png` (commit), `model/exports/export_<run>/` của mô hình được chọn (commit, vài chục KB).

## 2. `pi/` – chương trình trên Raspberry Pi

| File | Làm gì | Dựa trên |
|---|---|---|
| `money_reader.py` | Chương trình chính: nguồn khung hình (camera / video / thư mục ảnh), máy trạng thái Tắt/Chờ/Đọc (tự chọn chế độ 2: chưa viết), 3 backend `fake`/`golden`/`spi`, đo thời gian từng khâu, ghi log | `vehicle_counter.py` |
| `spi_link.py` | Giao thức SPI ở `PHAN_CUNG.md` mục 3 | `spi_link.py` |
| `chuyen_dong.py` | Phát hiện chuyển động: ảnh xám nhỏ (ví dụ 80×60), hiệu hai khung, đếm điểm ảnh đổi nhiều | Mới |
| `doc_so.py` | Đổi số tiền thành dãy từ tiếng Việt ("một trăm mười nghìn đồng"); có hàm tự kiểm tra với vài chục ví dụ | Mới |
| `am_thanh.py` | Ghép và phát các file `.wav` ghi sẵn (`aplay` hoặc thư viện âm thanh có sẵn trên Pi OS) | Mới |
| `README.md` | Cài đặt, lệnh chạy | – |

Lệnh mẫu:

```bash
python3 pi/money_reader.py --source camera --backend fake                    # thử camera, máy trạng thái, âm thanh
python3 pi/money_reader.py --source ~/video_test --backend golden --run M8_64c --no-sound --log pi/log.csv
python3 pi/money_reader.py --source camera --backend spi --run M8_64c --spi-mhz 5
# chế độ 2 (chưa viết): --loc-run L8_96g --mode auto
```

Máy trạng thái trong `money_reader.py` (giải thích ở `TONG_QUAN.md` mục 4):

```
TẮT  --(chạy chương trình / công tắc)-->  CHỜ
CHỜ  --(chuyển động lớn)-->               ĐỌC
ĐỌC  --(đọc xong / nền liên tục N giây)-->  CHỜ
CHỜ  --(không có tiền M phút)-->          CHỜ chậm (camera 1 khung/giây)
```

Công tắc bật/tắt: một nút nối GPIO của Pi. Lưu ý các chân GPIO nối thẳng vào FPGA qua ZERO7 (`docs/hardware.md`), nên phải chọn chân không dùng bởi bitstream; hoặc ban đầu dùng nút có sẵn trên ZERO7 (SW4/SW5 nối GPIO21/GPIO20). Cần kiểm chứng khi có board.

## 3. `rtl/` và `tb/`

Xem `../../rtl/README.md`, `../../tb/README.md` và `PHAN_CUNG.md` mục 2. Tổng hợp:

```bat
:: Tại thư mục gốc repo, Vivado 2025.2
vivado -mode batch -source vivado/scripts/synth_xc7s25.tcl -tclargs money_top class2_money/rtl
```

## 4. Dữ liệu (không commit)

```
data/class2_money/
  danh_sach_to.csv     mệnh giá, mã tờ, tình trạng, tập (train/val/test)
  danh_sach_buoi.csv   mã buổi, ngày, địa điểm, ánh sáng, người quay
  split.csv            tên video -> train/val/test
  videos/<buoi>/*.mp4  video gốc
  frames/<buoi>/*.jpg  khung 256×256
  single.npz           dữ liệu chế độ 1
  anh_to_phang/        ảnh tờ trên nền trơn (để ghép)
  composite.npz        ảnh ghép chế độ 2
  test_nhieu_to/       ảnh nhiều tờ chụp thật + nhãn
  am_thanh/*.wav       giọng đọc ghi sẵn
```
