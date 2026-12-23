# Hướng dẫn từng bước trên máy – Đọc tiền Việt Nam

Lệnh bắt đầu bằng `$` chạy trong terminal Ubuntu (WSL2), không gõ dấu `$`.

**Làm việc với nhiều tab terminal** (chuyển từ tài liệu hướng đếm xe cũ, gỡ khỏi repo 23/12/2026):

- Mở tab Ubuntu mới: bấm **mũi tên ˅** cạnh dấu `+`, chọn **Ubuntu**. Nếu lỡ mở PowerShell thì gõ `wsl` rồi Enter.
- Ở tab mới, bật môi trường trước: `source ~/eda-venv/bin/activate`.
- Việc chạy lâu chạy nền bằng `nohup python -u ... > ~/ten.log 2>&1 &`, xem tiến độ bằng `tail -f ~/ten.log`. `Ctrl+C` chỉ dừng việc xem.
- Máy ngủ thì việc chạy nền tạm dừng: cắm sạc; Settings → System → Power & battery → khi cắm sạc, "Make my device sleep after" chọn **Never**; gập máy: Control Panel → Power Options → "Choose what closing the lid does", Plugged in chọn **Do nothing**.

> **Cập nhật 10/12/2026:** code chế độ 1 đã có. Bản hướng dẫn chi tiết, có giải thích từng lệnh và phần chạy thử trên **dữ liệu giả** (không cần quay video): [`../../documentation/08_CHAY_TU_A_DEN_Z.md`](../../documentation/08_CHAY_TU_A_DEN_Z.md). File này giữ bản tóm tắt.

| Bước | Việc | Làm được khi nào |
|---|---|---|
| 1 | Lấy nhánh `class2-money`, đọc tài liệu, chốt các điểm | Ngay |
| 2 | Chuẩn bị tiền mẫu, quay video đợt 1, ghi âm giọng đọc | Ngay |
| 2b | Chạy thử toàn bộ trên dữ liệu giả (`documentation/08` Phần A) | Ngay |
| 3 | Trích khung, đánh dấu khung, tạo `single.npz` | Khi có video |
| 4 | Huấn luyện `M8`, chạy thí nghiệm, chọn ngưỡng | Khi có video |
| 5 | QAT INT8/INT4, golden, xuất `.mem` | Khi có video |
| 6 | Chế độ 2: ảnh ghép, ảnh thật, `L8` | Sau chế độ 1 (code chưa viết) |
| 7 | Raspberry Pi: cài đặt, âm thanh, chạy `fake` rồi `golden` | Khi mượn được Pi |
| 8 | Vivado và board | Khi có RTL |

## Bước 1 – Lấy nhánh và đọc tài liệu

```bash
$ cd ~/projects/lsi-design-contest-2027
$ git status                       # phải sạch
$ git fetch origin
$ git switch class2-money          # nhánh chứa class2_money/
$ ls class2_money/docs
```

Nếu nhận bản cập nhật dạng file patch thay vì nhánh trên GitHub: chép file vào Ubuntu rồi chạy `git switch -c class2-money` và `git am <file>.patch` (giống bước 0 của Class 2 cũ; lỗi thì `git am --abort`).

Đọc `TONG_QUAN.md`, họp nhóm chốt bảng ở mục 8, ghi quyết định vào `NHAT_KY.md`.

## Bước 2 – Tiền mẫu, quay video, ghi âm

1. Lập `data/class2_money/danh_sach_to.csv` (mẫu ở `DU_LIEU.md` mục 2), dán nhãn giấy nhỏ ghi mã tờ lên bao đựng từng tờ (không dán lên tờ tiền).
2. Phân tờ train/val/test **trước khi quay**.
3. Quay theo `DU_LIEU.md` mục 3, đặt tên đúng quy ước, chép về:

   ```bash
   $ mkdir -p ~/projects/lsi-design-contest-2027/data/class2_money/videos/b01
   $ cp /mnt/d/<thư mục video trên Windows>/*.mp4 ~/projects/lsi-design-contest-2027/data/class2_money/videos/b01/
   ```

4. Ghi âm từng từ (`DU_LIEU.md` mục 6) bằng điện thoại hoặc Audacity, xuất `.wav` mono 16 kHz vào `data/class2_money/am_thanh/`.

## Bước 2b – Chạy thử trên dữ liệu giả

```bash
$ cd ~/projects/lsi-design-contest-2027/class2_money
$ python model/du_lieu/make_synthetic.py && python model/huan_luyen/train.py --sources synthetic --epochs 10
```

Các bước tiếp theo trên dữ liệu giả: `../../documentation/08_CHAY_TU_A_DEN_Z.md` Phần A.

## Bước 3 – Từ video ra dữ liệu chế độ 1

```bash
$ cd ~/projects/lsi-design-contest-2027/class2_money
$ D=../data/class2_money
$ python model/du_lieu/xu_ly_video.py $D/videos            # cả thư mục video; thay cho extract_frames.py cũ (đã gỡ 23/12)
$ python model/du_lieu/xem_khung.py $D/frames/b01            # đánh dấu khung không thấy tờ
$ python model/du_lieu/prepare_single.py                     # đọc $D/split.csv; chưa có thì tự tạo từ danh_sach_to.csv, danh_sach_buoi.csv
$ python model/chung/data.py                                # thống kê: số khung mỗi lớp, mỗi tập, mỗi điều kiện
```

Kiểm tra trong thống kê: mỗi mệnh giá đều có khung ở cả train, val và test; không có mã tờ nào xuất hiện ở hai tập.

## Bước 4 – Huấn luyện và chọn ngưỡng

```bash
$ python model/chung/net.py --arch M8 --img 64                       # 20.410 tham số, 3.838.976 MAC
$ python model/huan_luyen/train.py --arch M8 --img 64                     # lượt M8_64c
$ python model/chung/evaluate.py --run M8_64c --split val --write
$ nohup python -u model/huan_luyen/thi_nghiem.py --only M8_64c,M8_64g,M8_48c,M16_64c > ~/money_tn.log 2>&1 &
$ python model/danh_gia/chon_nguong.py --run M8_64c                     # chọn T, K/N trên val, vẽ risk–coverage
```

- Dấu hiệu và cách thử:

  | Dấu hiệu | Thử |
  |---|---|
  | Nhầm 20.000 ↔ 500.000, 10.000 ↔ 200.000 | So `M8_64c` với `M8_64g`; quay thêm hai cặp này ở chỗ tối |
  | Đọc nhầm khi không có tiền | Thêm video nền khó (giấy, thẻ, quần áo hoa văn); tăng ngưỡng T |
  | Tốt trên val, kém trên tờ mới | Quá ít tờ khác nhau: mượn thêm tờ, không phải quay thêm cùng tờ |
  | Kém khi gấp, nhàu | Quay thêm video gấp, nhàu (tăng cường không mô phỏng được) |

- Chỉ chạy `--split test` khi đã chốt mô hình và ngưỡng (`HUAN_LUYEN_DANH_GIA.md` mục 4.3).

## Bước 5 – QAT, golden, xuất `.mem`

```bash
$ python model/luong_tu/quantize.py --run M8_64c                      # PTQ int8 -> export_M8_64c/
$ python model/huan_luyen/train.py --qat --wbits 8 --from M8_64c          # M8_64c_q8
$ python model/huan_luyen/train.py --qat --wbits 4 --from M8_64c          # M8_64c_w4
$ python model/luong_tu/quantize.py --run M8_64c_w4                   # phải in "khớp từng bit trên 64 ảnh: CÓ"
$ python model/danh_gia/chon_nguong.py --run M8_64c_w4                 # chọn lại ngưỡng trên số nguyên
$ python model/chung/golden_int.py --run M8_64c_w4
$ python model/luong_tu/export.py --run M8_64c_w4
$ python model/danh_gia/predict_image.py --run M8_64c_w4 --int ~/anh_tien/
```

Thêm `--first-last 8` để giữ conv1 và fc ở int8 (`M8_64c_w4f8`); `quantize.py --run M8_64c --wbits 4` cho PTQ int4 (`export_M8_64c_ptq4/`). Điền bảng float / PTQ / QAT INT8 / QAT INT4 (`model_spec.md` mục 5), áp dụng luật chọn INT4.

## Bước 6 – Chế độ 2 (code chưa viết, lệnh dự kiến)

```bash
$ python model/tach_to.py $D/anh_to_phang                     # tách tờ khỏi nền trơn, kiểm tra bằng mắt
$ python model/du_lieu/make_composite.py --n 20000 --out $D/composite.npz
$ python model/label_notes.py $D/test_nhieu_to                 # gán nhãn ảnh nhiều tờ chụp thật
$ python model/huan_luyen/train.py --task loc --arch L8 --img 96          # lượt L8_96g
$ python model/chung/evaluate.py --run M8_64c --loc-run L8_96g --mode2 --sources test_nhieu_to
```

## Bước 7 – Raspberry Pi 5

Cài đặt chung (chuyển từ tài liệu hướng đếm xe cũ):

1. Raspberry Pi Imager cài **Raspberry Pi OS 64-bit**, bật SSH và Wi-Fi trong tùy chọn của Imager.
2. Cắm ZERO7 lên header 40 chân, gắn camera, khởi động, SSH vào Pi.
3. Cài gói của hệ điều hành (**không cần PyTorch**, chế độ `golden` chỉ dùng NumPy):

   ```bash
   $ sudo apt update
   $ sudo apt install -y git python3-numpy python3-pil python3-opencv python3-picamera2 python3-spidev
   ```

4. Bật SPI: `sudo raspi-config` → Interface Options → SPI → Enable.
5. Tăng giới hạn một giao dịch SPI (ảnh 64×64 màu là 12.288 byte, mặc định driver chỉ cho 4.096 byte):

   ```bash
   $ sudo nano /boot/firmware/cmdline.txt     # thêm " spidev.bufsiz=65536" vào CUỐI dòng duy nhất, không xuống dòng
   $ sudo reboot
   $ cat /sys/module/spidev/parameters/bufsiz # phải in 65536
   ```

6. `git clone https://github.com/UIT-CE-3TL/LSI-DESIGN-CONTEST-2027.git`. Chạy bằng `python3` của hệ điều hành, không dùng venv (`picamera2` cài qua apt chỉ có trong Python hệ thống).

Thêm cho đề tài này:

1. Âm thanh: Pi 5 không có cổng 3,5 mm, cắm loa hoặc tai nghe USB (kiểm tra lại khi có thiết bị). Thử: `aplay -l` để thấy thiết bị, `aplay data/.../am_thanh/hai.wav` để nghe.
2. Chép thư mục âm thanh sang Pi (`scp` hoặc USB).
3. Chạy thử theo thứ tự:

   ```bash
   $ cd LSI-DESIGN-CONTEST-2027/class2_money
   $ python3 pi/doc_so.py                                     # tự kiểm tra hàm đọc số
   $ python3 pi/am_thanh.py --kiem-tra                         # liệt kê file âm thanh còn thiếu
   $ python3 pi/money_reader.py --source camera --backend fake
   $ python3 pi/money_reader.py --source camera --backend golden --run M8_64c   # cần model/exports/export_M8_64c/ chép từ laptop
   ```

4. Đo điện: đồng hồ USB-C giữa nguồn và Pi, ghi số watt ở 3 tình huống (chương trình chưa chạy, Chờ, Đọc) vào `NHAT_KY.md`.

## Bước 8 – Vivado và board

```bat
:: Vivado 2025.2 Tcl Shell, tại thư mục gốc repo
vivado -mode batch -source vivado/scripts/synth_xc7s25.tcl -tclargs money_top class2_money/rtl
```

Nạp bitstream qua JTAG (3 MHz) như `docs/hardware.md`. Hỏi trạng thái jumper JP9/JP11 trước khi dùng SPI. Chạy `--backend spi`, bắt đầu `--spi-mhz 1` rồi tăng dần; so `(lớp, margin)` với `golden` trên cùng ảnh.

## Commit gì, không commit gì

| Commit | Không commit |
|---|---|
| Code, tài liệu, `model/results.md`, `figures/so_do/*.png` | `data/` (video, ảnh, `.npz`, âm thanh), `model/checkpoints/` |
| `model/exports/export_<run>/` của mô hình được chọn | Ảnh chụp tiền, log có ảnh, `.vcd`, thư mục build Vivado |

Thư mục `data/`, `**/model/checkpoints/`, `class2_money/model/out/`, `class2_money/pi/captures/`, `class2_money/pi/log*.csv` đã có trong `.gitignore`.
