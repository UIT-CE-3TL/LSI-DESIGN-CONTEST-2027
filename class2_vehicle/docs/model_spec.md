# Đặc tả mô hình – Class 2 (đếm và định vị xe)

Các số liệu trong tài liệu này tính bằng `python model/net.py`. Riêng độ chính xác và thời gian đo trên board thì chưa có, sẽ điền sau Giai đoạn 1 và Giai đoạn 4.

## 1. Bài toán

| Mục | Giá trị |
|---|---|
| Đầu vào | Ảnh xám 96×96 (thử thêm 128×128 và ảnh màu ở Giai đoạn 1), uint8 |
| Đầu ra | Lưới 12×12 ô (16×16 nếu ảnh 128), mỗi ô một mã lớp |
| Mã lớp | 0 nền, 1 ô tô, 2 xe máy, 3 xe buýt, 4 xe tải |
| Góc camera | Trên cao kiểu camera giao thông (chính), ngang tầm mắt (phụ); báo cáo riêng từng góc |
| Hậu xử lý (trên Pi) | Mỗi ô sáng là một xe (mặc định); tùy chọn `--merge` gộp các ô cùng lớp kề nhau. Bỏ gộp tăng F1 test từ 0,362 lên 0,398 trên COCO val + VisDrone val |

## 2. Kiến trúc F8 (đề xuất)

| Tầng | Phép toán | Kích thước ra | Tham số (sau gộp BN) | MAC |
|---|---|---|---|---|
| Vào | Ảnh xám 96×96 | 1×96×96 | – | – |
| conv1 | Conv 3×3, 8 kênh, ReLU, MaxPool 2×2 | 8×48×48 | 80 | 663.552 |
| conv2 | Conv 3×3, 16 kênh, ReLU, MaxPool 2×2 | 16×24×24 | 1.168 | 2.654.208 |
| conv3 | Conv 3×3, 32 kênh, ReLU, MaxPool 2×2 | 32×12×12 | 4.640 | 2.654.208 |
| conv4 | Conv 3×3, 32 kênh, ReLU | 32×12×12 | 9.248 | 1.327.104 |
| head | Conv 1×1, 5 kênh (logit) | 5×12×12 | 165 | 23.040 |
| **Tổng** | | | **15.301** | **7.322.112** |

- Trường tiếp nhận của một ô: 38×38 điểm ảnh.
- Head conv 1×1 tương đương một lớp Linear 32 → 5 dùng chung cho mọi ô. Vì vậy mạng chỉ gồm Conv 3×3, ReLU, MaxPool 2×2 và Linear, đúng bộ phép toán dự án đang dùng.
- Biến thể để so sánh: F16 (16-32-64-64 kênh, 60.549 tham số, khoảng 4 lần MAC); ảnh 128 (13.017.088 MAC với F8).
- Thời gian tính cận dưới lý thuyết ở 20 MHz: 22,9 ms với 16 DSP, 11,4 ms với 32 DSP (giả sử DSP bận 100%).

## 3. Huấn luyện

| Mục | Giá trị mặc định (`model/config.py`) |
|---|---|
| Nhãn | Ô chứa tâm hộp bao nhận lớp xe; hai xe cùng ô thì giữ xe lớn hơn; xe có cạnh < 4 px (ở ảnh vào mạng) thì ô đó bị bỏ qua khi tính loss |
| Loss | Cross-entropy từng ô, trọng số: nền 1, xe 10 (`--obj-weight`); `--balance` tăng thêm cho lớp hiếm |
| Tăng cường | Cắt ngẫu nhiên 75–100% rồi thu nhỏ, lật ngang, đổi độ sáng/tương phản, nhiễu; tâm xe biến đổi theo |
| Tối ưu | AdamW, lr 2e-3, OneCycle, 60 epoch, batch 64, seed 2027 |
| Chia dữ liệu | Theo nhóm ảnh (cùng video/camera): 75% train, 10% val, 15% test, bằng hàm băm nên ổn định |
| Lưu mô hình | Checkpoint có F1 val cao nhất |

## 4. Đánh giá

- Một dự đoán là đúng khi cùng lớp với một xe có nhãn và ô của hai bên lệch nhau không quá 1 ô theo mỗi chiều. Mỗi xe chỉ ghép với một dự đoán.
- Báo các chỉ số sau, theo từng lớp và từng góc camera:
  - Precision, Recall, F1;
  - F1 chỉ xét vị trí (bỏ qua loại xe);
  - Sai số đếm MAE (xe/ảnh).
- Dự đoán nằm cạnh một xe quá nhỏ (bị bỏ qua khi huấn luyện) không tính là dự đoán thừa.
- **Cổng quyết định 21/12** (F1 float, ô tô + xe máy, đo trên tập test giống cảnh demo `test_...`):
  - Từ 0,7 trở lên: đi tiếp.
  - Từ 0,5 đến dưới 0,7: thu hẹp phạm vi.
  - Dưới 0,5: chuyển sang phương án dự phòng B3c Class 1 Level 2.

## 5. Lượng tử hóa (giống Class 1)

| Đại lượng | Kiểu | Số bit phần lẻ |
|---|---|---|
| Ảnh vào | uint8 | f = 8 (x = pixel/256) |
| Ảnh xám | `Y = (77R + 150G + 29B) >> 8` (số nguyên, Pi và Python dùng chung) | – |
| Trọng số | int8 (conv1 có thể int16: `--conv1-bits 16`) | fw riêng mỗi tầng |
| Bias, tích lũy | int32 | f_in + fw |
| Activation | uint8 sau ReLU | f_out riêng mỗi tầng |
| Đổi thang | `y = clamp((acc + 2^(s-1)) >> s, 0, 255)`, `s = f_in + fw − f_out` | – |
| Logit head | int32, không dịch | – |
| Mã lớp | argmax 5 logit; bằng điểm lấy chỉ số nhỏ hơn | – |

- Tiêu chí đề xuất: F1 số nguyên không thấp hơn F1 float quá khoảng 2 điểm phần trăm; nếu tụt nhiều hơn thì dùng conv1 int16 hoặc QAT (Brevitas).
- `golden_int.py` là chuẩn bit-exact cho RTL; `quantize.py` kiểm tra nó khớp từng bit với một cách tính thứ hai bằng PyTorch.

## 6. Ngân sách phần cứng (ước lượng)

| Hạng mục | Ước lượng |
|---|---|
| Trọng số int8 | khoảng 15 KB |
| Bộ đệm activation lớn nhất | 18 KB (gộp MaxPool vào đầu ra conv1); 72 KB nếu không gộp |
| Ảnh vào | 9.216 byte (xám 96×96) |
| BRAM tổng, kể cả bộ đệm đôi | khoảng 60 KB, dưới một phần ba BRAM của XC7S25 (~202 KB) |
| Truyền SPI ảnh xám | khoảng 14,7 ms ở 5 MHz (cần đo trên board) |
| Kết quả trả về | 144 byte mã lớp + 4 byte số chu kỳ |
