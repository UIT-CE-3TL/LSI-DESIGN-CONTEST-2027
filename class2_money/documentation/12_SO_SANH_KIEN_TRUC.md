# 12 – So sánh nhiều kiến trúc và chọn mạng

← [11_GIAI_THICH_CODE.md](11_GIAI_THICH_CODE.md) · [Mục lục](README.md) · [13_CHE_DO_2.md](13_CHE_DO_2.md) →

Giống vòng chọn B3c của Class 1 (`class1_level2/docs/so_sanh_mo_hinh.md`): thử **nhiều kiến trúc**, chấm cùng một cách, rồi giữ lại
vài bản tốt nhất cho vòng sau. Bảng số tự sinh nằm ở [`../docs/so_sanh_kien_truc.md`](../docs/so_sanh_kien_truc.md) (không sửa tay);
chương này giải thích **thử gì, chấm thế nào, đọc bảng ra sao, chọn theo luật nào**.

## 1. Các họ kiến trúc (`model/config.py` → `ARCHS`)

Mọi mạng chỉ dùng Conv 3×3 + ReLU, MaxPool 2×2, Linear (đúng quy ước repo), nên **cùng một lõi RTL** chạy được tất cả (chương 14).
Ký hiệu tầng: `8P` = conv 3×3 ra 8 kênh rồi MaxPool; `64` = conv 64 kênh, không pool.

| Họ | Tầng | Ý tưởng | Hỏi câu gì |
|---|---|---|---|
| `T4` | 4P-8P-16P-16P | Tí hon | Mạng nhỏ nhất có đủ không? |
| `M8` | 8P-16P-32P-32P | Đề xuất ban đầu, thân giống F8 của `class2_vehicle/` | Mốc so sánh |
| `M12`, `M16` | rộng 1,5 và 2 lần M8 | Thêm kênh | Rộng hơn có đáng không? |
| `D8` | M8 + conv 64 ở 4×4 | Ý tưởng B3c: thêm sức học ở độ phân giải thấp nhất, gần như không tốn MAC | Thêm "độ sâu rẻ" có lợi không? |
| `E8` | 8P-16P-32P-32-64P | Ý tưởng E2_lite: cặp conv kép ở 8×8 | Conv kép ở giữa có lợi không? |
| `P5` | 8P-16P-32P-32P-64P | 5 lần pool, Linear rất nhỏ (ảnh 64 còn 2×2) | Bớt tham số tầng Linear có hại không? |
| `B3c` | 16P-32P-64P-128 | **Đúng kiến trúc Class 1**, ảnh 32×32 | Dùng lại nguyên B3c có đủ không? |

Kích thước ảnh vào thử 32, 48, 64 (cạnh phải chia hết cho 2^số lần pool) và ảnh xám (`M8_64g`). `python model/net.py --all` in bảng tham
số / MAC mọi kiến trúc ở mọi cỡ ảnh.

## 2. Chấm thế nào (`model/thi_nghiem.py`)

Mỗi biến thể được huấn luyện **cùng dữ liệu, cùng tăng cường, cùng seed, cùng số epoch**, rồi chấm mô hình float:

| Cột trong bảng | Nghĩa | Vì sao quan trọng |
|---|---|---|
| Đúng val % | Độ chính xác từng khung trên val (cùng các bộ dữ liệu với train, khác nhóm ảnh) | Mạng học được bài tới đâu |
| **Đúng test % (nguồn khác)** | Trên một bộ **chưa từng thấy** (dữ liệu công khai: cả bộ hoang1910: người khác, camera khác, phòng khác) | Thước đo "đem ra ngoài đời". Quan trọng nhất |
| Rủi ro 1 lần nhìn % | Trong các khung mạng "chắc" (lớp ≠ nền, margin ≥ T), bao nhiêu % sai | Đọc sai nguy hiểm hơn không đọc |
| Độ phủ % | Bao nhiêu % khung có tiền được đọc đúng và "chắc" | Rủi ro thấp mà độ phủ 0% thì vô dụng |
| Đọc sai / đọc được sau bỏ phiếu % (val) | Chạy `bo_phieu.py` trên các chuỗi khung webcam thật của val | Đúng thứ người dùng nghe |
| Tham số, triệu MAC, KB int8, ms | Chi phí phần cứng; ms = MAC ÷ (32 làn × 20 MHz) | Tốc độ, diện tích |

**Luật chọn** (theo thứ tự): (1) đúng test khác nguồn và rủi ro thấp; (2) đọc sai sau bỏ phiếu trên val; (3) ít MAC, ít trọng số.
Mạng lớn hơn chỉ được chọn khi hơn **rõ** (vài điểm %, không phải vài phần mười, vì một lần chạy dao động khoảng ±1 điểm).

## 3. Bài học từ vòng thử đầu (12/12): camera khác thì màu khác

Lần chạy đầu, mạng đúng ~75% trên val nhưng chỉ ~40% trên test khác nguồn. Ma trận nhầm lẫn: gần như mọi tờ của bộ test bị đoán là 50.000
hoặc 20.000. Xem ảnh thì bộ test **ám hồng tím** (cân bằng trắng của camera khác). Mạng đã học "màu tuyệt đối".

Cách sửa đã thử (chi tiết và số liệu: [`../docs/NHAT_KY.md`](../docs/NHAT_KY.md) 12/12):
- **Tăng cường lệch cân bằng trắng**: lúc huấn luyện nhân mỗi kênh R, G, B một hệ số ngẫu nhiên e^u, u ∈ [−0,25; 0,25], đổi độ bão hòa
  0,6–1,3 (`config.WB_JITTER`, `SAT_JITTER`, `data.augment`). Test khác nguồn 41,9% → 51,1%. **Dùng từ 12/12.**
- Cân bằng trắng tự động trên Pi (gray-world) trước khi vào mạng: 45,0%, kém hơn → không dùng.

Ý nghĩa cho thiết bị thật: dữ liệu tự quay phải có **cả video quay bằng chính camera của Pi** (hoặc camera sẽ dùng khi demo), và tập test
phải quay ở nơi/ánh sáng khác (`../docs/DU_LIEU.md`).

## 4. Kết quả vòng sàng lọc

Bảng đầy đủ: [`../docs/so_sanh_kien_truc.md`](../docs/so_sanh_kien_truc.md). Nhận xét và các mạng được giữ lại cho vòng chung kết ghi ở
mục này sau khi chạy xong (xem [`../docs/NHAT_KY.md`](../docs/NHAT_KY.md)).

## 5. Vòng chung kết và mạng cuối cùng

Các mạng giữ lại được: huấn luyện đủ epoch, chạy 2–3 seed (xem độ dao động), QAT INT8 và INT4, lượng tử hóa khớp từng bit, chọn ngưỡng
bỏ phiếu trên val, xuất `.mem`. **Mạng đi thi chốt bằng dữ liệu tự quay** (camera thật, tờ thật), không chỉ bằng dữ liệu công khai.

← [11_GIAI_THICH_CODE.md](11_GIAI_THICH_CODE.md) · [Mục lục](README.md) · [13_CHE_DO_2.md](13_CHE_DO_2.md) →
