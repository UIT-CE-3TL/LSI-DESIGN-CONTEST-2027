# Kiến trúc 5: E3d – 5 conv hẹp hơn, sâu hơn (`E3d_deep5+cinic60_kdft`)

← [07_ARCHITECTURE_4_E2.md](07_ARCHITECTURE_4_E2.md) · [Mục lục](README.md)

| Thông tin | Giá trị |
|---|---|
| Mã trong dự án | **E3d** – Thử nghiệm mới (5 conv) |
| Tên lượt chạy cuối (checkpoint, thư mục export) | `E3d_deep5+cinic60_kdft` |
| File định nghĩa | `model/net.py` – lớp `VGGLite` (dòng 75–94), cấu hình ở dòng 69 |
| Lệnh tạo ra mô hình | `model/kiem_chung.py` – `MODELS["E3d"]` (dòng 87–95) |
| Số tầng conv / Linear | 5 / 1 |
| Tham số (sau gộp BN) | 147.524 |
| MAC / ảnh | 11.582.464 |
| Trọng số thật trên FPGA | 145,6 KB (BRAM ước lượng ~76%) |
| **Test số nguyên (= FPGA)** | **90,25%** |
| Test float | 90,20% |
| Thời gian huấn luyện (laptop) | 96,2 phút (chưa tính mạng thầy E) |

Mọi số trong file này được tính từ chính code trên nhánh `main` hoặc đọc từ file kết quả đã commit (`model/results.md`,
`model/exports/export_E3d_deep5+cinic60_kdft/qparams.json`). Các kết quả là số chạy thật trên laptop
`LAPTOP-2RM30BH4` của nhóm (`model/kiem_chung_log.json`).

---

## 1. Ý tưởng thiết kế

**Ý tưởng.** "Sâu hơn nhưng hẹp hơn": 5 conv (24 → 48 → 64 → 64 → 112). Hai tầng đầu hẹp hơn E2 (24/48 thay vì 32/64)
để bớt phép tính ở độ phân giải cao; dồn **ba conv liền nhau ở 8×8** (64, 64, 112) để tăng độ sâu, nơi mỗi conv rẻ.
Chú thích `model/net.py` dòng 67–69: họ E3 nhằm *"giữ tốc độ ~E2_lite, trọng số ≤ ~150 KB"*.

**Mục tiêu.** Đạt ~90% với **ít phép tính nhất** trong nhóm ~90% và vẫn vừa ngân sách bộ nhớ.

**Đặc điểm nổi bật.**
- 5 tầng conv (nhiều nhất), 147.524 tham số (nhiều nhất), nhưng 11,6 triệu MAC (ít hơn E2 9%, ít hơn E 41%).
- Trường tiếp nhận cuối 38 pixel – lớn nhất (bằng B3c), > 32 nên mỗi điểm cuối "nhìn" được cả ảnh.
- Lần huấn luyện đầu tiên của kiến trúc này chính là lần kiểm chứng trên laptop (không có số cloud để so,
  `docs/so_sanh_5_mo_hinh.md`).
- Huấn luyện như E2: `+cinic60` (60 epoch) → `_kdft` (15 epoch + thầy E).

---

## 2. Phân tích cấu trúc mạng

![Sơ đồ kiến trúc E3d](assets/architecture_diagrams/arch5_E3d.svg)

### 2.1. Luồng dữ liệu từ Input đến Output

```text
Input 3×32×32 (pixel/256)
→ conv1: Conv 3×3, 3→24, stride 1, padding 1   → 24×32×32
→ BatchNorm2d(24)   → ReLU
→ MaxPool 2×2, stride 2   → 24×16×16
→ conv2: Conv 3×3, 24→48, stride 1, padding 1   → 48×16×16
→ BatchNorm2d(48)   → ReLU
→ MaxPool 2×2, stride 2   → 48×8×8
→ conv3: Conv 3×3, 48→64, stride 1, padding 1   → 64×8×8
→ BatchNorm2d(64)   → ReLU
   (không MaxPool – giữ nguyên kích thước)
→ conv4: Conv 3×3, 64→64, stride 1, padding 1   → 64×8×8
→ BatchNorm2d(64)   → ReLU
   (không MaxPool – giữ nguyên kích thước)
→ conv5: Conv 3×3, 64→112, stride 1, padding 1   → 112×8×8
→ BatchNorm2d(112)   → ReLU
→ MaxPool 2×2, stride 2   → 112×4×4
→ Flatten   → 1792
→ Linear 1792→4   → 4 logit (cat, dog, deer, horse)
→ argmax   → lớp dự đoán (0..3)
```

Hai phần tử liên tiếp `(64, False), (64, False)` tạo 2 conv không pool ở 8×8; tầng cuối `(112, True)` pool về 4×4 nên
Linear có `112 × 4 × 4 = 1.792` đầu vào.

### 2.2. Bảng từng module (đúng thứ tự trong `nn.Sequential`)

Kích thước đo bằng cách cho một tensor `(1, 3, 32, 32)` chạy qua từng module của `net.build("E3d_deep5+cinic60_kdft")`. Activation function của
mọi tầng conv là **ReLU** (module riêng ngay sau BN); tầng Linear cuối **không** có activation.

| # | Module PyTorch | Chức năng | Vào (C×H×W) | Ra (C×H×W) | Số filter | Kernel | Stride | Padding | Neuron | Tham số học được |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | `Conv2d(3, 24, 3, padding=1, bias=False)` | tích chập conv1 | 3 × 32 × 32 | 24 × 32 × 32 | 24 | 3×3 | 1 | 1 | – | 648 = 3·3·3·24 |
| 1 | `BatchNorm2d(24)` | chuẩn hoá từng kênh | 24 × 32 × 32 | 24 × 32 × 32 | – | – | – | – | – | 48 = 2·24 (γ, β); + 24+24 thống kê μ, σ² không học |
| 2 | `ReLU()` | kích hoạt max(0, x) | 24 × 32 × 32 | 24 × 32 × 32 | – | – | – | – | – | 0 |
| 3 | `MaxPool2d(2)` | lấy max mỗi ô 2×2 | 24 × 32 × 32 | 24 × 16 × 16 | – | 2×2 | 2 | 0 | – | 0 |
| 4 | `Conv2d(24, 48, 3, padding=1, bias=False)` | tích chập conv2 | 24 × 16 × 16 | 48 × 16 × 16 | 48 | 3×3 | 1 | 1 | – | 10.368 = 3·3·24·48 |
| 5 | `BatchNorm2d(48)` | chuẩn hoá từng kênh | 48 × 16 × 16 | 48 × 16 × 16 | – | – | – | – | – | 96 = 2·48 (γ, β); + 48+48 thống kê μ, σ² không học |
| 6 | `ReLU()` | kích hoạt max(0, x) | 48 × 16 × 16 | 48 × 16 × 16 | – | – | – | – | – | 0 |
| 7 | `MaxPool2d(2)` | lấy max mỗi ô 2×2 | 48 × 16 × 16 | 48 × 8 × 8 | – | 2×2 | 2 | 0 | – | 0 |
| 8 | `Conv2d(48, 64, 3, padding=1, bias=False)` | tích chập conv3 | 48 × 8 × 8 | 64 × 8 × 8 | 64 | 3×3 | 1 | 1 | – | 27.648 = 3·3·48·64 |
| 9 | `BatchNorm2d(64)` | chuẩn hoá từng kênh | 64 × 8 × 8 | 64 × 8 × 8 | – | – | – | – | – | 128 = 2·64 (γ, β); + 64+64 thống kê μ, σ² không học |
| 10 | `ReLU()` | kích hoạt max(0, x) | 64 × 8 × 8 | 64 × 8 × 8 | – | – | – | – | – | 0 |
| 11 | `Conv2d(64, 64, 3, padding=1, bias=False)` | tích chập conv4 | 64 × 8 × 8 | 64 × 8 × 8 | 64 | 3×3 | 1 | 1 | – | 36.864 = 3·3·64·64 |
| 12 | `BatchNorm2d(64)` | chuẩn hoá từng kênh | 64 × 8 × 8 | 64 × 8 × 8 | – | – | – | – | – | 128 = 2·64 (γ, β); + 64+64 thống kê μ, σ² không học |
| 13 | `ReLU()` | kích hoạt max(0, x) | 64 × 8 × 8 | 64 × 8 × 8 | – | – | – | – | – | 0 |
| 14 | `Conv2d(64, 112, 3, padding=1, bias=False)` | tích chập conv5 | 64 × 8 × 8 | 112 × 8 × 8 | 112 | 3×3 | 1 | 1 | – | 64.512 = 3·3·64·112 |
| 15 | `BatchNorm2d(112)` | chuẩn hoá từng kênh | 112 × 8 × 8 | 112 × 8 × 8 | – | – | – | – | – | 224 = 2·112 (γ, β); + 112+112 thống kê μ, σ² không học |
| 16 | `ReLU()` | kích hoạt max(0, x) | 112 × 8 × 8 | 112 × 8 × 8 | – | – | – | – | – | 0 |
| 17 | `MaxPool2d(2)` | lấy max mỗi ô 2×2 | 112 × 8 × 8 | 112 × 4 × 4 | – | 2×2 | 2 | 0 | – | 0 |
| 18 | `torch.flatten(x, 1)` | duỗi phẳng | 112 × 4 × 4 | 1792 | – | – | – | – | – | 0 |
| 19 | `Linear(1792, 4)` | phân loại → 4 logit | 1792 | 4 | – | – | – | – | 4 | 7.172 = 1.792·4 + 4 |

Ghi chú các cột: "Số filter" = số kênh ra = số bộ lọc 3×3×C_in; "Neuron" chỉ có ý nghĩa với Linear (4 neuron = 4 lớp).
Mọi conv: stride 1, padding 1, `bias=False`; mọi MaxPool: kernel 2, stride 2, padding 0 (mặc định PyTorch).

---

## 3. Giải thích toàn bộ phép tính

### 3.1. Kích thước feature map sau mỗi tầng

Công thức kích thước đầu ra của **Convolution** (dùng cho cả chiều cao H và chiều rộng W):

```text
H_out = floor((H_in + 2·P − K) / S) + 1
```

- `H_in`: kích thước vào · `K = 3`: kích thước kernel · `P = 1`: padding (số viền 0 thêm mỗi phía) · `S = 1`: stride (bước trượt). Mọi conv trong dự án đều `kernel_size=3, padding=1` (stride mặc định 1).

Công thức của **MaxPool2d(2)** (PyTorch mặc định `stride = kernel_size = 2`, `padding = 0`):

```text
H_out = floor((H_in + 2·0 − 2) / 2) + 1 = H_in / 2   (khi H_in chẵn)
```

| Tầng | Conv: thay số | Kết quả conv | Pool: thay số | Kết quả sau tầng |
|---|---|---|---|---|
| conv1 | floor((32 + 2·1 − 3)/1) + 1 = 32 | 24×32×32 | floor((32 − 2)/2) + 1 = 16 | **24×16×16** |
| conv2 | floor((16 + 2·1 − 3)/1) + 1 = 16 | 48×16×16 | floor((16 − 2)/2) + 1 = 8 | **48×8×8** |
| conv3 | floor((8 + 2·1 − 3)/1) + 1 = 8 | 64×8×8 | không pool | **64×8×8** |
| conv4 | floor((8 + 2·1 − 3)/1) + 1 = 8 | 64×8×8 | không pool | **64×8×8** |
| conv5 | floor((8 + 2·1 − 3)/1) + 1 = 8 | 112×8×8 | floor((8 − 2)/2) + 1 = 4 | **112×4×4** |

Nhận xét: với `K = 3, P = 1, S = 1` thì `H_out = H_in` – conv **không đổi** kích thước, chỉ đổi số kênh. Mọi việc thu nhỏ ảnh đều do MaxPool.

Sau tầng conv cuối là Flatten: `112 × 4 × 4 = 1.792` số → Linear `1.792 → 4`.

### 3.2. Số tham số

Công thức (trọng số conv có `bias=False` vì ngay sau là BatchNorm – `model/net.py` dòng 33–34 và 83):

```text
Conv (PyTorch)      = K_h·K_w·C_in·C_out                (không bias)
BatchNorm (PyTorch) = 2·C_out                           (γ và β; μ, σ² là thống kê, không học)
Conv sau gộp BN     = K_h·K_w·C_in·C_out + C_out          (mỗi kênh ra 1 bias, xem fold_bn)
Linear              = N_in·N_out + N_out
```

| Tầng | Trọng số conv | BN (γ, β) | **PyTorch học** | **Sau gộp BN (phần cứng)** | % tổng phần cứng |
|---|---|---|---|---|---|
| conv1 | 3·3·3·24 = 648 | 2·24 = 48 | 696 | 648 + 24 = 672 | 0,5% |
| conv2 | 3·3·24·48 = 10.368 | 2·48 = 96 | 10.464 | 10.368 + 48 = 10.416 | 7,1% |
| conv3 | 3·3·48·64 = 27.648 | 2·64 = 128 | 27.776 | 27.648 + 64 = 27.712 | 18,8% |
| conv4 | 3·3·64·64 = 36.864 | 2·64 = 128 | 36.992 | 36.864 + 64 = 36.928 | 25,0% |
| conv5 | 3·3·64·112 = 64.512 | 2·112 = 224 | 64.736 | 64.512 + 112 = 64.624 | 43,8% |
| fc | 1.792·4 = 7.168 | – | 7.172 | 7.168 + 4 = 7.172 | 4,9% |
| **Tổng** | | | **147.836** | **147.524** | 100% |

- **147.836** = số PyTorch thực sự học (`sum(p.numel() for p in model.parameters())` – đã chạy để kiểm chứng).
- **147.524** = số mà dự án ghi trong mọi bảng (`net.count_params`, `model/net.py` dòng 112–148) – là số lưu trên phần cứng sau khi gộp BN.
- Chênh 312 = 24 + 48 + 64 + 64 + 112: mỗi kênh có 2 tham số BN (γ, β) nhưng sau khi gộp chỉ còn 1 bias.
- Ngoài ra BN còn 624 số thống kê (running mean, running var) – lưu trong checkpoint nhưng không học bằng gradient.

### 3.3. Số phép nhân–cộng (MAC) và thời gian ước lượng

MAC (multiply–accumulate, một phép nhân rồi cộng dồn) của một conv: mỗi điểm ra cần `C_in·K·K` phép nhân.

```text
MAC_conv = H_out·W_out·C_out · (C_in·K·K)          MAC_linear = N_in·N_out
```

| Tầng | Thay số | MAC | % tổng |
|---|---|---|---|
| conv1 | 32·32·24·(3·3·3) | 663.552 | 5,7% |
| conv2 | 16·16·48·(24·3·3) | 2.654.208 | 22,9% |
| conv3 | 8·8·64·(48·3·3) | 1.769.472 | 15,3% |
| conv4 | 8·8·64·(64·3·3) | 2.359.296 | 20,4% |
| conv5 | 8·8·112·(64·3·3) | 4.128.768 | 35,6% |
| fc | 1.792·4 | 7.168 | 0,06% |
| **Tổng** | | **11.582.464** ≈ 11,58 triệu | 100% |

BatchNorm (sau khi gộp), ReLU (so sánh với 0) và MaxPool (so sánh) không có phép nhân nên không tính vào MAC.

**Ước lượng thời gian một ảnh** (công thức của `kiem_chung.py` dòng 352–353: `MAC ÷ (số DSP × tần số)`, giả sử mỗi DSP làm 1 MAC/chu kỳ và bận 100% – mạch thật chậm hơn 20–40%):

| Cấu hình | Thay số | Thời gian |
|---|---|---|
| 16 DSP @ 20 MHz | 11.582.464 / (16·20·10⁶) | 36,2 ms |
| 16 DSP @ 100 MHz | 11.582.464 / (16·100·10⁶) | 7,2 ms |
| 64 DSP @ 100 MHz | 11.582.464 / (64·100·10⁶) | 1,8 ms |

### 3.4. Bộ nhớ trên FPGA

Bộ nhớ trọng số thật trên FPGA (công thức `hw_numbers`, `model/kiem_chung.py` dòng 202–218): trọng số int8 (conv1: int16) + bias int32 (4 byte).

| Tầng | Trọng số | Bias | Byte |
|---|---|---|---|
| conv1 | 648 × 2 byte | 24 × 4 byte | 1.392 |
| conv2 | 10.368 × 1 byte | 48 × 4 byte | 10.560 |
| conv3 | 27.648 × 1 byte | 64 × 4 byte | 27.904 |
| conv4 | 36.864 × 1 byte | 64 × 4 byte | 37.120 |
| conv5 | 64.512 × 1 byte | 112 × 4 byte | 64.960 |
| fc | 7.168 × 1 byte | 4 × 4 byte | 7.184 |
| **Tổng** | | | **149.120 byte = 145,62 KB** |

Bộ đệm ảnh trung gian (uint8, `kiem_chung.py` giả sử chỉ giữ bản đồ vào + bản đồ ra của tầng đang tính, pool làm ngay khi ghi): conv1: 3·32² + 24·16² = 9.216 byte · conv2: 24·16² + 48·8² = 9.216 byte · conv3: 48·8² + 64·8² = 7.168 byte · conv4: 64·8² + 64·8² = 8.192 byte · conv5: 64·8² + 112·4² = 5.888 byte. Lớn nhất: **conv1 = 9,0 KB**.

BRAM ước lượng = (trọng số + bộ đệm lớn nhất) / BRAM của chip = (149.120 + 9.216) / (1.620·1.024/8 = 207.360 byte) ≈ **76,4%**. Con số này **chưa tính** phần BRAM bị lẻ khối 18 Kb và bộ đệm dòng của RTL – thực tế cao hơn.

### 3.5. Trường tiếp nhận (receptive field)

Trường tiếp nhận (receptive field, RF) = số pixel ảnh gốc (theo một chiều) ảnh hưởng tới một điểm của feature map. Đây là phép tính **lý thuyết** từ cấu hình trong code (dự án không tự tính):

```text
RF_mới = RF_cũ + (K − 1)·j        j_mới = j·S        (bắt đầu RF = 1, j = 1)
```

| Sau | K | S | RF | j (khoảng cách 2 điểm kề nhau, tính bằng pixel gốc) |
|---|---|---|---|---|
| conv1 | 3 | 1 | 3 | 1 |
| pool1 | 2 | 2 | 4 | 2 |
| conv2 | 3 | 1 | 8 | 2 |
| pool2 | 2 | 2 | 10 | 4 |
| conv3 | 3 | 1 | 18 | 4 |
| conv4 | 3 | 1 | 26 | 4 |
| conv5 | 3 | 1 | 34 | 4 |
| pool5 | 2 | 2 | 38 | 8 |

→ Mỗi điểm của feature map cuối "nhìn" một vùng **38×38 pixel** của ảnh 32×32.

### 3.6. Lượng tử hoá (số nguyên cho phần cứng)

Thông số lượng tử hoá **đã commit** trong `model/exports/export_E3d_deep5+cinic60_kdft/qparams.json` (sinh bởi `quantize.py` trên laptop của nhóm):

| Tầng | Bit W | f_in | fw | f_acc = f_in+fw | f_out | shift = f_acc − f_out | a_max (phân vị 99,99%) | MaxPool |
|---|---|---|---|---|---|---|---|---|
| conv1 | int16 | 8 | 12 | 20 | 5 | 15 | 6,646 | có |
| conv2 | int8 | 5 | 7 | 12 | 5 | 7 | 4,011 | có |
| conv3 | int8 | 5 | 6 | 11 | 5 | 6 | 5,601 | không |
| conv4 | int8 | 5 | 8 | 13 | 5 | 8 | 4,904 | không |
| conv5 | int8 | 5 | 8 | 13 | 6 | 7 | 2,618 | có |
| fc | int8 | 6 | 8 | 14 | – | – | – | – |

**Ví dụ thay số cho conv1** (công thức trong `quantize.py` dòng 99–130):

- Trọng số conv1 sau lượng tử nằm trong `[-31559, 26464]` với `fw = 12` → giá trị thực lớn nhất ≈ 31559 / 2^12 = 7,705. `frac_bits_for` chọn `fw = floor(log2(32767 / max|W|))`: đây là `fw` lớn nhất mà max|W|·2^fw vẫn ≤ 32767.
- Ảnh vào là pixel/256 → `f_in = 8`. Tổng tích luỹ có thang `f_acc = 8 + 12 = 20`.
- Activation lớn nhất (phân vị 99,99% trên 2.000 ảnh) `a_max = 6,646` → `f_out = floor(log2(255 / 6,646)) = floor(5,262) = 5`.
- `shift = 20 − 5 = 15` → phần cứng tính `y = (acc + 2^14) >> 15` rồi kẹp về 0..255.

**Bộ cộng dồn có đủ 32 bit không?** Trường hợp xấu nhất mỗi tầng = max theo kênh ra của `Σ|Wq|·255 + |bq|` (tính từ `qparams.npz` đã commit):

| Tầng | Giá trị xấu nhất | Số bit cần (kể cả bit dấu) |
|---|---|---|
| conv1 | 67.638.232 | 28 |
| conv2 | 842.407 | 21 |
| conv3 | 688.954 | 21 |
| conv4 | 2.654.342 | 23 |
| conv5 | 1.826.170 | 22 |
| fc | 3.907.418 | 23 |

→ Lớn nhất 28 bit < 32 bit: int32 **đủ**, không tràn.

### 3.7. Loss, softmax và argmax – thay số thật

Ví dụ thật: **ảnh test số 0** (nhãn cat). Logit số nguyên do golden model tính, lưu trong `testvec/img00_fc.mem`; logit của tầng fc có thang `f_acc = 14` nên giá trị thực = số nguyên / 2^14:

| | cat | dog | deer | horse |
|---|---|---|---|---|
| Logit số nguyên | 47.249 | 12.036 | -38.584 | -20.399 |
| Logit thực (/2^14) | 2,884 | 0,735 | -2,355 | -1,245 |
| Softmax p = e^z / Σe^z | 0,8787 | 0,1024 | 0,0047 | 0,0141 |

- **Dự đoán** = argmax = cat (đúng). Phần cứng chỉ cần so sánh 4 số nguyên, không cần softmax.
- **Cross-entropy** (khi huấn luyện, nhãn cứng): `L = −ln p_cat = −ln 0,8787 = 0,1293`.
- **Có label smoothing 0,1** (công thức opt): nhãn đích thành (0,925; 0,025; 0,025; 0,025) → `L = −Σ q_i·ln p_i = 0,4172`.
- Mức loss thấp nhất có thể đạt với label smoothing = entropy của nhãn đích = `−(0,925·ln 0,925 + 3·0,025·ln 0,025) = 0,349` → giải thích vì sao train loss của các lượt `--recipe opt` không xuống dưới ~0,35 trong khi val loss (tính **không** có label smoothing, `train.py` dòng 39) xuống thấp hơn.

---

## 4. Phân tích source code tương ứng

**Cấu hình kiến trúc** – `model/net.py` dòng 69:

```python
    "E3d_deep5": ((24, True), (48, True), (64, False), (64, False), (112, True)),  # 5 conv: 144 KB, 11,6 tr MAC
```

**Lớp xây dựng mô hình** – `net.build("E3d_deep5+cinic60_kdft")` (dòng 97–104) bỏ phần sau dấu `+` (`"E3d_deep5+cinic60_kdft".split("+")[0]` =
`"E3d_deep5"`), rồi tra `OPT_ARCHS` và gọi `VGGLite(cfg)`.
Phần `+...` chỉ là nhãn để mỗi lượt huấn luyện có checkpoint và thư mục export riêng.

```python
# model/net.py dòng 75–94
class VGGLite(nn.Module):
    def __init__(self, cfg, n_classes=4):
        super().__init__()
        layers, c_in, size = [], 3, 32
        for c_out, pool in cfg:                                    # mỗi phần tử = 1 tầng conv
            layers += [nn.Conv2d(c_in, c_out, kernel_size=3, padding=1, bias=False),   # dòng 83
                       nn.BatchNorm2d(c_out), nn.ReLU()]                               # dòng 84
            if pool:                                               # dòng 85
                layers.append(nn.MaxPool2d(2))                     # dòng 86
                size //= 2                                         # dòng 87: theo dõi kích thước ảnh
            c_in = c_out
        self.features = nn.Sequential(*layers)
        self.classifier = nn.Linear(c_in * size * size, n_classes)  # dòng 90
        self.cfg, self.use_bn = tuple(cfg), True

    def forward(self, x):
        return self.classifier(torch.flatten(self.features(x), 1))   # dòng 94
```

**Đoạn code nào tạo ra tầng nào:**

| Thành phần trong sơ đồ | Index trong `model.features` / thuộc tính | Dòng code tạo ra |
|---|---|---|
| conv1 → BN → ReLU → MaxPool | `features[0]`, `[1]`, `[2]`, `[3]` | `net.py` dòng 83–84, 86 (phần tử thứ 1 của cấu hình) |
| conv2 → BN → ReLU → MaxPool | `features[4]`, `[5]`, `[6]`, `[7]` | `net.py` dòng 83–84, 86 (phần tử thứ 2 của cấu hình) |
| conv3 → BN → ReLU (không pool) | `features[8]`, `[9]`, `[10]` | `net.py` dòng 83–84 (phần tử thứ 3 của cấu hình) |
| conv4 → BN → ReLU (không pool) | `features[11]`, `[12]`, `[13]` | `net.py` dòng 83–84 (phần tử thứ 4 của cấu hình) |
| conv5 → BN → ReLU → MaxPool | `features[14]`, `[15]`, `[16]`, `[17]` | `net.py` dòng 83–84, 86 (phần tử thứ 5 của cấu hình) |
| Flatten | trong `forward` | `net.py` dòng 94 |
| Linear 1792→4 | `model.classifier` | `net.py` dòng 90 |

**Vì sao tác giả viết như vậy:**
- `bias=False` trong conv: BN ngay sau đã có β làm việc của bias; giữ bias sẽ thừa tham số (bị BN triệt tiêu khi trừ trung bình).
- Không chuẩn hoá đầu vào bằng mean/std mà chỉ chia 256 (`data.py` dòng 36–38): chia 256 = dịch phải 8 bit, phần cứng làm "miễn phí";
  BN đầu tiên tự học phần chuẩn hoá (docstring `data.py` dòng 6–9).
- Linear không có ReLU và mô hình không có softmax: phần cứng chỉ cần argmax của 4 logit (`docs/model_spec.md`).
- `count_params`/`count_macs` (dòng 112–148) không đếm trên PyTorch mà tính bằng công thức theo cấu hình, để ra **số phần cứng sau gộp BN**.

**Các bước sau huấn luyện cho mô hình này** (`kiem_chung.py` dòng 47–49, `stages_after_train`):
`evaluate.py --arch "E3d_deep5+cinic60_kdft"` → `quantize.py --arch "E3d_deep5+cinic60_kdft" --conv1-bits 16` →
`golden_int.py --arch "E3d_deep5+cinic60_kdft"` → `export.py --arch "E3d_deep5+cinic60_kdft"`.

---

## 5. Quy trình huấn luyện

| Lượt | Lệnh (do `kiem_chung.py` gọi) | Dữ liệu train | Epoch | Batch | Batch/epoch | Số lần cập nhật | Optimizer · LR | Loss | Tăng cường | Mạng thầy |
|---|---|---|---|---|---|---|---|---|---|---|
| `E3d_deep5+cinic60` | `python model/train.py --arch "E3d_deep5+cinic60" --recipe opt --extra-data --cifar-repeat 2 --epochs 60` | CIFAR 18.000 ×2 + CINIC 84.000 = 120.000 | 60 | 128 | 938 | 56.280 | SGD nesterov m=0,9, lr 0,05, wd 5e-4 (chỉ W), warmup 5 + cosine | CE + label smoothing 0,1 | crop + lật + sáng/tương phản ±20% + Cutout 12 | – |
| `E3d_deep5+cinic60_kdft` | `python model/train.py --arch "E3d_deep5+cinic60_kdft" --init "E3d_deep5+cinic60" --recipe opt --lr 0.005 --warmup 0 --epochs 15 --teacher "E_opt_cnn+cinic_ft"` | CIFAR 18.000 | 15 | 128 | 141 | 2.115 | SGD nesterov m=0,9, lr 0,005, wd 5e-4 (chỉ W), warmup 0 + cosine | CE + label smoothing 0,1 + KD (α 0,7, T 4) | crop + lật + sáng/tương phản ±20% + Cutout 12 | E_opt_cnn+cinic_ft |

Lịch learning rate (tính theo `train.py` dòng 105–108 cho công thức gốc, `opt_recipe` dòng 181–188 cho công thức opt; `sched.step()`
được gọi **sau** mỗi epoch nên epoch 1 dùng giá trị ở `ep = 0`):

| Lượt | Epoch | LR | Cách tính |
|---|---|---|---|
| `E3d_deep5+cinic60` | 1 | 0,01000 | 0,05·(0+1)/5 (warmup) |
| `E3d_deep5+cinic60` | 5 | 0,05000 | 0,05·(4+1)/5 (warmup) |
| `E3d_deep5+cinic60` | 6 | 0,05000 | 0,05·0,5·(1 + cos(π·(5−5)/55)) |
| `E3d_deep5+cinic60` | 33 | 0,02571 | 0,05·0,5·(1 + cos(π·(32−5)/55)) |
| `E3d_deep5+cinic60` | 60 | 0,00004 | 0,05·0,5·(1 + cos(π·(59−5)/55)) |
| `E3d_deep5+cinic60_kdft` | 1 | 0,00500 | 0,005·0,5·(1 + cos(π·(0−0)/15)) |
| `E3d_deep5+cinic60_kdft` | 8 | 0,00276 | 0,005·0,5·(1 + cos(π·(7−0)/15)) |
| `E3d_deep5+cinic60_kdft` | 15 | 0,00005 | 0,005·0,5·(1 + cos(π·(14−0)/15)) |

Từng bước trong một lần cập nhật (chi tiết và công thức: `09_TRAINING_PROCESS.md`):

| Bước | Bản chất | Code |
|---|---|---|
| Khởi tạo mô hình | `net.build` tạo mạng với trọng số ngẫu nhiên (khởi tạo mặc định của PyTorch); lượt tinh chỉnh nạp trọng số lượt trước qua `--init` | `train.py` dòng 80–84 |
| Loss | `nn.CrossEntropyLoss(label_smoothing=0.1)` + `distill_loss` | `train.py` dòng 175, 49–57 |
| Optimizer | SGD(nesterov, momentum 0,9); weight decay 5e-4 chỉ cho tham số ≥ 2 chiều (trọng số conv/linear) | `train.py` dòng 176–180 |
| Chia batch | `DataLoader(..., shuffle=True)` | `data.py` dòng 103–105 |
| Forward / loss / backward / step | `logits = model(x)` → `loss_fn` → `zero_grad` → `backward` → `step` | `train.py` dòng 123–133 |
| Validation mỗi epoch | `evaluate(model, val_loader)` – CE không label smoothing | `train.py` dòng 141–142, 35–46 |
| Lưu model | `torch.save` khi val acc tốt hơn mọi epoch trước | `train.py` dòng 148–151 |
| Test | nạp checkpoint tốt nhất, đo test **một lần** | `train.py` dòng 156–157 |

---

## 6. Đánh giá kết quả

| Lượt | Epoch | Val acc tốt nhất | Test acc (float) | Thời gian (laptop) |
|---|---|---|---|---|
| `E3d_deep5+cinic60` | 60 | 90,80% | 89,65% | 91,0 phút |
| `E3d_deep5+cinic60_kdft` | 15 | 90,70% | 90,20% | 5,2 phút |

Lượng tử hoá (mục "Lượng tử hoá (int8) – E3d_deep5+cinic60_kdft" của `model/results.md`):

| Chỉ số | Giá trị |
|---|---|
| Sai khác logit lớn nhất sau gộp BN | 3.9e-06 (chỉ là sai số làm tròn số thực) |
| Accuracy float sau gộp BN | 90,20% |
| **Accuracy số nguyên (golden = FPGA)** | **90,25%** |
| Chênh số nguyên − float | +0,05 điểm % |
| Trùng dự đoán float ↔ số nguyên | 98,9% |
| golden_int.py ↔ PyTorch trùng từng bit | Có |

Tôi đã chạy lại `golden_int` trên `qparams.npz` đã commit: ra **90,25%** – khớp bảng trên.

**Ma trận nhầm lẫn float** (`evaluate.py`, hàng = nhãn thật, cột = dự đoán; mỗi lớp 1.000 ảnh):

| | cat | dog | deer | horse |
|---|---|---|---|---|
| **cat** | **839** | 111 | 36 | 14 |
| **dog** | 84 | **870** | 29 | 17 |
| **deer** | 26 | 11 | **941** | 22 |
| **horse** | 13 | 18 | 11 | **958** |

**Precision / Recall / F1** – dự án **không** tự tính các chỉ số này; tôi tính thêm từ ma trận trên để minh hoạ (công thức ở `11_EVALUATION_AND_RESULTS.md`):

| Lớp | Precision | Recall (= accuracy từng lớp) | F1 | Accuracy số nguyên từng lớp (golden) |
|---|---|---|---|---|
| cat | 87,2% | 83,9% | 85,5% | 83,4% |
| dog | 86,1% | 87,0% | 86,6% | 86,6% |
| deer | 92,5% | 94,1% | 93,3% | 95,0% |
| horse | 94,8% | 95,8% | 95,3% | 96,0% |
| **Trung bình (macro)** | 90,2% | 90,2% | 90,2% | 90,2% |

Cặp nhầm nhiều nhất: **cat → dog** (111 ảnh), tiếp theo **dog → cat** (84 ảnh). Riêng cặp cat↔dog chiếm 195 / 392 ảnh sai (50%).

**Đọc đường học** (`train_E3d_deep5+cinic60.png`): giống E2 – val dao động mạnh khi LR lớn (có lần tụt ~0,68 ở epoch 34) và chỉ
lên đều khi cosine đưa LR về gần 0 ở 10–15 epoch cuối; val acc cuối lượt này ~0,908, cao nhất trong các lượt dài.

![Đường học E3d_deep5+cinic60](assets/project_figures/train_E3d_deep5+cinic60.png)

![Đường học E3d_deep5+cinic60_kdft](assets/project_figures/train_E3d_deep5+cinic60_kdft.png)

![Ma trận nhầm lẫn E3d_deep5+cinic60_kdft](assets/project_figures/confusion_E3d_deep5+cinic60_kdft.png)

![Ảnh đoán sai E3d_deep5+cinic60_kdft](assets/project_figures/errors_E3d_deep5+cinic60_kdft.png)

---

## 7. Ưu điểm, nhược điểm, khi nào dùng

**Ưu điểm**
- 90,25% số nguyên (hạng 2, kém E 0,40 điểm) với 11,6 triệu MAC – tỉ lệ chính xác/phép tính tốt nhất nhóm ~90%.
- Lượng tử hoá rất tốt: số nguyên cao hơn float 0,05 điểm, trùng dự đoán 98,9%.
- Bộ đệm feature map lớn nhất chỉ 9 KB.

**Nhược điểm**
- Trọng số thật lớn nhất: 145,6 KB (BRAM ~76%).
- RTL nhiều tầng nhất (5 conv) và cần mạng thầy E; huấn luyện 96 phút (chưa tính E).
- Mới chạy 1 lần (1 seed) – chưa biết dao động giữa các lần chạy.

**Nên dùng khi:** Khi cần ~90% với ít phép tính nhất và chấp nhận bộ nhớ trọng số lớn hơn một chút, RTL thêm một tầng.

So sánh với 4 kiến trúc còn lại: [`12_ARCHITECTURE_COMPARISON.md`](12_ARCHITECTURE_COMPARISON.md).

---

← [07_ARCHITECTURE_4_E2.md](07_ARCHITECTURE_4_E2.md) · [Mục lục](README.md)
