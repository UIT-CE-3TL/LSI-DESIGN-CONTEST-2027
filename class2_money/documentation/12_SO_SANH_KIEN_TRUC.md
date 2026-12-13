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

## 4. Kết quả vòng sàng lọc (12/12/2026)

12 biến thể × 20 epoch, cùng 4 bộ công khai, cùng tăng cường (có lệch cân bằng trắng), seed 2027; chạy trên laptop của nhóm (`sang_loc_b`
4 mạng lớn, `sang_loc_a` 8 mạng nhỏ), gộp bằng `python model/thi_nghiem.py --gop sang_loc_a,sang_loc_b --name sang_loc`.
Bảng đầy đủ (kể cả độ phủ, đọc được, từng lớp): [`../docs/so_sanh_kien_truc.md`](../docs/so_sanh_kien_truc.md).

| Mạng | Tầng | Đúng val % | **Đúng test % (nguồn khác)** | Rủi ro 1 lần nhìn % | Triệu MAC | KB int8 |
|---|---|---|---|---|---|---|
| **`E8_64c`** | 8P-16P-32P-32-64P | 83,5 | **69,5** | **12,1** | 5,02 | 44,0 |
| `M16_64c` | 16P-32P-64P-64P | 88,3 | 67,1 | 17,9 | 13,58 | 70,8 |
| **`P5_64c`** | 8P-16P-32P-32P-64P | 79,2 | 65,4 | 18,9 | 4,13 | 36,3 |
| `M12_64c` | 12P-24P-48P-48P | 85,0 | 65,2 | 20,1 | 7,97 | 41,8 |
| `D8_64c` | 8P-16P-32P-32P-64 | 79,9 | 62,4 | 26,8 | 4,14 | 44,0 |
| `M8_64c` (đề xuất ban đầu) | 8P-16P-32P-32P | 77,0 | 61,1 | 17,8 | 3,84 | 20,4 |
| `D8_48c` | 8P-16P-32P-32P-64 | 73,6 | 58,3 | 23,4 | 2,33 | 39,5 |
| `B3c_32c` | 16P-32P-64P-128 | 83,1 | 57,4 | 22,5 | 4,00 | 117,9 |
| `M8_48c` | 8P-16P-32P-32P | 72,7 | 55,0 | 37,4 | 2,16 | 18,2 |
| `T4_64c` | 4P-8P-16P-16P | 60,2 | 52,8 | 22,7 | 1,18 | 6,5 |
| `M8_32c` | 8P-16P-32P-32P | 68,0 | 52,3 | 30,6 | 0,96 | 16,6 |
| `M8_64g` (ảnh xám) | 8P-16P-32P-32P | 52,3 | 43,2 | 7,9 | 3,25 | 20,3 |

![So sánh kiến trúc](../model/figures/so_sanh_kien_truc.png)

**Đọc bảng:**
1. **`E8_64c` đứng đầu cả hai tiêu chí quan trọng nhất**: đúng nhất trên test khác nguồn (69,5%) và rủi ro thấp nhất (12,1%), chỉ với
   5 triệu MAC, ít hơn gần 3 lần `M16_64c`. Điểm riêng của nó là **cặp conv kép ở 8×8** (32 rồi 64 kênh trước pool cuối): thêm độ sâu ở
   độ phân giải vừa phải có lợi hơn làm mạng rộng ra (M12, M16) hay thêm conv ở 4×4 (D8).
2. **Ảnh 64×64 hơn hẳn 48 và 32** (M8: 61,1 / 55,0 / 52,3%). Hoa văn, chữ số nhỏ trên tờ tiền cần độ phân giải. B3c của Class 1 (32×32)
   đúng val cao (83,1%) nhưng test khác nguồn chỉ 57,4%: **không dùng lại nguyên B3c được**.
3. **Màu là đặc trưng không bỏ được**: ảnh xám tụt còn 43,2%.
4. **Rộng hơn không giúp nhiều**: M12, M16 đúng val cao nhất (85–88%) nhưng test không hơn E8. Học thuộc dữ liệu train nhiều hơn,
   không tổng quát hơn.
5. **Hai tờ khó nhất: 5.000 và 10.000** (E8: 42,6% và 48,7% trên test). Tờ 1.000, 100.000 cũng dưới 60%. Đây là chỗ dữ liệu tự quay phải tập trung.
6. Ngưỡng chung T = 2,0 quá cao với các mạng này: chỉ 20–34% khung có tiền là "chắc", và sau bỏ phiếu chỉ đọc được khoảng 5% chuỗi val.
   Vòng chung kết chọn T riêng cho từng mạng trên val (`chon_nguong.py`).
7. Một lần chạy dao động khoảng ±1–2 điểm, nên P5 (65,4%) và M12 (65,2%) coi như ngang nhau; E8 hơn nhóm sau rõ hơn mức dao động.

**Giữ lại cho vòng chung kết:** `E8_64c` (ứng viên chính), `P5_64c` (rẻ nhất trong nhóm đầu: 4,1 triệu MAC, 36 KB), `M16_64c` (mốc trên,
để biết mạng nhỏ thua mạng to bao nhiêu).

## 5. Vòng chung kết và mạng cuối cùng

Các mạng giữ lại được (`python model/chung_ket.py --only E8_64c,P5_64c,M16_64c`, chạy trên laptop): thêm bộ BlindTrix vào train/val
(dữ liệu **D2**), huấn luyện 40 epoch × 2 seed (xem độ dao động), PTQ INT8, QAT INT8, QAT INT4 (conv1, fc giữ INT8), chọn ngưỡng bỏ phiếu
trên val, chấm bằng golden số nguyên (= FPGA). Bảng tự sinh: [`../docs/chung_ket.md`](../docs/chung_ket.md). **Mạng đi thi chốt bằng
dữ liệu tự quay** (camera thật, tờ thật), không chỉ bằng dữ liệu công khai.

### 5.1 Kết quả (12–13/12/2026, dữ liệu D2, test = hoang1910)

| Mạng | Bản số nguyên | KB trọng số | Triệu MAC | Đúng val % | **Đúng test %** | Rủi ro 1 lần nhìn % | Đọc sai sau bỏ phiếu % (val) | Đọc được % (val) |
|---|---|---|---|---|---|---|---|---|
| `E8_64c` | PTQ int8 | 44,5 | 5,02 | 85,5 | 72,6 | 18,0 | 0,7 | 24,9 |
| `E8_64c` | QAT int8 | 44,5 | 5,02 | 86,7 | **76,2** | 15,9 | 0,7 | 28,3 |
| `E8_64c` | QAT int4 | 27,8 | 5,02 | 85,4 | 74,0 | 18,7 | 0,8 | 26,3 |
| `P5_64c` (seed 2) | PTQ int8 | 36,8 | 4,13 | 84,0 | **76,3** | 17,1 | 1,0 | 25,3 |
| `P5_64c` (seed 2) | QAT int8 | 36,8 | 4,13 | 85,4 | 75,7 | 20,9 | 0,8 | 28,1 |
| `P5_64c` (seed 2) | QAT int4 | 20,1 | 4,13 | 83,6 | 72,7 | 24,4 | 0,9 | 27,9 |
| `M16_64c` | PTQ int8 | 71,3 | 13,58 | 92,5 | **82,7** | 14,4 | 1,0 | 39,6 |
| `M16_64c` | QAT int8 | 71,3 | 13,58 | 92,9 | 82,3 | 15,8 | 0,8 | 40,4 |
| `M16_64c` | **QAT int4** | **41,4** | 13,58 | 92,6 | **82,5** | **11,8** | **0,6** | 36,9 |

![Vòng chung kết](../model/figures/bd_chung_ket.png)

**Đọc bảng:**
1. **Hai seed gần như trùng nhau** (đúng val float: E8 86,3 / 86,3%; P5 84,4 / 84,7%; M16 92,2 / 92,2%). Dao động do khởi tạo nhỏ hơn
   khác biệt giữa các mạng, nên thứ hạng dưới đây đáng tin hơn vòng sàng lọc (một seed).
2. **`M16_64c` dẫn đầu rõ**: đúng test 82–83%, hơn E8 và P5 khoảng 6 điểm ở mọi bản số nguyên, rủi ro thấp nhất. Kết luận này **ngược với vòng
   sàng lọc D1** (mục 4, ý 4: "rộng hơn không giúp nhiều"). Lý do: xem 5.2.
3. **Quy tắc INT4** (dùng INT4 chỉ khi đúng giảm ≤ 1 điểm % so với bản INT8 tốt nhất và đọc sai không tăng):
   - `M16_64c`: **đạt**. Test 82,5% so với 82,7% (−0,2 điểm), val 92,6 so với 92,9% (−0,3), đọc sai 0,6% (thấp nhất trong 3 bản),
     trọng số giảm từ 71,3 còn 41,4 KB.
   - `E8_64c`: không đạt (74,0 so với 76,2%, −2,2 điểm). `P5_64c`: không đạt (72,7 so với 76,3%, −3,6 điểm; rủi ro tăng lên 24,4%).
   - Mạng càng nhỏ thì càng "thiếu chỗ" để bù sai số làm tròn 4 bit; mạng rộng dư tham số nên chịu được.
4. **QAT int8 không luôn hơn PTQ int8**: hơn ở E8 (+3,6 điểm test), ngang ở M16 và P5. Chênh lệch vài phần mười điểm nằm trong dao động nên
   không kết luận.
5. **"Đọc được" sau bỏ phiếu chỉ 25–40% chuỗi val**: phần còn lại thiết bị im lặng (người dùng giơ lại tờ). Đây là cái giá của ngưỡng an toàn
   (đọc sai ≤ 1%). Dữ liệu tự quay đúng camera, đúng cách giơ tờ là cách chính để nâng con số này mà không tăng đọc sai.

### 5.2 Đổi dữ liệu D1 → D2 thì thứ hạng đổi

Chạy lại đúng vòng sàng lọc (12 mạng, 20 epoch, cùng seed, cùng tăng cường) với dữ liệu D2: `python model/thi_nghiem.py --round sang_loc_d2`,
rồi `--doi-chieu sang_loc,sang_loc_d2`. Tập test (hoang1910) giống hệt nhau nên cột test so trực tiếp được.

| Mạng | Triệu MAC | Đúng test D1 % | Đúng test D2 % | Thay đổi (điểm) | Hạng D1 → D2 |
|---|---|---|---|---|---|
| `M16_64c` | 13,58 | 67,1 | **77,3** | **+10,2** | 2 → 1 |
| `M12_64c` | 7,97 | 65,2 | 73,5 | +8,3 | 4 → 2 |
| `E8_64c` | 5,02 | 69,5 | 68,1 | −1,4 | 1 → 3 |
| `P5_64c` | 4,13 | 65,4 | 66,5 | +1,1 | 3 → 4 |
| `D8_64c` | 4,14 | 62,4 | 65,8 | +3,4 | 5 → 5 |
| `M8_64c` | 3,84 | 61,1 | 64,7 | +3,6 | 6 → 6 |
| `B3c_32c` | 4,00 | 57,4 | 59,3 | +1,9 | 8 → 7 |
| `T4_64c` | 1,18 | 52,8 | 58,3 | +5,5 | 10 → 8 |
| `M8_48c` | 2,16 | 55,0 | 58,2 | +3,2 | 9 → 9 |
| `D8_48c` | 2,33 | 58,3 | 57,3 | −1,0 | 7 → 10 |
| `M8_64g` | 3,25 | 43,2 | 51,3 | +8,1 | 12 → 11 |
| `M8_32c` | 0,96 | 52,3 | 50,3 | −2,0 | 11 → 12 |

![D1 so với D2](../model/figures/bd_kien_truc.png)

- **Thêm dữ liệu có lợi nhất cho mạng rộng** (M16 +10,2, M12 +8,3 điểm). Hai mạng đứng đầu vòng D1 gần như đứng yên (E8 −1,4, P5 +1,1);
  các mạng 8 kênh khác tăng 3–5 điểm. Cách giải thích hợp lý (chưa kiểm chứng riêng, mỗi mạng mới chạy một seed ở vòng này): với D1 ít ảnh,
  mạng rộng học thuộc train; có thêm BlindTrix (nhiều nền, nhiều cách chụp) thì phần tham số dư được dùng để tổng quát, còn mạng hẹp sớm
  chạm trần năng lực.
- **Hệ quả cho cách làm:** chọn kiến trúc phải làm lại khi dữ liệu đổi. Kết luận của vòng sàng lọc D1 (E8 tốt nhất) không còn đúng với D2.
  Vì vậy bảng nào trong repo cũng có cột **Dữ liệu**.
- Học 40 epoch thay vì 20 cũng giúp: M16 PTQ int8 từ 77,3% (sàng lọc D2, 20 epoch, float) lên 82,7% (chung kết, 40 epoch, golden số nguyên).
- **Lớp khó vẫn là 10.000** (sàng lọc D2, M16: 32% trên test), rồi 500.000 (63%), 5.000 (67%), 100.000 (70%). Ảnh xám (M8_64g) tụt mạnh ở 20.000 và
  200.000 (12%): hai tờ này phân biệt chủ yếu nhờ màu.

![Từng mệnh giá](../model/figures/bd_tung_lop.png)

### 5.3 Quyết định tạm thời (13/12/2026)

- **Ứng viên chính: `M16_64c` QAT INT4** (`M16_64c_ck_w4f8`): đúng nhất, rủi ro thấp nhất, đọc sai thấp nhất, 41,4 KB trọng số (vừa BRAM 202 KB).
- **Dự phòng: `E8_64c` QAT INT8** (`E8_64c_ck_q8`): đúng thấp hơn khoảng 6 điểm nhưng chỉ 5,0 triệu MAC (ít hơn M16 2,7 lần).
- Chi phí phần cứng của M16 (ước lượng, chưa tổng hợp): bản H2b 8 làn × 9 phép nhân/chu kỳ → khoảng 13,58 triệu / 72 ≈ 189 nghìn chu kỳ ≈ 9,4 ms
  ở 20 MHz cho phần conv; E8 khoảng 3,5 ms. Cả hai đủ nhanh cho bỏ phiếu 5 khung. INT4 trên LUT: 8 làn × 733 LUT ≈ 5,9 nghìn LUT (40% chip);
  INT8 trên DSP: 8 làn × 9 = 72/80 DSP. Chọn cách hiện thực ở bước tổng hợp Vivado (mục 5.2 của `VIEC_CUA_BAN.md`).
- **Chốt cuối sau khi huấn luyện lại với dữ liệu D3** (D2 + video tự quay): chạy lại chung kết M16 và E8 trên D3, chấm bằng tập test tự quay
  (tờ `t05`, `t06`, khu `b02`) và hoang1910.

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

## 4. Kết quả vòng sàng lọc (12/12/2026)

12 biến thể × 20 epoch, cùng 4 bộ công khai, cùng tăng cường (có lệch cân bằng trắng), seed 2027; chạy trên laptop của nhóm (`sang_loc_b`
4 mạng lớn, `sang_loc_a` 8 mạng nhỏ), gộp bằng `python model/thi_nghiem.py --gop sang_loc_a,sang_loc_b --name sang_loc`.
Bảng đầy đủ (kể cả độ phủ, đọc được, từng lớp): [`../docs/so_sanh_kien_truc.md`](../docs/so_sanh_kien_truc.md).

| Mạng | Tầng | Đúng val % | **Đúng test % (nguồn khác)** | Rủi ro 1 lần nhìn % | Triệu MAC | KB int8 |
|---|---|---|---|---|---|---|
| **`E8_64c`** | 8P-16P-32P-32-64P | 83,5 | **69,5** | **12,1** | 5,02 | 44,0 |
| `M16_64c` | 16P-32P-64P-64P | 88,3 | 67,1 | 17,9 | 13,58 | 70,8 |
| **`P5_64c`** | 8P-16P-32P-32P-64P | 79,2 | 65,4 | 18,9 | 4,13 | 36,3 |
| `M12_64c` | 12P-24P-48P-48P | 85,0 | 65,2 | 20,1 | 7,97 | 41,8 |
| `D8_64c` | 8P-16P-32P-32P-64 | 79,9 | 62,4 | 26,8 | 4,14 | 44,0 |
| `M8_64c` (đề xuất ban đầu) | 8P-16P-32P-32P | 77,0 | 61,1 | 17,8 | 3,84 | 20,4 |
| `D8_48c` | 8P-16P-32P-32P-64 | 73,6 | 58,3 | 23,4 | 2,33 | 39,5 |
| `B3c_32c` | 16P-32P-64P-128 | 83,1 | 57,4 | 22,5 | 4,00 | 117,9 |
| `M8_48c` | 8P-16P-32P-32P | 72,7 | 55,0 | 37,4 | 2,16 | 18,2 |
| `T4_64c` | 4P-8P-16P-16P | 60,2 | 52,8 | 22,7 | 1,18 | 6,5 |
| `M8_32c` | 8P-16P-32P-32P | 68,0 | 52,3 | 30,6 | 0,96 | 16,6 |
| `M8_64g` (ảnh xám) | 8P-16P-32P-32P | 52,3 | 43,2 | 7,9 | 3,25 | 20,3 |

![So sánh kiến trúc](../model/figures/so_sanh_kien_truc.png)

**Đọc bảng:**
1. **`E8_64c` đứng đầu cả hai tiêu chí quan trọng nhất**: đúng nhất trên test khác nguồn (69,5%) và rủi ro thấp nhất (12,1%), chỉ với
   5 triệu MAC, ít hơn gần 3 lần `M16_64c`. Điểm riêng của nó là **cặp conv kép ở 8×8** (32 rồi 64 kênh trước pool cuối): thêm độ sâu ở
   độ phân giải vừa phải có lợi hơn làm mạng rộng ra (M12, M16) hay thêm conv ở 4×4 (D8).
2. **Ảnh 64×64 hơn hẳn 48 và 32** (M8: 61,1 / 55,0 / 52,3%). Hoa văn, chữ số nhỏ trên tờ tiền cần độ phân giải. B3c của Class 1 (32×32)
   đúng val cao (83,1%) nhưng test khác nguồn chỉ 57,4%: **không dùng lại nguyên B3c được**.
3. **Màu là đặc trưng không bỏ được**: ảnh xám tụt còn 43,2%.
4. **Rộng hơn không giúp nhiều**: M12, M16 đúng val cao nhất (85–88%) nhưng test không hơn E8. Học thuộc dữ liệu train nhiều hơn,
   không tổng quát hơn.
5. **Hai tờ khó nhất: 5.000 và 10.000** (E8: 42,6% và 48,7% trên test). Tờ 1.000, 100.000 cũng dưới 60%. Đây là chỗ dữ liệu tự quay phải tập trung.
6. Ngưỡng chung T = 2,0 quá cao với các mạng này: chỉ 20–34% khung có tiền là "chắc", và sau bỏ phiếu chỉ đọc được khoảng 5% chuỗi val.
   Vòng chung kết chọn T riêng cho từng mạng trên val (`chon_nguong.py`).
7. Một lần chạy dao động khoảng ±1–2 điểm, nên P5 (65,4%) và M12 (65,2%) coi như ngang nhau; E8 hơn nhóm sau rõ hơn mức dao động.

**Giữ lại cho vòng chung kết:** `E8_64c` (ứng viên chính), `P5_64c` (rẻ nhất trong nhóm đầu: 4,1 triệu MAC, 36 KB), `M16_64c` (mốc trên,
để biết mạng nhỏ thua mạng to bao nhiêu).

## 5. Vòng chung kết và mạng cuối cùng

Các mạng giữ lại được (`python model/chung_ket.py --only E8_64c,P5_64c,M16_64c`, chạy trên laptop): thêm bộ BlindTrix vào train/val,
huấn luyện 40 epoch × 2 seed (xem độ dao động), PTQ INT8, QAT INT8, QAT INT4 (conv1, fc giữ INT8), chọn ngưỡng bỏ phiếu trên val, chấm
bằng golden số nguyên (= FPGA). Bảng tự sinh: [`../docs/chung_ket.md`](../docs/chung_ket.md). **Mạng đi thi chốt bằng dữ liệu tự quay** (camera thật, tờ thật), không chỉ bằng dữ liệu công khai.

← [11_GIAI_THICH_CODE.md](11_GIAI_THICH_CODE.md) · [Mục lục](README.md) · [13_CHE_DO_2.md](13_CHE_DO_2.md) →
