# Việc của nhóm – checklist từng mục nhỏ

Cách làm việc (Ngọc Thắng chốt ngày 12/12/2026):

- Việc nào cần nhóm làm bằng tay (trên laptop, điện thoại, board) thì ghi ở đây, chia thành **mục nhỏ**.
- Trong chat, Claude gửi **từng mục một**, kèm lệnh copy–paste. Làm xong mục đó, báo lại (chụp màn hình kết quả),
  Claude mới gửi mục tiếp theo.
- Xong mục nào thì đánh `[x]` ở đây và ghi vào [`NHAT_KY.md`](NHAT_KY.md).
- Việc Claude tự làm (viết code, chạy thử trên máy cloud) ghi ở [`PLAN.md`](PLAN.md) và `NHAT_KY.md`, không ghi ở đây.

Ký hiệu: `[ ]` chưa làm · `[x]` xong · ⏳ đang làm.

## Phần 0 – Chuẩn bị máy

- [x] 0.1 Lấy nhánh `class2-money` về laptop và áp patch đầu tiên (file checklist này)
- [x] 0.2 Kiểm tra môi trường Python (PyTorch, OpenCV) chạy được code `class2_money/`

## Phần 1 – Dữ liệu công khai (có ảnh tiền thật ngay, chưa cần tự quay)

- [x] 1.1 Tải các bộ ảnh tiền Việt công khai trên GitHub về laptop (script tải sẵn)
- [x] 1.2 Chuyển các bộ đó thành file `.npz` của đề tài (`prepare_public.py`)
- [x] 1.3 (Nên làm) Tạo tài khoản Roboflow miễn phí, tải thêm bộ lớn hơn (BlindTrix)
- [x] 1.4 Chạy vòng sàng lọc kiến trúc trên laptop (cả 12 mạng: `sang_loc_b` 4 mạng lớn + `sang_loc_a` 8 mạng nhỏ)
- [x] 1.5 Áp patch 06–07, chạy lại `prepare_public.py` (thêm BlindTrix, lọc ảnh trùng test), chạy vòng chung kết `chung_ket.py` (E8_64c, P5_64c, M16_64c)
  - [x] 1.5c Commit kết quả chung kết + sàng lọc D2 + log lên GitHub (`8715d28`, 13/12). Từ nay Claude tự kéo kết quả từ GitHub.

## Phần 2 – Dữ liệu của nhóm (tự quay)

Chốt 13/12: quay **một lần** ở nhà, đổi vị trí; 6 tờ mỗi mệnh giá: `t01`–`t03` train, `t04` val, `t05`–`t06` test. Khu `b01` (tường, ghế,
bàn, tối) cho train/val; khu `b02` (bếp, ban công) chỉ cho tờ test. Cấu trúc thư mục, tên file: `DU_LIEU.md` mục 3.

- [x] 2.1 Gom tiền mẫu (6 tờ mỗi mệnh giá), tạo `danh_sach_to.csv`, `danh_sach_buoi.csv`, `danh_sach_video.txt`
- [x] 2.2 Quay video (camera cố định ngang ngực, quay ra phía trước, không thấy mặt người quay; 30–40 giây/video)
- [x] 2.3 Quay video nền: `nen_x_b01_thang_{tuong,toi,ghe}`, `nen_x_b02_thang_{bep,bancong}`
- [x] 2.4 Đưa video lên Google Drive theo đúng cấu trúc thư mục (kiểm 13/12: 120 video tiền + 5 video nền, khoảng 30 GB, đủ, không trùng)
- [x] 2.5 Tải từ Drive về `data/class2_money/videos/` (tải bản gốc, không nén lại)
  - [x] 2.5a Áp patch 09, 10, 11 và push (`3ccd0a7`)
  - [x] 2.5b Tải thư mục `LSI_tien` từ Drive: 15 file zip, 28 GiB, vào `D:\LSI DESIGN\videos_zip\`
  - [x] 2.5c Giải nén: 125 video, 28 GB; `tao_danh_sach.py` (54 + 3 dòng); `xu_ly_video.py --kiem-tra`: tên đúng hết
- [x] 2.6 Từ video ra dữ liệu huấn luyện
  - [x] 2.6a `xu_ly_video.py --jobs 6`: 125/125 video, 54.168 khung giữ / 54.210 khung lấy (0,1% bỏ vì mờ), khoảng 95 phút
  - [x] 2.6b `danh_dau_nen.py --run M16_64c_ck`: đo được mạng D2 đọc video tự quay đúng khoảng 40% khung; đánh dấu tự động **không dùng được**
        (bỏ sót khung trống cuối video, đánh dấu nhầm khung có tờ) → làm lại bằng soát tay (2.6b2)
  - [x] 2.6b2 `soat_dau_cuoi.py --ve` → 12 ảnh soát; Claude xem cả 120 video, ghi `model/ket_qua/cat_dau_cuoi.csv` (43 video có đoạn trống)
  - [x] 2.6b3 `soat_dau_cuoi.py --ghi model/ket_qua/cat_dau_cuoi.csv` (119 video: 320 khung thành nền, 180 khung bỏ); cất khung của video trùng
        `20000_t05_b02_thang_bep` (bản sao của `20000_t06_b02_thang_bep`)
  - [x] 2.6c `prepare_single.py` → `single.npz`: 53.618 khung, 124 video; D3 tổng 89.630 khung (train 51.758 / val 13.793 / test 24.079), không rò rỉ
  - (sau đó) Xóa `D:\LSI DESIGN\videos_zip\` nếu cần chỗ (video gốc còn trên Drive và trong WSL)

## Phần 2b – Buổi quay b04 (bạn của nhóm quay: tường + đèn cố định, giữ tờ yên) – 17–19/12

Buổi b03 (nhóm tự quay) **không làm**; bạn của nhóm quay thay theo `HUONG_DAN_QUAY_TIEN_cho_ban.txt` (2 tờ mỗi mệnh giá: t07 → train, t08 → test).

- [x] 2b.1 Bạn quay và tải lên Drive thư mục `LSI_tien_b04` (của bạn, chia sẻ cho nhóm) – 19/12
- [x] 2b.2 Claude kiểm tra: 19 video (bạn chỉ có 1 tờ 5.000 nên không có `5000_t08`); tên có dấu cách thừa (code tự chuẩn hóa) – 19/12
- [x] 2b.3 (19/12, 4.425 khung giữ / 4.686) Tải về `data/class2_money/videos_b04/`; `tao_danh_sach.py --ghi-de`; `xu_ly_video.py ../data/class2_money/videos_b04 --out ../data/class2_money/frames_b04 --jobs 6`
- [x] 2b.4 `soat_dau_cuoi.py --ve --frames ../data/class2_money/frames_b04` → Claude soát: **không cần cắt** (19/12)
- [x] 2b.5 `prepare_single.py --frames ../data/class2_money/frames_b04 --name single_b04 --split-file split_b04.csv` (4.425 khung; đo cháy sáng: 46,7% điểm ảnh ≥ 250, tự quay cũ 15,6%)

## Phần 3 – Huấn luyện trên laptop

- [x] 3.1 Vòng chung kết trên dữ liệu D3 (D2 + tự quay): `chung_ket.py --only M16_64c,E8_64c --name d3 --tag ck3` (lần 1 lỗi worker Python 3.14, sửa ở patch 19; chạy lại 13/12 tối, log `~/chung_ket_d3.log`)
      (không ghi đè lượt D2; bảng có cột test **từng nguồn**: hoang1910 và tự quay)
  - [x] 3.1b Commit kết quả (`dc4ac17`): hoang1910 86,5%, tự quay khu b02 chỉ 38,9% (M16 PTQ)
  - [x] 3.1c `phan_tich.py --run M16_64c_ck3_s2`: mạng dựa vào cảnh nền (ban công: khung nền đúng 2,7%, mọi lớp bị hút về 100.000)
- [ ] 3.2 **Hướng C (nhóm chọn 14/12): tìm tờ → cắt sát → phân loại**
  - [x] 3.2a Giáo viên YOLOv8n: 11.095 ảnh train / 1.215 val; 12 epoch ở 256; val mAP50 0,987
  - [x] 3.2b `--gan-nhan --xem`: 77,7% khung có tiền có hộp; soát ảnh: lỗi chính là hộp nhỏ trên nhãn dán → lọc cạnh ≥ 1/4 khung
  - ⏳ 3.2c `prepare_hop.py` (multi/single.npz cho L8, cat/single.npz cho bộ phân loại) → `finder.py train --tag tq` (L8_96g_tq)
  - [ ] 3.2d `chung_ket.py --only M16_64c,E8_64c --name d4 --tag cat --sources ...,cat/single` (dữ liệu D4) →
        `doc_mot_to.py --finder L8_96g_tq --clf <M16 tốt nhất> --thang M16_64c_ck3_s2` (val rồi test): so chuỗi tìm-cắt-phân loại với cách cũ
- [ ] 3.5 **Buổi b04 (tường + đèn cố định, bạn quay)**
  - [x] 3.5a Mô hình D3 cũ chấm trên b04 khi chưa học b04: `phan_tich.py --run M16_64c_ck3_s2 --nguon single_b04 --hau-to b04` → khung có tiền đúng 78,1%, nền đúng 98,4% (tự quay b02 cùng mô hình: 32,9–48,5%)
  - [x] 3.5b (19–20/12, `8e17615`) Chung kết D5 = D3 + b04, cùng công thức với D3: `chung_ket.py --only M16_64c,E8_64c --name d5 --tag ck5 --sources <7 nguồn D5>`
  - [ ] 3.5c So D3 với D5 trên cùng tập test (hoang1910, tự quay b02, b04) → quyết định dùng cảnh b04 làm cảnh chuẩn khi thi hay quay lại với phơi sáng thấp hơn
- [ ] 3.3 **Chốt mô hình: `M16_64c_ck5_s2_w4f8`** (M16, INT4 hỗn hợp: conv1 và fc INT8, dữ liệu D5; nhóm chọn 20/12)
  - [x] 3.3a (20/12: b04 đọc sai 6,2% trên 48 lần giơ tờ, cận trên 16,8% → **chưa đạt**) `kiem_tra_an_toan.py`: golden số nguyên + bỏ phiếu, mỗi video cắt thành lần giơ tờ 5 giây → đọc sai theo nguồn, theo mệnh giá, cặp đọc sai (500.000 → 20.000?)
  - [x] 3.3b (20/12: chọn T = 2, K/N = 4/7 trên val b01; test b04 đọc sai 4,2%, cận trên 14% → vẫn chưa đạt) Quét ngưỡng trên **val tự quay** (`kiem_tra_an_toan.py --quet` → `nguong_an_toan.json`), rồi chấm test bằng ngưỡng mới (`--nguong an_toan`)
  - [x] 3.3b-2 (20/12: b04 đọc sai 2,1%, cận trên 10,9%, đọc được 87,5% → **chốt bộ ngưỡng này**) (nhóm chọn KHÔNG quay thêm, 20/12) Ngưỡng riêng cho từng mệnh giá đọc ra, chọn trên val: `kiem_tra_an_toan.py --theo-lop` → `nguong_theo_lop.json`, rồi `--nguong theo_lop` chấm test
  - [ ] 3.3c Xuất `.mem` của mô hình chốt (`export.py --run M16_64c_ck5_s2_w4f8`), commit thư mục export đó (ngoại lệ duy nhất của quy tắc không commit `export_*`; L8 đã có `export_L8_96g/`)
- [ ] 3.4 (Nếu còn thời gian) vòng sàng lọc 12 mạng trên D3 để hoàn thiện bảng so sánh D1 → D2 → D3

## Phần 4 – Chế độ 2 (nhiều tờ, tính tổng)

- [ ] 4.1 Chụp từng tờ trên nền trơn (để ghép ảnh nhiều tờ)
- [ ] 4.2 Chụp ảnh nhiều tờ thật làm tập test
- [ ] 4.3 Huấn luyện bộ tìm tờ, chấm tính tổng

## Phần 5 – Phần cứng (lộ trình: `documentation/14_LO_TRINH_PHAN_CUNG.md`)

- [x] 5.1 Cài `iverilog`, `verilator`, `yosys` trong WSL; chạy `bash tb/chay_tb.sh` (20/12: mọi khối PASS, Verilator 5.032)
- [x] 5.2 (thay bằng tổng hợp cả `money_top`) Vivado route đạt timing 20 MHz, có bitstream – 21/12
- [x] 5.3 H4: `spi_slave`, `money_top`, `money_top.xdc`; Vivado: 3.950 LUT, 33/45 RAMB36, 72/80 DSP, WNS +28,9 ns – 21/12
- [ ] 5.4 **H5 chạy trên board** (21/12)
  - [x] 5.4a Đối chiếu chân với tài liệu BTC (Claude làm 21/12: bank 15 = 3,3 V, CFGBVS = VCC3V3; LED chuyển sang D3/D9 ở bank 15) → chép lại sang `D:\LSI2027\money_h4`, chạy lại Vivado (25/12: chạy lại xong, WNS +32,0 ns, WHS +0,028 ns, 0 Critical Warning; lịch tiếp theo: `KE_HOACH_LEN_BOARD_0101.md`)
  - [ ] 5.4b Nạp bitstream bằng Hardware Manager (cáp JTAG-H53, JTAG 3 MHz, theo `Initialize_20260618_EN.pdf` trang 42–49)
  - [ ] 5.4c Pi: bật SPI, `spidev.bufsiz=65536`, `python3 pi/kiem_tra_fpga.py` (STATUS) rồi `--n 20` (20 ảnh khớp golden)

## Phần 6 – Raspberry Pi và demo

Chia mục nhỏ sau.
