# 08 – Chạy từ A đến Z, từng bước

← [07_DANH_GIA.md](07_DANH_GIA.md) · [Mục lục](README.md) · [09_PHAN_MEM_PI.md](09_PHAN_MEM_PI.md) →

Lệnh bắt đầu bằng `$` gõ trong terminal Ubuntu (WSL2), **không gõ dấu `$`**. Dòng bắt đầu bằng `#` là chú thích. Cách mở terminal, chạy
nền bằng `nohup`, chống máy ngủ: `docs/huong_dan/HUONG_DAN_MAY_BAN.md`.

Có năm phần. **Làm Phần A trước** (dữ liệu giả, không cần quay video) để chắc máy chạy được toàn bộ quy trình. Phần B làm khi đã có video
thật. Phần C là Raspberry Pi.

| Phần | Việc | Cần gì |
|---|---|---|
| 0 | Lấy code, kiểm tra môi trường | laptop có `~/eda-venv` (PyTorch CPU) như các bài trước |
| A | Chạy toàn bộ trên dữ liệu giả, so với kết quả của Claude | không cần gì thêm |
| P | Dữ liệu tiền Việt công khai, so sánh nhiều kiến trúc | mạng internet (tải khoảng 5 GB) |
| B | Dữ liệu thật: quay, trích khung, huấn luyện, chọn ngưỡng, QAT, xuất | video tự quay |
| C | Raspberry Pi: âm thanh, chạy `fake` rồi `golden` | Pi 5, camera, loa USB |
| D | Chế độ 2: bộ tìm tờ, tính tổng | sau Phần P |

---

## Phần 0 – Lấy code và kiểm tra môi trường

```bash
$ cd ~/projects/lsi-design-contest-2027
$ git status                         # phải "nothing to commit"; nếu có thay đổi thì commit hoặc stash trước
$ git fetch origin
$ git switch class2-money            # lần đầu: tự tạo nhánh theo origin/class2-money
$ git pull                           # lấy bản mới nhất (Claude đẩy lên liên tục)
$ source ~/eda-venv/bin/activate     # dòng lệnh có (eda-venv) ở đầu là đúng
$ cd class2_money
$ python -c "import torch, cv2, PIL, matplotlib; print('torch', torch.__version__)"
```

Nếu báo thiếu thư viện:

```bash
$ pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu   # chỉ khi chưa có torch
$ pip install -r ../requirements.txt
```

Kiểm tra nhanh không cần dữ liệu:

```bash
$ python model/chung/net.py                # phải in: tổng 20,410 tham số, 3,838,976 MAC
$ python pi/doc_so.py                # tự kiểm tra cách đọc số tiếng Việt, phải in "✓ Tất cả đúng"
```

---

## Phần A – Chạy toàn bộ trên dữ liệu giả

Mục đích: chứng minh máy của nhóm chạy được từ đầu đến cuối, và **so với kết quả Claude chạy** (cùng seed 2027). Điểm số trên dữ liệu
giả **không** nói gì về tiền thật.

### A1. Sinh dữ liệu giả và xem

```bash
$ python model/du_lieu/make_synthetic.py     # khoảng 20 giây; tạo ../data/class2_money/synthetic.npz và synthetic_png/
$ python model/chung/data.py               # thống kê; phải thấy 3552 khung, 222 video, "Kiểm tra rò rỉ: KHÔNG CÓ"
$ python model/chung/data.py --save-aug    # ghi figures/so_do/tang_cuong_mau.png, mở xem bằng Windows Explorer
```

Mở ảnh trên Windows: trong Explorer gõ `\\wsl$\Ubuntu\home\<tên user Ubuntu>\projects\lsi-design-contest-2027\class2_money\model\figures`.

### A2. Huấn luyện float

```bash
$ python model/huan_luyen/train.py --sources synthetic --epochs 10     # chạy thử nhanh -> M8_64c
```

Màn hình in mỗi epoch một dòng: loss, độ chính xác train, độ chính xác val, `*lưu` khi val tốt nhất. Cuối cùng:
`✓ Xong M8_64c: đúng val tốt nhất ...`. Muốn chạy đủ 40 epoch thì bỏ `--epochs 10` (chạy nền:
`nohup python -u model/huan_luyen/train.py --sources synthetic > ~/m8.log 2>&1 &`, xem bằng `tail -f ~/m8.log`).

### A3. Chấm và chọn ngưỡng (float)

```bash
$ python model/chung/evaluate.py --run M8_64c --write             # tập val: bảng từng lớp + bảng sau bỏ phiếu
$ python model/danh_gia/chon_nguong.py --run M8_64c --float          # chọn T, K/N trên val
```

### A4. Lượng tử hóa INT8, golden, chọn ngưỡng lại trên số nguyên

```bash
$ python model/luong_tu/quantize.py --run M8_64c                     # PHẢI có dòng "khớp từng bit trên 64 ảnh: CÓ"
$ python model/chung/golden_int.py --run M8_64c                   # độ chính xác số nguyên + khoảng giá trị từng tầng
$ python model/danh_gia/chon_nguong.py --run M8_64c                  # lần này tự dùng golden số nguyên
$ python model/chung/evaluate.py --run M8_64c --int --write
```

### A5. QAT INT8 và INT4

```bash
$ python model/huan_luyen/train.py --qat --wbits 8 --from M8_64c                  # -> M8_64c_q8
$ python model/huan_luyen/train.py --qat --wbits 4 --from M8_64c                  # -> M8_64c_w4
$ python model/huan_luyen/train.py --qat --wbits 4 --first-last 8 --from M8_64c   # -> M8_64c_w4f8
$ python model/luong_tu/quantize.py --run M8_64c --wbits 4                      # PTQ int4 để so -> export_M8_64c_ptq4
$ python model/luong_tu/quantize.py --run M8_64c_q8
$ python model/luong_tu/quantize.py --run M8_64c_w4
$ python model/luong_tu/quantize.py --run M8_64c_w4f8
$ for r in M8_64c_q8 M8_64c_w4 M8_64c_w4f8; do python model/danh_gia/chon_nguong.py --run $r; python model/chung/evaluate.py --run $r --int --write; done
```

QAT lấy số epoch mặc định 12. Thêm `--epochs 4` nếu chỉ muốn chạy thử.

### A6. Xuất cho RTL và thử ảnh

```bash
$ python model/luong_tu/export.py --run M8_64c                       # export_M8_64c/: weights/, testvec/, layers.mem, README.md
$ python model/danh_gia/predict_image.py --run M8_64c --int ../data/class2_money/synthetic_png    # ảnh đã vẽ kết quả ở model/out/
```

### A7. Chạy chương trình Pi ngay trên laptop

```bash
$ python pi/money_reader.py --source ../data/class2_money/synthetic_png --backend golden --run M8_64c --no-sound --frames 300
```

Màn hình in các câu `[LOA] ...` mà thiết bị sẽ nói, rồi bảng thời gian từng khâu.

### A8. So với kết quả của Claude

Mở `model/results.md` của mình và bản trên GitHub (nhánh `class2-money`). Cùng seed nên các con số **thường gần nhau** nhưng có thể không
giống hệt: thứ tự phép cộng số thực khác nhau giữa các máy và phiên bản PyTorch. Ghi bảng so sánh vào `../docs/quan_ly/NHAT_KY.md`.

### A9. Dọn

Kết quả trên dữ liệu giả **không commit**, trừ khi cả nhóm thống nhất. Xóa trước khi làm Phần B:

```bash
$ git status                                   # xem file nào mới
$ git restore model/results.md                 # trả results.md về bản trên nhánh
$ mkdir -p ../_to_delete && mv model/exports/export_M8_64c* figures/huan_luyen/train_M8_64c* figures/nham_lan/confusion_* figures/so_do/risk_* ../_to_delete/ 2>/dev/null
```

(Theo quy ước nhóm: không xóa thẳng, dời vào `_to_delete/` rồi tự xóa.)

---

## Phần P – Dữ liệu công khai và so sánh kiến trúc (làm được ngay, chưa cần quay)

Thêm từ 12/12/2026. Mỗi bước tương ứng một mục trong `../docs/quan_ly/VIEC_CUA_BAN.md`; Claude gửi từng mục trong chat.

### P1. Tải 4 bộ ảnh công khai trên GitHub (mục 1.1)

```bash
$ mkdir -p ~/projects/lsi-design-contest-2027/data/class2_money/raw_public
$ cd ~/projects/lsi-design-contest-2027/data/class2_money/raw_public
$ tai() { git clone -q --depth 1 --filter=blob:none --no-checkout "https://github.com/$1.git" "$2" && git -C "$2" sparse-checkout set --no-cone "$3" && git -C "$2" checkout -q HEAD && du -sh "$2"; }
$ tai anh10010/VND_banknotes_classification_streamlit_app anh10010 '/DATASET/'
$ tai Hoang-1910/yolo_vietnamese_currency hoang1910 '/Money-Detection-1/'
$ tai MonHauVD/nhan_dang_tien_Viet_Nam monhauvd '/Vietnamese Currency.v1i.yolov8/'
$ tai trongdat102/Vietnamese-currency-recognition trongdat102 '/data/'
```

Bộ thứ 5 (Roboflow BlindTrix, cần tài khoản, mục 1.3): tải zip YOLOv8, giải nén vào `raw_public/blindtrix/`.

### P2. Chuyển sang `.npz` (mục 1.2)

```bash
$ cd ~/projects/lsi-design-contest-2027/class2_money
$ python model/du_lieu/prepare_public.py     # 1–2 phút; pub_<bộ>.npz; test = cả bộ hoang1910
$ python model/chung/data.py               # thống kê; "Kiểm tra rò rỉ: KHÔNG CÓ"
$ python model/du_lieu/prepare_multi.py      # ảnh nhiều tờ cho chế độ 2 -> data/class2_money/multi/
```

Số đúng (4 bộ GitHub): train 12.536 / val 2.366 / test 3.939 khung.

### P3. So sánh kiến trúc (mục 1.4, chương 12)

```bash
$ python model/huan_luyen/thi_nghiem.py --list                                         # 12 biến thể
$ nohup python -u model/huan_luyen/thi_nghiem.py --round sang_loc_b --epochs 20 > ~/sang_loc_b.log 2>&1 &
$ tail -f ~/sang_loc_b.log                                                  # Ctrl+C để thôi xem (không dừng chạy)
```

Vòng `sang_loc_a` (8 mạng nhỏ) chạy trên máy Claude, `sang_loc_b` (4 mạng lớn) trên laptop; gộp ở `../docs/ket_qua/so_sanh_kien_truc.md`.

---

## Phần B – Dữ liệu thật

Đọc trước `../docs/thiet_ke/DU_LIEU.md`. Tóm tắt: mỗi mệnh giá ít nhất 6 tờ khác nhau; **phân tờ train/val/test trước khi quay**; video nền nhiều
ngang video tiền; quay nhiều buổi, nhiều nơi.

### B1. Điền danh sách tờ và buổi

Tạo bằng Excel/LibreOffice rồi lưu CSV UTF-8, hoặc gõ thẳng:

```bash
$ D=~/projects/lsi-design-contest-2027/data/class2_money
$ mkdir -p $D/videos/b01
$ nano $D/danh_sach_to.csv
```

```text
menh_gia,ma_to,tap
20000,t01,train
20000,t02,train
20000,t03,train
20000,t04,val
20000,t05,test
20000,t06,test
...
```

```bash
$ nano $D/danh_sach_buoi.csv
```

```text
ma_buoi,tap
b01,train
b02,train
b03,val
b04,test
```

### B2. Chép video và đặt tên đúng

```bash
$ cp /mnt/d/<thư mục video trên Windows>/*.mp4 $D/videos/b01/
$ ls $D/videos/b01 | head
# đúng: 20000_t01_b01_thinh_phang.mp4   nen_x_b01_thang_cho.mp4
```

### B3. Trích khung (4 khung/giây, cắt vuông giữa)

```bash
$ cd ~/projects/lsi-design-contest-2027/class2_money
$ python model/du_lieu/xu_ly_video.py $D/videos            # cả thư mục video; thay cho extract_frames.py cũ (đã gỡ 23/12)
```

`xu_ly_video.py` tự cắt ô vuông giữa khung cho cả video ngang lẫn dọc (xem docstring đầu file).

### B4. Đánh dấu khung không thấy tờ

```bash
$ python model/du_lieu/xem_khung.py $D/frames/b01     # x đánh dấu, n/p qua lại, v sang video kế, q lưu và thoát
```

Cần OpenCV có cửa sổ (`opencv-python`, không phải bản `headless`), giống `label_points.py` của Class 2 cũ.

### B5. Tạo `single.npz` và kiểm tra

```bash
$ python model/du_lieu/prepare_single.py              # lần đầu tự tạo $D/split.csv từ hai file ở B1, in cảnh báo nếu thiếu
$ cat $D/split.csv | head                     # mở xem lại cho chắc
$ python model/chung/data.py                        # mỗi mệnh giá phải có khung ở cả train, val, test; "rò rỉ: KHÔNG CÓ"
```

Quay thêm buổi mới thì chép video vào `videos/b02/`…, trích khung vào `frames/b02/`, **xóa `split.csv`** để script tạo lại, rồi chạy lại
B5. Khi đã có dữ liệu thật, các script tự **bỏ qua** `synthetic.npz`.

### B6. Huấn luyện, so biến thể, chọn ngưỡng

```bash
$ nohup python -u model/huan_luyen/thi_nghiem.py > ~/money_tn.log 2>&1 &     # 5 biến thể, chạy nền
$ tail -f ~/money_tn.log                                            # Ctrl+C để thôi xem (không dừng chương trình)
```

Xong thì xem bảng "So sánh biến thể" trong `model/results.md`, chọn một lượt (giả sử `M8_64c`), rồi làm lại A4–A6 với lượt đó, **không**
có `--sources synthetic`.

### B7. Cổng 27/12: chạy test một lần

Sau khi nhóm đã chốt mô hình, INT8 hay INT4 và ngưỡng (ghi vào `NHAT_KY.md`):

```bash
$ python model/chung/evaluate.py --run <lượt đã chốt> --int --split test --write
```

### B8. Commit

```bash
$ cd ~/projects/lsi-design-contest-2027
$ git add class2_money/model/results.md class2_money/figures/ class2_money/model/exports/export_<lượt đã chốt> class2_money/docs/quan_ly/NHAT_KY.md
$ git status                                  # KHÔNG được thấy data/, checkpoints/, ảnh tiền
$ git commit -m "class2_money: kết quả <lượt> trên dữ liệu thật"
$ git push
```

---

## Phần C – Raspberry Pi

Chi tiết từng file: [09_PHAN_MEM_PI.md](09_PHAN_MEM_PI.md). Cài hệ điều hành, SSH, bật SPI: làm như bước 7 của
[`../docs/huong_dan/HUONG_DAN_MAY_BAN.md`](../docs/huong_dan/HUONG_DAN_MAY_BAN.md).

```bash
# Trên Pi
$ sudo apt install -y python3-numpy python3-pil python3-opencv python3-picamera2
$ git clone -b class2-money https://github.com/UIT-CE-3TL/LSI-DESIGN-CONTEST-2027.git
$ cd LSI-DESIGN-CONTEST-2027/class2_money
$ python3 pi/doc_so.py                                         # tự kiểm tra
$ python3 pi/money_reader.py --source camera --backend fake    # thử camera, máy trạng thái, câu đọc
```

Âm thanh:

1. Ghi âm từng từ theo `../docs/thiet_ke/DU_LIEU.md` mục 6, lưu `.wav` mono 16 kHz vào `data/class2_money/am_thanh/` (trên Pi: thư mục
   `data/class2_money/am_thanh/` ở gốc repo đã clone).
2. `python3 pi/am_thanh.py --kiem-tra` liệt kê file còn thiếu. `python3 pi/am_thanh.py 110000` thử đọc "một trăm mười nghìn đồng".
3. Pi 5 không có cổng 3,5 mm: cắm loa USB, xem tên bằng `aplay -l`, chọn bằng `--audio-device plughw:<số card>,0`.

Chạy mô hình thật trên CPU Pi (cho kết quả giống FPGA):

```bash
# Trên laptop: chép tham số đã xuất sang Pi
$ scp -r class2_money/model/exports/export_M8_64c <user>@<ip-pi>:~/LSI-DESIGN-CONTEST-2027/class2_money/model/
# Trên Pi
$ python3 pi/money_reader.py --source camera --backend golden --run M8_64c --log pi/log.csv
```

Khi đã có bitstream: `--backend spi --spi-mhz 1`, rồi tăng dần; so `(lớp, margin)` với `golden` trên cùng ảnh.

---

## Phần D – Chế độ 2 (nhiều tờ, tính tổng; chương 13)

```bash
$ python model/du_lieu/prepare_multi.py                                   # nếu chưa chạy ở P2
$ python model/du_lieu/make_composite.py                                  # 3.000 ảnh ghép cho train
$ python model/che_do_2/finder.py train                                    # bộ tìm tờ L8_96g, 30 epoch
$ python model/che_do_2/finder.py eval --run L8_96g                        # P/R/F1 tâm tờ, đếm đúng số tờ trên val
$ python model/che_do_2/finder.py show --run L8_96g                        # ảnh kết quả model/out/finder_L8_96g_val.jpg
$ python model/che_do_2/finder.py quantize --run L8_96g                    # int8, kiểm tra khớp từng bit
$ python model/che_do_2/doc_tong.py --finder L8_96g --clf <mạng chốt> --write          # trọn chuỗi, float
$ python model/che_do_2/doc_tong.py --finder L8_96g --clf <mạng chốt> --int --write    # cả hai mạng bằng số nguyên (= FPGA)
```

---

← [07_DANH_GIA.md](07_DANH_GIA.md) · [Mục lục](README.md) · [09_PHAN_MEM_PI.md](09_PHAN_MEM_PI.md) →
