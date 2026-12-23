# Đặc tả mô hình – Thiết bị đọc tiền Việt Nam

Số tham số và số MAC trong tài liệu này tính theo cùng công thức với `class2_vehicle/model/chung/net.py` (đã chạy kiểm tra ngày 10/12/2026). Độ chính xác và thời gian trên board **chưa có**, điền sau khi huấn luyện và đo.

Ràng buộc chung của repo (`CLAUDE.md`): chỉ dùng **Conv 3×3, ReLU, MaxPool 2×2, Linear** (conv 1×1 tính là Linear dùng chung cho mọi ô); phần cứng lấy argmax; BatchNorm chỉ dùng khi huấn luyện rồi gộp vào conv.

## 1. Tóm tắt

| Mạng | Dùng ở | Đầu vào | Đầu ra | Tham số (sau gộp BN) | MAC mỗi lần |
|---|---|---|---|---|---|
| **`M8`** (bộ phân loại) | Chế độ 1; từng tờ ở chế độ 2 | Ảnh màu 64×64 (uint8) | 10 logit: nền + 9 mệnh giá | **20.410** | **3.838.976** |
| **`L8`** (bộ tìm tờ) | Chế độ 2 (và tự chọn chế độ) | Ảnh xám 96×96 | Lưới 12×12, mỗi ô 3 lớp: nền / thân tờ / tâm tờ | 15.235 | 7.312.896 |

Hai mạng chạy trên **cùng một lõi tính** của FPGA (`PHAN_CUNG.md`). Tên lượt chạy theo quy ước repo: `<arch>_<img><g|c>`, thêm hậu tố bit nếu lượng tử hóa khác INT8, ví dụ `M8_64c` (INT8), `M8_64c_w4` (trọng số INT4, huấn luyện QAT), `L8_96g`.

## 2. Bộ phân loại `M8` (chế độ 1)

### Kiến trúc

| Tầng | Phép toán | Kích thước ra | Tham số | MAC |
|---|---|---|---|---|
| Vào | Ảnh màu 64×64 | 3×64×64 | – | – |
| conv1 | Conv 3×3, 8 kênh, ReLU, MaxPool 2×2 | 8×32×32 | 224 | 884.736 |
| conv2 | Conv 3×3, 16 kênh, ReLU, MaxPool 2×2 | 16×16×16 | 1.168 | 1.179.648 |
| conv3 | Conv 3×3, 32 kênh, ReLU, MaxPool 2×2 | 32×8×8 | 4.640 | 1.179.648 |
| conv4 | Conv 3×3, 32 kênh, ReLU, MaxPool 2×2 | 32×4×4 | 9.248 | 589.824 |
| fc | Linear 512 → 10 | 10 logit | 5.130 | 5.120 |
| **Tổng** | | | **20.410** | **3.838.976** |

- Phần thân giống hệt F8 của `class2_vehicle/` (8-16-32-32 kênh), chỉ khác: ảnh màu, conv4 có thêm MaxPool, và đầu ra là một lớp Linear thay cho head conv 1×1. Như vậy các khối RTL `line_buffer`, `mac_array`, `requant`, `maxpool_fused` dự kiến cho Class 2 dùng lại được.
- Vì sao ảnh **màu**: màu là đặc trưng mạnh nhất của tiền Việt (mặt trước các tờ có chân dung giống nhau). Ảnh xám dễ làm 20.000 và 500.000 giống nhau. Phải chứng minh bằng thí nghiệm (bảng biến thể).
- Vì sao 64×64: đủ thấy chữ số mệnh giá khi tờ chiếm phần lớn khung; ảnh vào 12.288 byte.

### Biến thể để so sánh (thí nghiệm Giai đoạn 1)

| Lượt | Thay đổi | Tham số | MAC | Mục đích |
|---|---|---|---|---|
| `M8_64c` | Đề xuất | 20.410 | 3.838.976 | Mốc so sánh |
| `M8_64g` | Ảnh xám | 20.266 | 3.249.152 | Màu có cần không? |
| `M8_48c` | Ảnh 48×48 | 18.170 | 2.159.424 | Nhỏ hơn có đủ không? (ít MAC, SPI nhẹ) |
| `M8_96c` | Ảnh 96×96 | 26.810 | 8.637.696 | Lớn hơn có tốt hơn không? |
| `M16_64c` | 16-32-64-64 kênh | 70.762 | 13.576.192 | Mạng rộng hơn được bao nhiêu? |

Chọn theo thứ tự ưu tiên: (1) tỉ lệ đọc sai sau bỏ phiếu trên tập val, (2) độ chính xác, (3) MAC. Mạng lớn hơn chỉ đáng dùng nếu giảm rõ tỉ lệ đọc sai.

### Tiền xử lý (Pi và Python dùng chung một file)

1. Chế độ 1: cắt ô vuông giữa khung (hoặc theo vùng `L8` tìm được, nếu đã có `L8`).
2. Thu nhỏ về 64×64 bằng nội suy song tuyến của Pillow (giống `class2_vehicle/model/chung/preprocess.py`).
3. Giữ RGB uint8; đầu vào mạng `x = pixel / 256` (không cần tính gì trên FPGA).

### Đầu ra và độ tin cậy

- FPGA tính 10 logit int32, lấy **argmax** (bằng điểm lấy chỉ số nhỏ hơn, giống repo) và **độ chênh** `margin = logit lớn nhất − logit lớn nhì` (int32).
- FPGA trả về `(lớp, margin)`; chế độ gỡ lỗi trả thêm cả 10 logit.
- Pi coi một lần nhìn là "chắc" khi `lớp ≠ nền` và `margin ≥ T`. Ngưỡng `T` là số nguyên theo thang của logit, chọn trên tập val (`HUAN_LUYEN_DANH_GIA.md` mục 4). Không cần softmax, không cần số thực trên FPGA.

## 3. Bộ tìm tờ `L8` (chế độ 2)

| Tầng | Phép toán | Kích thước ra | Tham số | MAC |
|---|---|---|---|---|
| Vào | Ảnh xám 96×96 (cả khung, cắt vuông) | 1×96×96 | – | – |
| conv1–conv4 | Giống hệt F8 của `class2_vehicle/` | 32×12×12 | 15.136 | 7.299.072 |
| head | Conv 1×1, 3 kênh | 3×12×12 | 99 | 13.824 |
| **Tổng** | | | **15.235** | **7.312.896** |

- Mã lớp mỗi ô: **0 nền, 1 thân tờ** (ô nằm trên phần lộ ra của một tờ), **2 tâm tờ** (ô chứa tâm phần lộ ra của một tờ).
- Đây chính là mạng FOMO của `class2_vehicle/` với 3 lớp thay cho 5, nên dùng lại gần nguyên `net.py`, `labels.py`, `postprocess.py`, `evaluate.py`.
- Thử thêm `L8_96c` (ảnh màu). Ảnh xám nhẹ hơn 3 lần khi truyền SPI; tìm tờ có lẽ không cần màu, phân loại mới cần (cần kiểm chứng bằng thí nghiệm).

### Pi đổi lưới thành danh sách tờ

1. Các ô "tâm tờ" kề nhau gộp thành một tờ (giống `postprocess.components` của `class2_vehicle/`).
2. Kích thước tờ ước lượng từ vùng "thân + tâm": `cạnh cắt ≈ k × sqrt(diện tích vùng tiền / số tâm)`, kẹp trong một khoảng hợp lý; `k` chọn trên tập val.
3. Với mỗi tâm, cắt ô vuông quanh tâm từ **khung gốc độ phân giải cao**, thu về 64×64, gửi cho `M8`. `M8` được huấn luyện thêm với ảnh cắt kiểu này (có tờ khác ở mép) để luôn trả lời "tờ ở giữa là tờ gì".
4. Kiểm tra an toàn: nếu diện tích vùng tiền trên mỗi tâm lớn bất thường (có thể có tờ bị che hoặc hai tâm trùng ô) thì không đọc tổng, nói "chưa rõ, trải các tờ ra".

### Tự chọn chế độ

Ở trạng thái Đọc, Pi chạy `L8` trên mỗi khung (hoặc mỗi vài khung): một tâm chiếm phần lớn khung là chế độ 1; từ hai tâm trở lên là chế độ 2. Trước khi có `L8`, chế độ 1 chạy riêng bằng ô vuông giữa khung.

## 4. Chế độ 2: so sánh các phương án

| | A. Một mạng FOMO 10 lớp | B. Pi tìm tờ bằng xử lý ảnh cổ điển + `M8` | **C. `L8` tìm tờ + `M8` phân loại (đề xuất)** | D. Cửa sổ trượt `M8` |
|---|---|---|---|---|
| Cách làm | Như `class2_vehicle/`: lưới 12×12, mỗi ô ra mệnh giá của tờ có tâm ở đó | Ngưỡng màu, đường viền, hình chữ nhật xoay (OpenCV) trên Pi; cắt từng tờ, `M8` phân loại | `L8` trên FPGA tìm tâm tờ; Pi cắt từng tờ từ khung gốc; `M8` trên FPGA phân loại | Chia khung thành 3×3 cửa sổ chồng nhau, `M8` chạy mỗi cửa sổ, gộp kết quả |
| Mạng trên FPGA | 1 mạng mới (khác chế độ 1) | 1 (`M8`) | 2, chung một lõi | 1 (`M8`) |
| MAC mỗi khung (4 tờ) | 8,7 triệu (F8 màu) – 30,6 triệu (F16 màu) | 4 × 3,8 = 15,4 triệu | 7,3 + 4 × 3,8 = 22,7 triệu | 9 × 3,8 = 34,6 triệu |
| Byte qua SPI mỗi khung | 27.648 (96×96 màu) | 4 × 12.288 = 49.152 | 9.216 + 49.152 = 58.368 | 9 × 12.288 = 110.592 |
| Phân biệt mệnh giá | **Yếu**: ảnh 96 cho cả khung nên mỗi tờ nhỏ, mỗi ô chỉ "nhìn" 38×38 điểm ảnh | Tốt (mỗi tờ được cắt to) | Tốt (như B) | Tốt nếu cửa sổ trùng tờ |
| Nền rối, tờ chồng | Học được | **Yếu**: ngưỡng màu dễ hỏng với nền hoa văn, ánh sáng lạ | Học được | Khó đếm: một tờ phủ nhiều cửa sổ |
| Dữ liệu, nhãn | Ảnh ghép, nhãn tự sinh | Không cần huấn luyện phần tìm | Ảnh ghép, nhãn tự sinh | Như chế độ 1 |
| Dùng lại | Code `class2_vehicle/` | `M8` | Code `class2_vehicle/` + `M8` | `M8` |
| Rủi ro chính | Đã thấy F8 yếu với vật nhỏ (xe máy F1 0,066 ở `class2_vehicle/docs/quan_ly/NHAT_KY.md`, 09/12) | Phần tìm tờ không nằm trên FPGA; dễ hỏng ngoài phòng thí nghiệm | Hai mạng, nhiều việc hơn; tờ chồng nhiều vẫn khó | Đếm sai; tốn SPI nhất |

**Đề xuất: phương án C.**
- Tách hai việc khó (tìm tờ và phân biệt mệnh giá) cho hai mạng nhỏ, mỗi mạng làm một việc.
- Bộ phân loại dùng chung với chế độ 1: chế độ 1 làm xong là đã có một nửa chế độ 2.
- Một lõi, hai bảng trọng số: điểm nhấn về diện tích khi thuyết trình.
- Phần tìm tờ dùng lại gần nguyên code FOMO đã chạy được của `class2_vehicle/`.

**B làm mốc so sánh và phương án dự phòng:** viết nhanh trong vài ngày, không cần huấn luyện. Nếu C chưa xong trước cổng 10/01 thì demo chế độ 2 bằng B, nói rõ phần tìm tờ chạy trên Pi.

## 5. Lượng tử hóa: INT8 và INT4

### INT8 (giống Class 1 và `class2_vehicle/`)

| Đại lượng | Kiểu | Số bit phần lẻ |
|---|---|---|
| Ảnh vào | uint8 | f = 8 (x = pixel/256) |
| Trọng số | int8 (conv1 có thể int16) | `fw` riêng mỗi tầng, lũy thừa của 2 |
| Bias, tích lũy | int32 | `f_in + fw` |
| Activation | uint8 sau ReLU | `f_out` riêng mỗi tầng |
| Đổi thang | `y = clamp((acc + 2^(s-1)) >> s, 0, 255)`, `s = f_in + fw − f_out` | – |
| Logit | int32, không dịch | – |

Lượng tử hóa sau huấn luyện (PTQ) bằng `quantize.py` như hai class kia. Tiêu chí: độ chính xác số nguyên không thấp hơn float quá khoảng 1 điểm %.

### INT4 (điểm nhấn phần cứng)

| Đại lượng | INT4 đề xuất (W4A8) | Ghi chú |
|---|---|---|
| Trọng số | int4 đối xứng −7..7, thang lũy thừa của 2 mỗi tầng | conv1 và fc có thể giữ int8 nếu tụt nhiều (thử cả hai) |
| Activation | uint8 như INT8 | W4A4 (activation 4 bit) là thí nghiệm thêm nếu còn thời gian |
| Bias, tích lũy, đổi thang | Như INT8 | golden và RTL gần như không đổi, chỉ khác độ rộng trọng số |

- Lượng tử hóa sau huấn luyện xuống 4 bit thường tụt nhiều, nên dùng **huấn luyện kèm lượng tử hóa (QAT)**: trong lúc huấn luyện, trọng số được làm tròn giả về lưới int4 ở bước truyền xuôi; bước truyền ngược cho gradient đi thẳng qua phép làm tròn (straight-through estimator). Tự viết bằng PyTorch (vài chục dòng), dùng **đúng** thang lũy thừa của 2 và đúng cách làm tròn của `golden_int.py`, để mô hình QAT và golden khớp nhau. Brevitas trong `requirements.txt` là phương án thay thế.
- Quy trình: huấn luyện float → tinh chỉnh QAT INT8 → tinh chỉnh QAT INT4, cùng seed, cùng dữ liệu.
- Nếu một thang cho cả tầng làm tụt nhiều: thử thang lũy thừa của 2 **riêng từng kênh ra** (phần cứng chỉ thêm một bảng shift nhỏ).
- **Luật chọn:** dùng INT4 chỉ khi độ chính xác giảm ≤ 1 điểm % so với INT8 **và** tỉ lệ đọc sai sau bỏ phiếu không tăng trên tập val. Không đạt thì đi thi với INT8, và vẫn báo cáo thí nghiệm INT4 như một kết quả.

### Bảng kết quả cần điền (Giai đoạn 2)

| Lượt | Trọng số | Độ chính xác test (1 lần nhìn) | Tỉ lệ đọc sai sau bỏ phiếu | Tỉ lệ đọc được | Trọng số (KB) | LUT / DSP của một làn MAC |
|---|---|---|---|---|---|---|
| `M8_64c` float | – | | | | – | – |
| `M8_64c` PTQ | int8 | | | | ≈ 20,7 | |
| `M8_64c` QAT | int8 | | | | ≈ 20,7 | |
| `M8_64c_w4` QAT | int4 | | | | ≈ 10,5 | |

Dung lượng: trọng số int8 ≈ 20.312 byte + bias 98 × 4 byte ≈ 20,7 KB; int4 ≈ 10.156 + 392 byte ≈ 10,5 KB.

## 6. Ngân sách phần cứng (ước lượng, cần đo)

| Hạng mục | `M8_64c` | `L8_96g` |
|---|---|---|
| Trọng số | ≈ 20,7 KB (int8) / ≈ 10,5 KB (int4) | ≈ 15,5 KB (int8) |
| Ảnh vào | 12.288 byte | 9.216 byte |
| Bộ đệm activation lớn nhất | 8.192 byte (conv1 sau pool, gộp MaxPool) | 18.432 byte (như F8 của `class2_vehicle/`) |
| Tính, 32 làn MAC chạy kín ở 20 MHz | 6,0 ms | 11,4 ms |
| Truyền SPI 5 MHz | 19,7 ms | 14,7 ms |

Tổng bộ nhớ cho cả hai mạng, kể cả bộ đệm đôi: khoảng 90 KB (trọng số ≈ 36 KB, ảnh vào đệm đôi ≈ 25 KB, activation ≈ 28 KB; chưa tính phần lẻ khi chia vào khối BRAM 18 Kb), dưới một nửa BRAM của XC7S25 (~202 KB). Chi tiết và các cách tăng tốc: `PHAN_CUNG.md`.
