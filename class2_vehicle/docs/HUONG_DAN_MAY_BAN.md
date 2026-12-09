# Hướng dẫn làm trên máy của bạn – Class 2

Tài liệu này liệt kê theo thứ tự những việc bạn tự làm trên laptop (Ubuntu WSL2), trên Windows (Vivado) và trên Raspberry Pi. Lệnh nào bắt đầu bằng `$` thì chạy trong terminal Ubuntu, không gõ dấu `$`.

| Bước | Việc | Thời gian ước lượng |
|---|---|---|
| 0 | Áp dụng bản cập nhật tách repo + Class 2 | 5 phút |
| 1 | Dời checkpoint Class 1, kiểm tra Class 1 còn chạy | 5 phút |
| 2 | Chạy thử Class 2 trên dữ liệu giả | 5–10 phút |
| 3 | Tải COCO, tạo dữ liệu thật đầu tiên | 30–60 phút (phụ thuộc mạng) |
| 4 | Thêm dữ liệu góc trên cao: VisDrone, UVH-26 (tải ngay), bộ Đà Nẵng / ảnh tự chụp khi có | 30 phút – vài giờ |
| 5 | Huấn luyện, đánh giá, chạy loạt thí nghiệm | vài giờ (chạy nền được) |
| 6 | Lượng tử hóa, golden, xuất `.mem`, thử trên ảnh thật | 10 phút |
| 7 | Commit kết quả | 5 phút |
| 8 | Cài đặt Raspberry Pi (khi mượn được thiết bị) | 1 giờ |

---

## Làm việc với nhiều tab terminal

- Mở tab Ubuntu mới: bấm **mũi tên ˅** cạnh dấu `+`, chọn **Ubuntu**. Bấm thẳng dấu `+` có thể mở PowerShell; khi đó gõ `wsl` rồi Enter để vào Ubuntu.
- Ở tab mới, bật môi trường trước: `source ~/eda-venv/bin/activate`.
- Việc chạy lâu (tải dữ liệu, huấn luyện) chạy nền bằng `nohup python -u ... > ~/ten.log 2>&1 &`, xem tiến độ bằng `tail -f ~/ten.log`. `Ctrl+C` chỉ dừng việc xem; việc chạy nền vẫn tiếp tục.
- Không đóng cửa sổ terminal khi còn việc chạy nền; thu nhỏ xuống là được.
- Khi máy ngủ (sleep), mọi việc chạy nền tạm dừng. Muốn máy chạy trong lúc vắng: cắm sạc; Settings → System → Power & battery → khi cắm sạc, "Make my device sleep after" chọn **Never**; nếu muốn gập máy, Control Panel → Power Options → "Choose what closing the lid does", Plugged in chọn **Do nothing**.

## Bước 0 – Áp dụng bản cập nhật

Bản cập nhật gồm 2 commit trong một file patch: (1) dời phần B3c vào `class1_level2/`, (2) thêm `class2_vehicle/`.

1. Tải file patch Claude gửi về máy Windows (thường nằm trong thư mục Downloads).
2. Trong Ubuntu:

   ```bash
   $ cd ~/projects/lsi-design-contest-2027
   $ git status                     # phải báo "nothing to commit, working tree clean"
   $ git pull                       # lấy bản mới nhất trên GitHub
   $ cp /mnt/c/Users/<tên_user_windows>/Downloads/tach_repo_class2.patch ~/
   $ git am ~/tach_repo_class2.patch
   $ git log --oneline -3           # thấy 2 commit mới ở trên cùng
   $ git push
   ```

   - `<tên_user_windows>` là tên thư mục của bạn trong `C:\Users\`.
   - Nếu `git am` báo lỗi: chạy `git am --abort` để trả repo về như cũ, rồi gửi thông báo lỗi cho Claude.

## Bước 1 – Dời checkpoint Class 1 và kiểm tra

Git chỉ dời những file nó quản lý. Thư mục `model/checkpoints/` (trọng số float, nằm trong `.gitignore`) vẫn ở chỗ cũ, nên phải dời tay:

```bash
$ cd ~/projects/lsi-design-contest-2027
$ ls model documentation pi rtl tb 2>/dev/null      # xem thư mục cũ còn sót gì
$ mv model/checkpoints class1_level2/model/          # dời trọng số float của Class 1
$ ls model                                            # còn lại thường chỉ là __pycache__
```

- Nếu thư mục cũ chỉ còn `__pycache__` thì đó là file tạm của Python, xóa hay để đều được.
- Thư mục `data/` (CIFAR, CINIC) **giữ nguyên ở gốc repo**: cả hai hướng dùng chung.

Kiểm tra Class 1 vẫn chạy (kết quả phải giống trước khi tách, accuracy số nguyên 0,8760):

```bash
$ cd ~/projects/lsi-design-contest-2027/class1_level2
$ python model/golden_int.py --arch "B3c_c4x4_128+cinic_ft"
```

Từ giờ, lệnh của Class 1 chạy trong `class1_level2/`, lệnh của Class 2 chạy trong `class2_vehicle/`.

## Bước 2 – Chạy thử Class 2 trên dữ liệu giả

Không cần cài thêm gì, vì `requirements.txt` đã có đủ (numpy, pillow, matplotlib, opencv, PyTorch). Riêng bước gán nhãn video cần thêm `ultralytics` và OpenCV bản có cửa sổ: xem `VIDEO_VA_GAN_NHAN.md` mục 4.

```bash
$ cd ~/projects/lsi-design-contest-2027/class2_vehicle
$ python model/make_synthetic.py                         # data/class2/synthetic.npz, 2.000 ảnh
$ python model/data.py --sources synthetic               # thống kê: số xe mỗi lớp, kích thước, tỉ lệ trùng ô
$ python model/net.py                                     # 15.301 tham số, 7.322.112 MAC
$ python model/train.py --sources synthetic --epochs 10   # F1 val tăng dần, khoảng 0,8 sau 10 epoch
$ python model/evaluate.py --run F8_96g                   # bảng F1 theo lớp và theo góc camera (thêm --merge để thử gộp ô)
$ python model/quantize.py --run F8_96g                   # F1 số nguyên ≈ float; "khớp từng bit: CÓ"
$ python model/export.py --run F8_96g                     # weights/*.mem, testvec/*.mem
$ python pi/vehicle_counter.py --source ../data/class2/synthetic_png --backend golden --run F8_96g --save pi/captures
$ python model/predict_image.py --run F8_96g --int ../data/class2/synthetic_png/khung00.png   # ảnh vẽ chấm ở model/out/
```

Chạy thử xong, **xóa kết quả của dữ liệu giả** để không nhầm với kết quả thật. Lý do: lượt chạy thật cũng có tên `F8_96g`.

```bash
$ mkdir -p _to_delete
$ mv model/export_F8_96g model/checkpoints/F8_96g.pt model/figures/train_F8_96g.png _to_delete/
$ git checkout -- model/results.md      # trả results.md về bản trống ban đầu
$ git status          # không còn thay đổi nào trong class2_vehicle/; xóa thư mục _to_delete khi muốn
```

## Bước 3 – Dữ liệu thật đầu tiên: COCO

COCO có sẵn 4 lớp car, motorcycle, bus, truck, chủ yếu ở góc ngang tầm mắt. Không cần tải cả bộ ảnh 19 GB: chỉ tải file nhãn, script tự tải đúng những ảnh có xe.

```bash
$ mkdir -p ~/projects/lsi-design-contest-2027/data/class2/coco
$ cd ~/projects/lsi-design-contest-2027/data/class2/coco
$ wget http://images.cocodataset.org/annotations/annotations_trainval2017.zip   # khoảng 240 MB
$ unzip annotations_trainval2017.zip          # tạo thư mục annotations/
$ cd ~/projects/lsi-design-contest-2027/class2_vehicle
$ python model/prepare_coco.py --split val2017 --download                      # bộ nhỏ, làm trước
$ python model/prepare_coco.py --split train2017 --download --max-images 6000  # thêm dữ liệu
$ python model/data.py
```

- Ảnh tải về nằm ở `data/class2/coco/val2017/` và `train2017/`. Kết quả là `data/class2/coco_val.npz` và `coco_train.npz`.
- Đang tải mà bị ngắt thì chạy lại đúng lệnh đó: ảnh đã có sẽ được bỏ qua.
- Mở `instances_train2017.json` (khoảng 450 MB) tốn vài GB RAM. Nếu terminal báo `Killed`, có hai cách:
  - Tăng RAM cho WSL: tạo file `C:\Users\<tên>\.wslconfig` với nội dung `[wsl2]` và `memory=8GB`, rồi chạy `wsl --shutdown` trong PowerShell.
  - Hoặc tạm chỉ dùng `val2017`.
- Xem kết quả của `data.py`: dòng "xe quá nhỏ" và "trùng ô". Nếu nhiều xe quá nhỏ ở ảnh 96, thử `python model/data.py --img 128` để so sánh.

## Bước 4 – Thêm dữ liệu góc trên cao

COCO toàn ảnh ngang tầm mắt, trong khi cổng quyết định 21/12 chấm theo góc trên cao. Vì vậy cần thêm dữ liệu góc trên cao càng sớm càng tốt.

### VisDrone (tải được ngay, không cần xin)

Ảnh drone nhìn từ trên cao, có ô tô, xe máy, xe buýt, xe tải. Tải bộ val (82 MB) trước để chạy thử; bộ train (1,55 GB) cho chạy nền.

```bash
$ mkdir -p ~/projects/lsi-design-contest-2027/data/class2/visdrone
$ cd ~/projects/lsi-design-contest-2027/data/class2/visdrone
$ wget -c https://github.com/ultralytics/yolov5/releases/download/v1.0/VisDrone2019-DET-val.zip
$ unzip -q VisDrone2019-DET-val.zip
$ cd ~/projects/lsi-design-contest-2027/class2_vehicle
$ D=../data/class2/visdrone
$ python model/prepare_boxes.py --format visdrone --images $D/VisDrone2019-DET-val/images \
      --labels $D/VisDrone2019-DET-val/annotations --view top --tile 320 --name visdrone_val
$ python model/data.py --sources visdrone_val
```

Bộ train làm tương tự, thêm `--every 4` để giảm RAM:

```bash
$ cd ~/projects/lsi-design-contest-2027/data/class2/visdrone
$ wget -c https://github.com/ultralytics/yolov5/releases/download/v1.0/VisDrone2019-DET-train.zip
$ unzip -q VisDrone2019-DET-train.zip
$ cd ~/projects/lsi-design-contest-2027/class2_vehicle
$ D=../data/class2/visdrone
$ python model/prepare_boxes.py --format visdrone --images $D/VisDrone2019-DET-train/images \
      --labels $D/VisDrone2019-DET-train/annotations --view top --tile 320 --every 4 --name visdrone_train
```

Vì sao có `--tile 320` và `--every 4`: xem mục 1 của [`DU_LIEU.md`](DU_LIEU.md).

### UVH-26 (camera giao thông cố định, Ấn Độ)

Phần val khoảng 18 GB (5.297 ảnh PNG 1920×1080). Kiểm tra chỗ trống trước: `df -h /mnt/d`, cần còn trên 30 GB.

1. Tải (chạy nền, có thể mất vài giờ):

   ```bash
   $ source ~/eda-venv/bin/activate
   $ pip install -U huggingface_hub
   $ cd ~/projects/lsi-design-contest-2027/data/class2
   $ nohup hf download iisc-aim/UVH-26 --repo-type dataset --include "UVH-26-Val/*" --local-dir uvh26 > ~/uvh26.log 2>&1 &
   $ du -sh uvh26                   # xem đã tải bao nhiêu
   ```

2. Chuyển sang `.npz` (khoảng 15–30 phút, trong thư mục `class2_vehicle/`):

   ```bash
   $ U=../data/class2/uvh26/UVH-26-Val
   $ python model/prepare_boxes.py --format coco --images $U/data --ann $U/UVH-26-MV-Val.json \
         --view top --tile 720 --every 2 --group-by image --name uvh26_val
   ```

   - `UVH-26-MV-Val.json` là nhãn lấy theo đa số người gán (Majority Voting).
   - Ảnh nằm trong `data/000/` và `data/001/`; `prepare_boxes.py` tự tìm theo tên file. Ảnh chưa tải xong thì bị bỏ qua.
   - Vì sao `--tile 720`, `--every 2`, `--group-by image`: xem `DU_LIEU.md` mục 1.1.

3. Đọc dòng cuối: số ô vuông, số xe mỗi lớp. Nếu "xe quá nhỏ" trên 20% thì chạy lại với `--tile 540`.

### Bộ CCTV Đà Nẵng (khi xin được)

Xem nhãn thuộc kiểu nào (mỗi ảnh một `.txt` 5 số: **yolo**; mỗi ảnh một `.xml`: **voc**; một `.json` lớn: **coco**), rồi chạy `prepare_boxes.py` với `--format` tương ứng và `--view top`. Nếu số nhóm ở dòng cuối chỉ là 1–2 thì thử `--group-by folder`, hoặc hỏi Claude.

### Video tự quay và video trên mạng (nguồn quan trọng nhất)

Làm theo [`VIDEO_VA_GAN_NHAN.md`](VIDEO_VA_GAN_NHAN.md):
1. Chốt mô tả cảnh demo.
2. Quay hoặc chọn video.
3. Chia video ra 3 phần: huấn luyện, test, demo.
4. Trích khung: `python model/extract_frames.py <video> --out ../data/class2/video_frames/<tên> --every 2`.
5. Gán nhãn tâm xe: `python model/label_points.py ../data/class2/video_frames/<tên>`.
6. Chuyển dữ liệu: `python model/prepare_boxes.py --format csv ...`. Tập test đặt tên bắt đầu bằng `test_`.

## Bước 5 – Huấn luyện, đánh giá, thí nghiệm

```bash
$ cd ~/projects/lsi-design-contest-2027/class2_vehicle
$ python model/train.py --sources coco_val,coco_train,visdrone_val,visdrone_train   # ghi rõ các nguồn
$ python model/evaluate.py --run F8_96g --write
$ python model/thi_nghiem.py --sources coco_val,coco_train,visdrone_val,visdrone_train   # 4 lượt
```

- Bỏ `--sources` thì script dùng **mọi** file `.npz` trong `data/class2/`, kể cả `synthetic`. Vì vậy nên ghi rõ nguồn, hoặc dời `synthetic.npz` đi chỗ khác.
- Chạy lâu thì để chạy nền và ghi log: `nohup python -u model/thi_nghiem.py ... > ~/thi_nghiem.log 2>&1 &`, rồi xem tiến độ bằng `tail -f ~/thi_nghiem.log`. Phải có `-u`, nếu không Python gom chữ lại rồi mới ghi, log sẽ trống rất lâu.
- Kết quả tự ghi vào `model/results.md`; đồ thị ở `model/figures/`.
- **Cổng quyết định 21/12:** xem F1 của ô tô + xe máy ở góc trên cao trong bảng của `evaluate.py`, rồi đối chiếu ngưỡng trong [`LO_TRINH.md`](LO_TRINH.md).

Nếu F1 thấp, có thể thử:

| Dấu hiệu | Thử |
|---|---|
| Recall thấp (sót xe nhiều) | Tăng `--obj-weight 20` hoặc `30` |
| Precision thấp (báo xe thừa) | Giảm `--obj-weight 5`; thêm dữ liệu góc trên cao |
| F1 xe buýt / xe tải thấp, ít mẫu | `--balance` |
| Nhiều xe máy bị gộp | So sánh lượt `F8_128g` với `F8_96g` |
| Muốn biết gộp ô kề nhau giúp hay hại | So `evaluate.py --run <run>` với `evaluate.py --run <run> --merge` |

## Bước 6 – Lượng tử hóa, golden, xuất `.mem`, thử ảnh thật

```bash
$ python model/quantize.py --run F8_96g                 # nếu F1 số nguyên tụt > 2 điểm: thêm --conv1-bits 16
$ python model/golden_int.py --run F8_96g
$ python model/export.py --run F8_96g
$ python model/predict_image.py --run F8_96g --int ~/anh_test/      # ảnh vẽ chấm ở model/out/
$ python model/predict_image.py --run F8_96g --int --roi 300,0,720 anh.jpg   # chỉ xét vùng vuông
```

Mở ảnh kết quả từ Windows: `explorer.exe model/out`.

## Bước 7 – Commit kết quả

| Commit | Không commit |
|---|---|
| `model/results.md`, `model/figures/*.png` | `model/checkpoints/` (đã chặn bằng `.gitignore`) |
| `model/export_<run>/` của mô hình được chọn | `data/` (dataset), `model/out/`, `pi/captures/` |
| Code đã sửa | File `.vcd`, thư mục build của Vivado |

```bash
$ cd ~/projects/lsi-design-contest-2027
$ git add class2_vehicle/model/results.md class2_vehicle/model/figures class2_vehicle/model/export_F8_96g
$ git commit -m "Class 2: kết quả F8_96g trên dữ liệu thật"
$ git push
```

## Bước 8 – Raspberry Pi 5 (khi mượn được)

1. Dùng Raspberry Pi Imager cài **Raspberry Pi OS 64-bit**, bật SSH và Wi-Fi trong phần tùy chọn của Imager.
2. Cắm ZERO7 lên header 40 chân, gắn camera, khởi động, rồi SSH vào Pi.
3. Cài gói. Trên Pi dùng gói của hệ điều hành, **không cần PyTorch**, vì chế độ `golden` chỉ dùng NumPy:

   ```bash
   $ sudo apt update
   $ sudo apt install -y git python3-numpy python3-pil python3-opencv python3-picamera2 python3-spidev
   ```

4. Bật SPI: `sudo raspi-config` → Interface Options → SPI → Enable.
5. Tăng giới hạn một giao dịch SPI (ảnh 96×96 là 9.216 byte, mặc định driver chỉ cho 4.096 byte):

   ```bash
   $ sudo nano /boot/firmware/cmdline.txt     # thêm " spidev.bufsiz=65536" vào CUỐI dòng duy nhất, không xuống dòng
   $ sudo reboot
   $ cat /sys/module/spidev/parameters/bufsiz # phải in 65536
   ```

6. Lấy repo và chạy thử:

   ```bash
   $ git clone https://github.com/UIT-CE-3TL/LSI-DESIGN-CONTEST-2027.git
   $ cd LSI-DESIGN-CONTEST-2027/class2_vehicle
   $ python3 pi/vehicle_counter.py --source camera --backend fake --show                 # thử camera + màn hình
   $ python3 pi/vehicle_counter.py --source camera --backend golden --run F8_96g --show  # mô hình thật trên CPU Pi
   ```

   Chạy bằng `python3` của hệ điều hành, đừng dùng venv: `picamera2` cài qua apt chỉ có trong Python hệ thống.
7. Khi đã có bitstream:
   - Hỏi rõ trạng thái jumper JP9/JP11.
   - Nạp bitstream qua JTAG bằng Vivado Hardware Manager (JTAG clock 3 MHz).
   - Chạy `--backend spi`, bắt đầu với `--spi-mhz 1` rồi tăng dần.

## Bước 9 – Vivado trên Windows (sau khi có RTL)

```bat
:: Vivado 2025.2 Tcl Shell, tại thư mục gốc repo
vivado -mode batch -source vivado/scripts/synth_xc7s25.tcl -tclargs vehicle_top class2_vehicle/rtl
```

Báo cáo nằm trong `reports/` (utilization, timing summary). Đây là báo cáo tổng hợp bắt buộc phải nộp cùng hạn 31/01/2027.

---

## Lỗi thường gặp

| Thông báo | Cách xử lý |
|---|---|
| `Chưa có file .npz nào trong .../data/class2` | Chạy một script chuẩn bị dữ liệu (bước 2–4) |
| `Tập train hoặc val rỗng` | Quá ít nhóm ảnh; thêm dữ liệu hoặc đổi `--group-by` |
| `Killed` khi chạy `prepare_coco.py --split train2017` | Thiếu RAM: tăng RAM cho WSL (bước 3) hoặc dùng `val2017` |
| `FileNotFoundError ... checkpoints/F8_96g.pt` | Chưa huấn luyện lượt đó, hoặc tên lượt sai (`F8_96g` khác `F8_96c`) |
| `OSError: [Errno 90] Message too long` trên Pi | Chưa tăng `spidev.bufsiz` (bước 8.5) |
| `ModuleNotFoundError: picamera2` | Đang chạy trong venv; dùng `python3` hệ thống |
| `TimeoutError: FPGA không báo xong` | Kiểm tra bitstream, dây nối, jumper JP9/JP11, tốc độ SPI |
| `Input/output error` với cả `git`, `tail` | Ổ đĩa chứa WSL đã đầy. Đóng mọi tab Ubuntu, mở PowerShell chạy `wsl --shutdown`, giải phóng ổ hoặc chuyển WSL sang ổ khác (nhóm đã chuyển sang ổ D: ngày 08/12), mở lại Ubuntu và kiểm tra `df -h / /mnt/c /mnt/d`, `git status`, `git fsck --no-dangling` |
| `unzip: command not found` | `sudo apt install -y unzip` |
| `cv2.error ... can't open display` khi chạy `label_points.py` | Cần cửa sổ đồ họa: Windows 11 có sẵn WSLg (chạy `wsl --update` trong PowerShell nếu chưa có) |
| `git push` báo "This repository moved" | `git remote set-url origin https://github.com/UIT-CE-3TL/LSI-DESIGN-CONTEST-2027.git` |
