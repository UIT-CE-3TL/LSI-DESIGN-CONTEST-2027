# Dữ liệu version 1: nguồn, số ảnh, cách chia, giấy phép

Mô hình chốt của version 1 là `M16_64c_ck5_s2_w4f8`, học trên bộ **D5**. File này ghi D5 gồm những gì, từng nguồn một.
Số liệu đếm lại ngày 01/01/2027 từ dữ liệu gốc, khớp với nhật ký lúc huấn luyện.

## 1. Tổng quan

D5 có 7 nguồn: 5 bộ ảnh công khai và 2 bộ video nhóm tự tổ chức quay. "Ảnh" ở đây là ảnh 96×96 đưa vào huấn luyện.

| # | Nguồn | Loại | Train | Val | Test | Tổng |
|---|---|---|---|---|---|---|
| 1 | `anh10010` | công khai | 3.918 | 748 | 0 | 4.666 |
| 2 | `trongdat102` | công khai | 3.065 | 605 | 0 | 3.670 |
| 3 | `monhauvd` | công khai | 5.547 | 1.011 | 0 | 6.558 |
| 4 | `blindtrix` | công khai | 13.374 | 3.805 | 0 | 17.179 |
| 5 | `hoang1910` | công khai | 0 | 0 | 3.939 | 3.939 |
| 6 | `single` (buổi b01, b02) | tự quay | 25.854 | 7.624 | 20.140 | 53.618 |
| 7 | `single_b04` (buổi b04) | tự quay | 2.180 | 0 | 2.245 | 4.425 |
| | **Cộng (D5)** | | **53.938** | **13.793** | **26.324** | **94.055** |

- **Train** để mạng học trọng số. **Val** để chọn bản tốt nhất và chọn ngưỡng. **Test** chỉ để chấm điểm.
- Tập test gồm ba nguồn rất khác nhau, nên luôn báo điểm **riêng từng nguồn**, không dùng một con số gộp.

### 1.1 Dữ liệu đi như thế nào, từ đầu đến cuối

Có hai quy trình. **Quy trình A** chạy trên laptop, làm một lần để có mô hình. **Quy trình B** chạy mỗi khi người dùng giơ tờ tiền trước camera.

#### A. Lúc huấn luyện (laptop)

```mermaid
flowchart TD
    V["143 video tự quay"] --> V1["Lấy 1 trong 3 khung<br/>cắt ô vuông giữa → 256×256"]
    V1 --> V2["Bỏ khung mờ<br/>soát đoạn không có tiền"]
    P["5 bộ ảnh công khai"] --> P1["Webcam: cắt ô vuông giữa<br/>Roboflow: cắt quanh từng tờ + cắt ảnh nền"]
    V2 --> S["Thu về 96×96 màu, gắn nhãn 0–9<br/>94.055 ảnh, lưu file .npz"]
    P1 --> S
    S --> C{"Chia theo tờ, buổi quay,<br/>nhóm ảnh gần trùng"}
    C -->|"Train 53.938"| T["Biến đổi ngẫu nhiên<br/>rồi thu về 64×64"]
    C -->|"Val 13.793"| W["Chỉ thu về 64×64"]
    C -->|"Test 26.324"| X["Chỉ thu về 64×64"]
    T --> H["Học số thực, 40 epoch"]
    H --> Q["Học tiếp với trọng số 4 và 8 bit, 12 epoch"]
    W -->|"chọn epoch tốt nhất"| H
    Q --> G["Xuất số nguyên (golden)"]
    W -->|"chọn ngưỡng an toàn"| N["Ngưỡng T, bỏ phiếu 4/7"]
    G --> N
    N --> E["Chấm điểm trên test"]
    X --> E
    G --> R["Ghi trọng số vào ROM<br/>→ bitstream cho FPGA"]
```

| Bước | Vào | Làm gì | Ra | Code |
|---|---|---|---|---|
| A1 | Video (b04: 1920×1080) | Lấy 1 trong 3 khung, cắt ô vuông giữa, thu nhỏ, bỏ khung mờ | ảnh 256×256 | `xu_ly_video.py` |
| A2 | ảnh 256×256 | Soát đầu, cuối video: đoạn trống đổi nhãn thành nền, khung không chắc thì bỏ | danh sách khung | `soat_dau_cuoi.py` |
| A3 | ảnh công khai | Cắt ô vuông giữa, hoặc cắt quanh từng tờ; lọc ảnh trùng | ảnh vuông | `prepare_public.py` |
| A4 | ảnh vuông | Thu về 96×96, gắn nhãn, gắn tập train/val/test | `.npz` | `prepare_single.py`, `prepare_public.py` |
| A5 | 96×96 | Train: biến đổi ngẫu nhiên rồi thu về 64×64. Val, test: chỉ thu về 64×64 | 64×64×3 | `data.py` |
| A6 | 64×64×3 | Học bằng số thực, giữ epoch tốt nhất trên val | mô hình số thực | `train.py` |
| A7 | mô hình số thực | Dùng 1.000 ảnh train để chọn thang số, rồi học tiếp 12 epoch với trọng số đã làm tròn | mô hình 4/8 bit | `train.py --qat` |
| A8 | mô hình 4/8 bit | Xuất toàn số nguyên. Bản này gọi là **golden**, FPGA phải ra giống từng bit | `qparams.npz` | `quantize.py` |
| A9 | golden + val | Chọn ngưỡng margin T và luật bỏ phiếu | `nguong_theo_lop.json` | `chon_nguong.py`, `kiem_tra_an_toan.py` |
| A10 | golden + test | Chấm điểm | [`KET_QUA_V1.md`](KET_QUA_V1.md) | `chi_so_day_du.py` |
| A11 | golden | Ghi trọng số vào ROM, tổng hợp bằng Vivado | bitstream | `export.py`, Vivado |

**Vì sao lưu 96×96 mà mạng chỉ dùng 64×64:** để train còn chỗ cắt và dịch ngẫu nhiên mà ảnh không bị vỡ.

#### B. Lúc dùng thật (camera → Pi → FPGA → loa)

```mermaid
flowchart TD
    A["Camera Pi<br/>khung 640×480 màu"] --> B{"Pi: có chuyển động?"}
    B -->|"không"| A
    B -->|"có"| C["Pi: cắt ô vuông giữa 480×480"]
    C --> D["Pi: thu về 96×96 → 64×64"]
    D -->|"SPI: 12.288 byte"| E["FPGA: 4 tầng conv + pool, 1 tầng fc"]
    E -->|"SPI: lớp đoán, margin"| F{"Pi: margin ≥ ngưỡng T?"}
    F -->|"không"| G["Ghi là 'không chắc'"]
    F -->|"có"| H["Thêm 1 phiếu cho mệnh giá đó"]
    G --> I{"Pi: đủ 4 trong 7 lần nhìn<br/>cùng một mệnh giá?"}
    H --> I
    I -->|"chưa"| A
    I -->|"đủ"| J["Loa đọc mệnh giá"]
```

| Bước | Ở đâu | Làm gì | Cỡ dữ liệu | Thời gian |
|---|---|---|---|---|
| B1 | Camera | Chụp khung màu | 640×480×3 | |
| B2 | Pi | Lúc chờ chỉ so khung liên tiếp; thấy chuyển động mới chạy mạng | | chưa đo |
| B3 | Pi | Cắt ô vuông giữa | 480×480×3 | chưa đo |
| B4 | Pi | Thu về 96×96 rồi 64×64, cùng hàm với lúc huấn luyện (`preprocess.py`) | 64×64×3 = 12.288 byte | chưa đo |
| B5 | Pi → FPGA | Gửi ảnh qua SPI 4 MHz | 12.288 byte + 1 byte lệnh | khoảng 25 ms, gồm cả nhận kết quả |
| B6 | FPGA | conv1 + pool | 64×64×3 → 32×32×16 | |
| | FPGA | conv2 + pool | → 16×16×32 | |
| | FPGA | conv3 + pool | → 8×8×64 | |
| | FPGA | conv4 + pool | → 4×4×64 = 1.024 số | |
| | FPGA | fc | → 10 điểm, mỗi lớp một điểm | cả B6: **129,2 ms** |
| B7 | FPGA → Pi | Trả lớp điểm cao nhất và margin (điểm nhất trừ điểm nhì) | 9 byte | |
| B8 | Pi | So margin với ngưỡng: T = 2; riêng 1.000 là 2,75, 5.000 là 3,25, 10.000 là 2,5 | | |
| B9 | Pi | Đủ 4 trong 7 lần nhìn gần nhất cùng mệnh giá thì mới đọc; tờ rời khung mới đọc lại | | ít nhất 4 lần nhìn |
| B10 | Loa | Đọc mệnh giá. Là nền thì im lặng; nhìn lâu không quyết được thì nói "chưa rõ, đưa lại gần". Giọng đọc đang ở nhánh `class2-giong-doc-ai`, **chưa gộp, chưa thử trên board** | | |

B5 + B6 + B7 đo trên board là **154,1 ms** mỗi ảnh. Thời gian cả chuỗi từ camera tới loa chưa đo.

#### C. Hai quy trình phải khớp nhau ở đâu

- **Cắt và thu nhỏ:** Pi dùng đúng file `preprocess.py` của lúc huấn luyện, nên ảnh vào mạng cùng kiểu với val và test.
- **Phép tính:** FPGA khớp golden từng bit (20/20 ảnh trên board).
- **Chưa khớp:** dữ liệu quay bằng iPhone, còn máy thật dùng camera Pi, nên màu và độ sáng khác nhau. Ngoài ra ảnh video đi qua thêm một bước 256×256, còn Pi thu thẳng từ 480×480. Version 2 quay bằng chính camera Pi để bớt khác biệt này.

## 2. Năm bộ công khai: lấy ở đâu, có được dùng không

| Bộ | Link gốc | Tác giả | Giấy phép | Được dùng? | Cần xin phép? |
|---|---|---|---|---|---|
| `anh10010` | [GitHub](https://github.com/anh10010/VND_banknotes_classification_streamlit_app) (commit `7a4434c`, 17/01/2022) | Nguyen Duc Anh (theo README) | **Không ghi** | Chưa rõ: không ghi giấy phép thì mặc định tác giả giữ mọi quyền | **Cần** |
| `trongdat102` | [GitHub](https://github.com/trongdat102/Vietnamese-currency-recognition) (commit `dc4c8e8`, 27/08/2024) | tài khoản `trongdat102` | **Không ghi** | Như trên | **Cần** |
| `monhauvd` | [GitHub](https://github.com/MonHauVD/nhan_dang_tien_Viet_Nam) (commit `990c366`), bản xuất [Roboflow](https://app.roboflow.com/vnm-money-currency/vietnamese-currency-lgi9i-4z7kn/1) v1, 25/10/2026 | Nhóm 08, lớp M26CQKH02-B (theo README) | CC BY 4.0 (ghi trong `data.yaml`) | Được | Không, phải ghi nguồn |
| `blindtrix` | [Roboflow](https://universe.roboflow.com/blindtrix/money_vn_regconization-2-cumhs) "Money_VN_Regconization 2" v2, 16/10/2025 | workspace `blindtrix` | CC BY 4.0 (ghi trong `README.dataset.txt`) | Được | Không, phải ghi nguồn |
| `hoang1910` | [GitHub](https://github.com/Hoang-1910/yolo_vietnamese_currency) (commit `f1e7a3d`), bản xuất [Roboflow](https://universe.roboflow.com/computer-vision-dnzsz/money-detection-p9q1b) "Money Detection" v1, 25/10/2025 | workspace `computer-vision-dnzsz` | CC BY 4.0 (ghi trong `README.dataset.txt`) | Được | Không, phải ghi nguồn |

Điều cần nói thẳng khi bị hỏi:

- **6.983 ảnh train (12,9 % của D5) đến từ hai bộ chưa có giấy phép.** Nhóm chỉ dùng để thí nghiệm nội bộ, không đăng lại ảnh. Cách xử lý ở
  version 2: gửi thư xin phép (`docs/version2/THU_XIN_PHEP.md`); tới 10/01 chưa có trả lời thì huấn luyện lại không dùng hai bộ này.
- Giấy phép CC BY 4.0 do người đăng tự khai. README của `monhauvd` ghi họ gom thêm từ bốn nguồn khác (Roboflow `first-qkz37`, GitHub `vietanhdev/tien-giay-vn`,
  Kaggle `huyphmnguyenthanh`, Roboflow `bao-vu`), nên có khả năng ảnh trùng nguồn với bộ khác.
- CC BY 4.0 cho dùng, kể cả sửa đổi, với điều kiện ghi tên tác giả, link, giấy phép và nói rõ đã chỉnh sửa. Câu ghi nguồn soạn sẵn ở mục 8.

## 3. Từ ảnh gốc tới ảnh huấn luyện của từng bộ công khai

| Bộ | File ảnh gốc | Ảnh gốc giữ lại | Nhóm gần trùng | Ảnh 96×96 | Vì sao số cuối khác số đầu |
|---|---|---|---|---|---|
| `anh10010` | 5.210 | 4.666 | 89 khối | 4.666 | Bỏ 544 khung nằm sát ranh giới train/val (khung liền nhau gần giống hệt) |
| `trongdat102` | 4.102 | 3.670 | 70 khối | 3.670 | Bỏ 432 khung sát ranh giới |
| `monhauvd` | 2.194 | 2.192 | 971 | 6.558 | Bỏ 2 ảnh trùng tập test; một ảnh có nhiều tờ, mỗi tờ cắt thành một ảnh, thêm ảnh nền |
| `blindtrix` | 10.116 | 10.116 | 2.867 | 17.179 | 10.116 file là bản Roboflow đã nhân lên từ 4.030 ảnh chụp; cắt từng tờ + ảnh nền |
| `hoang1910` | 3.086 | 3.086 | 770 | 3.939 | 3.086 file là bản Roboflow đã nhân lên từ 1.348 ảnh chụp; cắt từng tờ + ảnh nền |

- **Cách cắt.** Bộ webcam (`anh10010`, `trongdat102`): lấy ô vuông giữa khung. Bộ Roboflow: lấy ô vuông quanh khung bao, cạnh bằng 1,15 lần cạnh dài của tờ.
- **Ảnh nền** của bộ Roboflow: một ô vuông ngẫu nhiên không đè lên tờ nào (phần đè tối đa 5 %).
- **Cách chia.** Chia theo **nhóm**, không chia từng ảnh. Bộ webcam: mỗi khối 60 khung liền nhau là một nhóm, cứ 5 khối thì khối thứ 3 vào val.
  Bộ Roboflow: các bản nhân lên của cùng một ảnh và các ảnh gần trùng (mã băm lệch ≤ 4/64 bit) vào cùng một nhóm, khoảng 20 % số nhóm vào val.
- **`hoang1910` để riêng hoàn toàn làm test**, mô hình chưa từng học.
- **Hạn chế của tập test này:** 3.939 ảnh test chỉ xuất phát từ 1.348 ảnh chụp thật, và có bản bị lật ngang. Cỡ mẫu độc lập vì vậy nhỏ hơn con số 3.939.

Code: [`model/du_lieu/prepare_public.py`](../../model/du_lieu/prepare_public.py).

## 4. Từng nguồn có bao nhiêu ảnh mỗi mệnh giá

| Nguồn | Tập | nền | 1.000 | 2.000 | 5.000 | 10.000 | 20.000 | 50.000 | 100.000 | 200.000 | 500.000 | Tổng |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `anh10010` | train | 0 | 505 | 224 | 363 | 557 | 409 | 434 | 375 | 485 | 566 | 3.918 |
| `anh10010` | val | 0 | 88 | 44 | 88 | 88 | 88 | 88 | 88 | 88 | 88 | 748 |
| `trongdat102` | train | 784 | 0 | 0 | 0 | 784 | 713 | 784 | 0 | 0 | 0 | 3.065 |
| `trongdat102` | val | 144 | 0 | 0 | 0 | 176 | 132 | 153 | 0 | 0 | 0 | 605 |
| `monhauvd` | train | 930 | 530 | 525 | 530 | 522 | 502 | 511 | 505 | 504 | 488 | 5.547 |
| `monhauvd` | val | 174 | 70 | 80 | 77 | 87 | 101 | 109 | 104 | 98 | 111 | 1.011 |
| `blindtrix` | train | 1.479 | 1.209 | 1.320 | 1.269 | 1.345 | 1.362 | 1.306 | 1.298 | 1.439 | 1.347 | 13.374 |
| `blindtrix` | val | 394 | 405 | 347 | 325 | 391 | 433 | 367 | 356 | 389 | 398 | 3.805 |
| `hoang1910` | test | 847 | 362 | 329 | 340 | 343 | 336 | 339 | 349 | 343 | 351 | 3.939 |
| `single` | train | 922 | 2.685 | 2.923 | 2.815 | 2.649 | 2.608 | 2.639 | 2.494 | 2.621 | 3.498 | 25.854 |
| `single` | val | 388 | 715 | 720 | 745 | 755 | 744 | 796 | 760 | 758 | 1.243 | 7.624 |
| `single` | test | 829 | 2.214 | 2.053 | 2.138 | 2.189 | 1.772 | 2.171 | 2.210 | 2.315 | 2.249 | 20.140 |
| `single_b04` | train | 196 | 243 | 251 | **0** | 223 | 248 | 241 | 278 | 268 | 232 | 2.180 |
| `single_b04` | test | 126 | 258 | 239 | 212 | 261 | 249 | 229 | 251 | 205 | 215 | 2.245 |

Số ảnh các lớp không đều nhau; khi huấn luyện mỗi lô lấy khoảng 25 % ảnh nền, phần còn lại chia đều 9 mệnh giá.

## 5. Video tự quay

**Tổng cộng 143 video** (124 video b01/b02 + 19 video b04).

Ghi chú: trên Drive có 144 file, vì một video bị tải lên hai lần dưới hai tên (`20000_t05_b02_thang_bep` giống hệt `20000_t06_b02_thang_bep`). Bản thừa không dùng và không tính.

### 5.1 Quay như thế nào

| | b01 | b02 | b04 |
|---|---|---|---|
| Ngày | 13/12/2026 | 13/12/2026 | 19/12/2026 |
| Người quay | Thắng | Thắng | Dương Gia Thịnh |
| Nơi quay | nhà: tường hơi tối, ghế, chỗ tối | nhà: bếp, ban công | tường trơn một màu + đèn cố định |
| Máy quay | iPhone của Thắng, đặt cố định ngang ngực; bản gốc nay chỉ còn trên Google Drive | như b01 | iPhone 14 Plus (đọc từ file video), đặt cố định |
| Định dạng | video MOV, 30 khung/giây (suy ra như b02) | video MOV; bếp 30 khung/giây, **ban công nhiều khả năng 60 khung/giây** (19 video, suy từ số khung và dung lượng, chưa đọc trực tiếp từ file) | 1920×1080, 30 khung/giây, HEVC |
| Cách đưa tờ | cầm tay, lật khá nhanh, 30–40 giây | như b01 | cách camera 25–30 cm, giữ yên 3 giây mỗi mặt, 21–30 giây |
| Số tờ | `t01`–`t04`, mỗi mã đủ 9 mệnh giá | `t05`, `t06`, đủ 9 mệnh giá | `t07` đủ 9 mệnh giá, `t08` thiếu 5.000 |
| Dung lượng | b01 + b02: 29,9 GB (tính cả file thừa) | | 0,49 GB |

Mỗi video chỉ có **một tờ**, nên nhãn lấy thẳng từ tên file, ví dụ `20000_t03_b01_thang_ghe` = tờ 20.000 số 3, buổi b01, người quay Thắng, cảnh ghế.
Hướng dẫn đã gửi người quay b04: [`HUONG_DAN_QUAY_TIEN_cho_ban.txt`](../huong_dan/HUONG_DAN_QUAY_TIEN_cho_ban.txt).

### 5.2 Mỗi buổi bao nhiêu video, vào tập nào

| Buổi | Tờ / loại | Cảnh | Số video | Tập |
|---|---|---|---|---|
| b01 | `t01` | tường 9, chỗ tối 9, ghế 9 | 27 | train |
| b01 | `t02` | tường 9, ghế 9, chỗ tối 1 | 19 | train |
| b01 | `t03` | tường 9, ghế 9, chỗ tối 1 | 19 | train |
| b01 | `t04` | tường 9, ghế 9, chỗ tối 1 | 19 | **val** |
| b01 | nền (không có tiền) | tường 1, chỗ tối 1 | 2 | train |
| b01 | nền | ghế 1 | 1 | **val** |
| b02 | `t05` | bếp 8 (thiếu 20.000), ban công 9 | 17 | **test** |
| b02 | `t06` | bếp 9, ban công 9 | 18 | **test** |
| b02 | nền | bếp 1, ban công 1 | 2 | **test** |
| b04 | `t07` (trừ 5.000) | tường + đèn cố định | 8 | train |
| b04 | `t08` và tờ 5.000 `t07` | tường + đèn cố định | 9 | **test** |
| b04 | nền | tường trống | 1 | train |
| b04 | nền | bàn tay không cầm gì | 1 | **test** |
| | | **Cộng** | **143** | |

Chia theo **tờ tiền** và theo **buổi quay**: một tờ chỉ nằm trong một tập. Khung liền nhau của một video gần giống hệt nhau, nên nếu chia ngẫu nhiên
từng khung thì mô hình "nhìn thấy" ảnh test lúc học và điểm sẽ cao ảo.

Danh sách 124 video b01/b02 (và 1 file thừa): [`DANH_SACH_VIDEO_B01_B02.md`](DANH_SACH_VIDEO_B01_B02.md).

### 5.3 Từ video ra ảnh

| Bước | Làm gì | Code |
|---|---|---|
| 1 | Cứ 3 khung lấy 1 khung (video 30 khung/giây → 10 ảnh/giây; video 60 khung/giây → 20 ảnh/giây) | `xu_ly_video.py --step 3` |
| 2 | Cắt ô vuông ở giữa khung, thu về 256×256 | như trên |
| 3 | Bỏ khung mờ: độ nét (phương sai Laplacian) < max(8; 25 % trung vị của chính video đó) | như trên |
| 4 | Xử lý đoạn không có tờ tiền: xem ngay dưới bảng | `soat_dau_cuoi.py` |
| 5 | Chia tập theo tờ và buổi, thu về 96×96, đóng gói `.npz` | `tao_danh_sach.py`, `prepare_single.py` |
| 6 | Lúc đưa vào mạng thu về 64×64 | `preprocess.py` |

**Ví dụ một video 30 giây, 30 khung/giây:** 900 khung → lấy 1 trong 3 → 300 khung → bỏ khung mờ → soát đầu, cuối → khoảng 300 ảnh, nhãn lấy từ tên file.

**Đoạn không có tờ tiền trong video có tiền.** Nhãn lấy theo tên video, nên nếu để nguyên thì cảnh trống cũng mang nhãn "20.000" và dạy mạng đọc ra tiền khi không có tiền. Cách xử lý:

- Với mỗi video, `soat_dau_cuoi.py --ve` ghép 12 ô đầu và 12 ô cuối (cách nhau 5 khung, có in số thứ tự) thành một hàng ảnh. Claude xem từng hàng, ghi vị trí đầu tiên và cuối cùng còn thấy tờ vào `model/ket_qua/cat_dau_cuoi.csv`; `--ghi` đổi nhãn theo bảng đó. Nhóm chưa soát lại độc lập.
- Ví dụ `100000_t01_b01_thang_ghe` có 418 khung, ô cuối cùng còn thấy tờ là 407, ô sau đó (412) đã trống: khung 0–407 giữ nhãn 100.000, khung 408–411 bỏ, khung 412–417 đổi thành nền.
- Trước đó có thử cho mạng tự đánh dấu nhưng không dùng: mạng lúc ấy chỉ đọc đúng khoảng 40 % khung của camera nhóm, nên vừa bỏ sót vừa đánh dấu nhầm.
- Đoạn chắc chắn trống: **đổi nhãn thành "nền"**, vẫn giữ (320 ảnh, từ 43 video).
- Vài khung chuyển tiếp, không chắc có tờ hay không: **bỏ** (180 khung).
- Ngoài ra có 7 video chỉ quay nền (b01, b02: 5; b04: 2).
- **Hạn chế:** chỉ soát đầu và cuối, không soát từng khung ở giữa. Nếu giữa video tờ tiền bị che hoặc ra khỏi khung thì ảnh đó vẫn mang nhãn tiền.

**Vì sao không lấy hết khung.** Hai khung liền nhau chỉ cách 1/30 giây nên gần như giống hệt; lấy cả ba thì số ảnh tăng khoảng 3 lần nhưng thông tin mới rất ít, trong khi huấn luyện lâu hơn khoảng 3 lần.
Lấy thưa quá thì mất các góc nghiêng khi tờ tiền đang lật. Mức 3 là lựa chọn ban đầu, nhóm chưa so sánh với mức khác.

| | b01 + b02 | b04 |
|---|---|---|
| Khung lấy (1 trong 3) | 54.210 | 4.686 |
| Bỏ vì mờ | 42 (0,1 %) | 261 (5,6 %) |
| Còn lại | 54.168 | 4.425 |
| Bỏ video trùng `20000_t05_b02_thang_bep` | 370 | 0 |
| Bỏ khung chuyển tiếp | 180 | 0 |
| Đổi nhãn thành nền (vẫn giữ) | 320 | 0 |
| **Ảnh dùng** | **53.618** | **4.425** |

### 5.4 Số ảnh theo cảnh

| Buổi | Cảnh | Tập | Ảnh (gồm cả nền) |
|---|---|---|---|
| b01 | tường, ghế, chỗ tối (`t01`–`t03`) | train | 25.854 |
| b01 | ghế (`t04` + video nền) | val | 3.858 |
| b01 | tường (`t04`) | val | 3.341 |
| b01 | chỗ tối (`t04`) | val | 425 |
| b02 | ban công | test | 13.407 |
| b02 | bếp | test | 6.733 |
| b04 | tường + đèn cố định | train / test | 1.984 / 2.119 |
| b04 | tường trống / bàn tay | train / test | 196 / 126 |

### 5.5 Từng video của buổi b04

| Video | Tập | Giây | Khung gốc | Lấy 1/3 | Bỏ vì mờ | Ảnh dùng |
|---|---|---|---|---|---|---|
| `nen_x_b04_ban_trong` | train | 20,6 | 618 | 206 | 10 | 196 |
| `nen_x_b04_ban_trongtay` | test | 19,9 | 597 | 199 | 73 | 126 |
| `1000_t07_b04_ban_codinh` | train | 24,3 | 731 | 244 | 1 | 243 |
| `1000_t08_b04_ban_codinh` | test | 25,8 | 776 | 259 | 1 | 258 |
| `2000_t07_b04_ban_codinh` | train | 26,0 | 782 | 261 | 10 | 251 |
| `2000_t08_b04_ban_codinh` | test | 24,8 | 746 | 249 | 10 | 239 |
| `5000_t07_b04_ban_codinh` | test | 21,5 | 647 | 216 | 4 | 212 |
| `10000_t07_b04_ban_codinh` | train | 23,7 | 711 | 237 | 14 | 223 |
| `10000_t08_b04_ban_codinh` | test | 26,5 | 797 | 266 | 5 | 261 |
| `20000_t07_b04_ban_codinh` | train | 26,0 | 781 | 261 | 13 | 248 |
| `20000_t08_b04_ban_codinh` | test | 25,9 | 778 | 260 | 11 | 249 |
| `50000_t07_b04_ban_codinh` | train | 25,4 | 763 | 255 | 14 | 241 |
| `50000_t08_b04_ban_codinh` | test | 23,6 | 709 | 237 | 8 | 229 |
| `100000_t07_b04_ban_codinh` | train | 29,5 | 885 | 295 | 17 | 278 |
| `100000_t08_b04_ban_codinh` | test | 26,3 | 789 | 263 | 12 | 251 |
| `200000_t07_b04_ban_codinh` | train | 28,0 | 842 | 281 | 13 | 268 |
| `200000_t08_b04_ban_codinh` | test | 22,0 | 662 | 221 | 16 | 205 |
| `500000_t07_b04_ban_codinh` | train | 23,6 | 708 | 236 | 4 | 232 |
| `500000_t08_b04_ban_codinh` | test | 23,9 | 718 | 240 | 25 | 215 |
| **Cộng 19 video** | | | **14.040** | **4.686** | **261** | **4.425** |

### 5.6 Lúc huấn luyện: train làm khó, val và test giữ nguyên

Áp dụng cho cả ảnh công khai và ảnh tự quay. Code: `augment` trong [`model/chung/data.py`](../../model/chung/data.py).

| | Train | Val, test |
|---|---|---|
| Biến đổi ngẫu nhiên | Có, mỗi lần đưa vào mạng một kiểu khác | **Không** |
| Xử lý | biến đổi rồi thu về 64×64 | chỉ thu 96×96 về 64×64, đúng như Pi làm lúc chạy thật |
| Lấy mẫu | mỗi lô khoảng 25 % nền, còn lại chia đều 9 mệnh giá | mỗi ảnh đúng một lần |

| Phép biến đổi trên train | Mức | Mô phỏng điều gì |
|---|---|---|
| Xoay | góc bất kỳ 0–360° | giơ tờ không thẳng, lộn ngược |
| Cắt, dịch | giữ 55–100 % cạnh, dịch ±12 % | tờ gần, xa, lệch khung |
| Nghiêng phối cảnh | 4 góc lệch ±10 % | tờ không song song với camera |
| Độ sáng, tương phản, gamma | sáng ×0,45–1,4; tương phản ×0,7–1,3; gamma 0,7–1,4 | chỗ tối, chỗ nắng |
| Lệch màu, bão hòa | mỗi kênh màu ×0,78–1,28; bão hòa ×0,6–1,3 | đèn vàng, đèn trắng, camera khác nhau |
| Vệt lóa | 25 % số lần | tiền polymer phản sáng |
| Che một phần | 30 % số lần | ngón tay |
| Mờ | 30 % số lần | tay rung |
| Nhiễu hạt | 50 % số lần | camera rẻ, thiếu sáng |
| Nén JPEG | 30 % số lần | ảnh từ camera bị nén |

- **Không lật ngang (lật gương):** camera thật không bao giờ thấy chữ bị ngược gương. Riêng một số ảnh trong các bộ Roboflow đã bị người đăng lật hoặc đổi màu sẵn.
- **Không sinh thêm file.** Phép biến đổi làm trực tiếp lúc huấn luyện, nên số 94.055 là ảnh trước khi biến đổi. Mô hình chốt học 40 epoch rồi tinh chỉnh 12 epoch, mỗi epoch thấy một phiên bản khác của ảnh.
- **Vì sao val, test giữ nguyên:** để điểm phản ánh ảnh camera thật và lần nào chấm cũng ra cùng kết quả.

![Ảnh gốc và 6 lần biến đổi](../../figures/so_do/tang_cuong_that.png)

*Cột đầu: ảnh gốc 64×64. Các cột sau: cùng ảnh đó sau biến đổi. Ảnh từ bộ "Vietnamese Currency" (vnm-money-currency, CC BY 4.0), đã cắt và thu nhỏ.*

## 6. Hạn chế của dữ liệu version 1

| Hạn chế | Ảnh hưởng | Version 2 sửa thế nào |
|---|---|---|
| Không có ảnh nào chụp bằng **camera Pi**, trong khi demo dùng camera Pi | Demo 29/12: tờ 2.000 và 5.000 khó đọc, hay nhầm | Quay buổi b05 bằng chính camera Pi |
| b04 cháy sáng: 46,7 % điểm ảnh ≥ 250 (b01/b02: 15,6 %) | Màu nhạt, dễ nhầm cặp cùng tông | Khóa phơi sáng |
| b01/b02 cùng một nhà, một người, một ngày | Điểm val lạc quan | Thêm người quay, thêm nơi quay |
| Cảnh chuẩn b04 mỗi mệnh giá chỉ 1 tờ test, không có val riêng | Cỡ mẫu nhỏ (48 lần giơ tờ) | Thêm tờ, thêm val |
| 5.000 không có trong train của b04 | Kết quả 5.000 trên b04 là phép thử khó hơn | Mượn thêm tờ 5.000 |
| Hai bộ không ghi giấy phép | Rủi ro bản quyền | Xin phép hoặc bỏ |
| Ảnh nền cắt từ bộ `monhauvd` còn lẫn tờ tiền nhỏ: 75/930 ảnh train và 20/174 ảnh val thấy hơn nửa một tờ (phát hiện 02/01/2027) | Dạy mạng rằng tờ nhỏ ở xa là nền. Do `bg_square` chỉ giới hạn phần đè ≤ 5 % diện tích ô. Tập test `hoang1910` không bị (0/847); `blindtrix` chưa đếm | Cắt lại ảnh nền, không cho dính tờ nào |

## 7. Chạy lại để tự kiểm tra

```bash
# trên laptop (WSL), trong class2_money/
python model/du_lieu/thong_ke_du_lieu.py --ten v1
```

Ra `docs/ket_qua/thong_ke_du_lieu_v1.md` (đủ 7 nguồn, từng mệnh giá) và `model/ket_qua/thong_ke_video_v1.csv` (số khung từng video).
Đã chạy trên laptop ngày 01/01/2027: tổng **94.055 ảnh**, khớp nhật ký. Sáu nguồn còn được đếm độc lập trên máy ảo và khớp; riêng b01/b02 chỉ đếm trên laptop. Xem [`thong_ke_du_lieu_v1.md`](../ket_qua/thong_ke_du_lieu_v1.md) (mục 4 có số khung của từng video).

## 8. Câu ghi nguồn dùng trong báo cáo

> This work uses the following datasets under CC BY 4.0, cropped and resized by the authors: "Money_VN_Regconization 2" (v2) by blindtrix,
> "Money Detection" (v1) by computer-vision-dnzsz, and "Vietnamese Currency" (v1) by vnm-money-currency, all via Roboflow.
