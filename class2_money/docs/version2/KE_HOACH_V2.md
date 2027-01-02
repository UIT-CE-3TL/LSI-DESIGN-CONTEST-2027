# Kế hoạch version 2 (01/01/2027 → 31/01/2027)

Version 1 = toàn bộ những gì đã làm trong `class2_money/` tới 01/01/2027: [`../version1/`](../version1/). Version 2 phải **hơn version 1 ở những con số đo được**, và mỗi thay đổi phải có lý do.

**Yêu cầu của version 2 (Thắng chốt 02/01): cải thiện đồng thời cả ba mặt**, không đổi mặt này lấy mặt kia:

1. **Chính xác hơn**: đọc đúng nhiều hơn và đọc nhầm ít hơn, ở cảnh chuẩn, nền rối và trước camera Pi.
2. **Nhanh hơn**: FPGA, đường truyền và cả hệ thống.
3. **Ít tài nguyên hơn cho cùng một việc**: ít DSP hơn, ít năng lượng mỗi ảnh hơn, bộ nhớ trọng số không phình ra.

Luật: bản cuối **không được kém version 1 ở chỉ số chính nào**. Chỉ số nào không đạt thì ghi rõ trong báo cáo, không giấu. Bảng mục tiêu đầy đủ: [mục 5](#5-mục-tiêu-và-bảng-so-sánh).

Quy ước trong file này: **đo** = đã đo thật, **ước tính** = tính trên giấy, **mục tiêu** = muốn đạt, chưa đạt.

## 1. Vì sao cần version 2

| # | Vấn đề của version 1 | Bằng chứng (đo) |
|---|---|---|
| A | Chậm vì cách đọc dữ liệu, không phải vì thiếu bộ nhân | 72 bộ nhân nhưng chỉ làm 5,3 phép/chu kỳ (7 % công suất), vì mỗi cửa sổ 3×3 phải đọc tuần tự khoảng 13 chu kỳ |
| B | Xung 20 MHz thấp hơn khả năng mạch | WNS +31,78 ns trên chu kỳ 50 ns → đường dài nhất khoảng 18,2 ns, tương đương 54 MHz |
| C | Camera demo khác camera lúc học | Không có ảnh huấn luyện nào từ camera Pi. Demo 29/12: 2.000 và 5.000 khó đọc |
| D | Nhầm các tờ cùng tông màu | b04: 500.000 → 20.000 (54/215 ảnh), 2.000 → 1.000 (65/239), 50.000 → 10.000 (31/229) |
| E | Nền rối thì đọc kém | Bếp, ban công: đúng 36,8 % từng ảnh |
| F | Chỉ đọc tiền Việt | Thi ở Hokkaido, giám khảo cầm tiền Yên |
| G | Hai bộ dữ liệu chưa có giấy phép | 12,9 % ảnh train |
| H | Ảnh nền của bộ `monhauvd` lẫn tờ tiền nhỏ | 75/930 ảnh train, 20/174 ảnh val; sửa khi làm D6 |
| I | Chỉ đọc từng tờ, không cho biết tổng | Mạng trả lời một mệnh giá cho cả khung hình |
| J | Dùng gần hết DSP | 72/80 DSP (90 %), mỗi DSP chỉ làm một phép nhân 4×8 hoặc 8×8 bit trong khi bộ nhân là 25×18 bit |
| K | FPGA ngồi chờ trong lúc nhận ảnh | Nhận ảnh 24,9 ms rồi mới tính 129,2 ms, nối tiếp nhau |

## 2. Các ý tưởng, xếp theo thứ tự nên làm

| # | Ý tưởng | Sửa vấn đề | Cách làm | Lợi ích | Giá phải trả |
|---|---|---|---|---|---|
| **1** | **Đọc cả cửa sổ 3×3 trong 1 chu kỳ** | A | Chia mỗi bộ đệm ảnh thành 9 khối BRAM, mỗi khối giữ 1 trong 9 điểm của cửa sổ | 2.584.200 → khoảng 323.000 chu kỳ, **nhanh 8 lần** (ước tính, mục 3) | +2 RAMB36, thêm LUT để xoay dữ liệu, 0 DSP |
| **2** | **Cộng điểm nhiều lần nhìn** thay vì bỏ phiếu từng lần | D | Pi cộng logit của N khung rồi mới chọn mệnh giá | Trên test b04: 1 khung 83,3 % → 7 khung **89,2 %** (đo, chưa có ngưỡng an toàn) | 0 tài nguyên FPGA |
| **3** | **Dữ liệu từ chính camera Pi**, khóa phơi sáng | C, D | Quay buổi b05: 9 mệnh giá × ≥ 3 tờ, 2 người, 2 nơi | Chưa biết trước, phải đo | Khoảng 2 buổi quay |
| **4** | **Thêm tiền Yên** (ý của thầy) | F | Một mạng, 19 lớp: nền + 9 mệnh giá VND + 3 tờ (1.000, 5.000, 10.000) + 6 xu (1, 5, 10, 50, 100, 500). Làm tờ trước, xu sau | Đọc đủ các mệnh giá Yên thông dụng, hợp nơi thi | +2 RAMB36, +9.216 chu kỳ ở tầng fc (ước tính). Chỉ vào bản nộp nếu đạt điều kiện ở [`TIEN_YEN.md`](TIEN_YEN.md) mục 3 |
| 5 | Tăng xung 20 → 50 MHz và SPI 4 → 10 MHz | B | Khối MMCM có sẵn trong chip | Thêm 2,5 lần (ước tính) | Phải đạt lại timing và thử lại trên board |
| ~~6~~ | ~~Dùng một cỡ 8 bit cho mọi trọng số~~ | | **Không làm. Giữ 4 và 8 bit** (Thắng chốt 02/01) | Lý do ở mục 2.2 | |
| 7 | Học từ mạng lớn (distillation) | D | Mạng thầy lớn chạy trên laptop, M16 học theo; Class 1 đã có sẵn quy trình này | Chưa biết, phải đo | Chỉ tốn thời gian huấn luyện |
| 8 | Phạt nặng hơn các cặp hay nhầm | D | Tăng trọng số loss cho cặp 500k–20k, 2k–1k, 50k–10k | Chưa biết, phải đo | 0 |
| 9 | Vẽ hộp quanh tờ tiền rồi mới đọc | E, có IoU | Chạy mạng tìm tờ L8 trước, M16 sau, cùng một lõi | Có **IoU và mAP@0.5** như bài YOLO | Từng thử 14–15/12 và **kém hơn** (28 % so với 49 % ở bếp). Thầy không bắt buộc IoU (01/01), nên để sau cùng |
| **10** | **Cộng dồn từng tờ** (Thắng chốt 02/01) | I | Nút bật/tắt tính tổng; giơ lần lượt từng tờ, Pi cộng dồn. Chi tiết: mục 2.1 | Người dùng biết tổng số tiền mà không cần mạng tìm nhiều tờ | 0 tài nguyên FPGA; thêm code Pi và file âm thanh |
| **11** | **Ghép hai phép nhân vào một DSP** | J | Hai kênh ra cùng nhân với một điểm ảnh, nên ghép hai trọng số vào cổng 25 bit của DSP48E1, tính một lần rồi tách ra. Chi tiết: mục 2.3 | 72 → **36 DSP** với cùng tốc độ (ước tính) | Thêm LUT để tách kết quả, chưa biết bao nhiêu; phải viết RTL và chạy Vivado |
| **12** | **Vừa nhận ảnh mới vừa tính ảnh cũ** | K | Thêm một bộ đệm ảnh, hai bộ đệm đổi vai cho nhau | FPS gồm SPI = 1 / (khâu chậm nhất) thay vì 1 / (tổng): 24 → 40 FPS ở 20 MHz và SPI 4 MHz (ước tính) | Khoảng +3 RAMB36 (12.288 byte), sửa giao thức SPI. Một ảnh vẫn mất chừng đó thời gian, chỉ số ảnh mỗi giây tăng |

Ý 1, 2, 3, 10 và 11 là phần chính. Ý 4 tùy thuộc dữ liệu. Ý 5, 12 làm khi ý 1 xong. Ý 7, 8 chạy song song trên laptop. Ý 9 chỉ làm khi còn thời gian.

### 2.1. Ý 10: cộng dồn từng tờ

| Chế độ | Máy làm gì |
|---|---|
| **OFF** (mặc định khi bật máy) | Đọc từng tờ như version 1: "năm mươi nghìn đồng" |
| **ON** | Đọc tờ vừa giơ rồi đọc tổng: "hai mươi nghìn, tổng bảy mươi nghìn đồng" |
| Bấm OFF → ON | Nói "bật tính tổng", tổng bắt đầu từ 0 |
| Bấm ON → OFF | Đọc tổng cuối một lần, nói "tắt tính tổng", rồi **xóa tổng** |

**Nút:** SW5 trên ZERO7, nối GPIO20 của Pi (`docs/hardware.md`). Pi đọc nút, không sửa RTL. Phải thử trên board: mức điện khi bấm, chống dội phím, và FPGA có để yên chân này không.

**Luật cộng, để không sai tổng:**

1. Một lần giơ chỉ cộng **một lần**. Tờ phải rời khung (thấy nền liên tiếp) thì tờ sau mới được cộng, kể cả khi hai tờ cùng mệnh giá.
2. Chưa rời khung mà máy đổi ý (đọc 20.000 rồi đổi thành 500.000) thì **thay** số vừa cộng, không cộng thêm. `bo_phieu.py` hiện báo "đọc" lần nữa trong trường hợp này, nên phần cộng phải phân biệt được.
3. "Chưa rõ" thì không cộng.
4. Không trộn VND và Yên trong cùng một tổng.

**Rủi ro:** đang cầm tờ mà máy thấy "nền" 3 lần liên tiếp (khoảng 0,5 giây) thì coi như tờ đã rời khung và sẽ cộng lần hai. Cần đo trên video thật, có thể tăng số lần khi ở chế độ ON.

**Cần thêm âm thanh:** từng từ số, "tổng", "bật tính tổng", "tắt tính tổng". Bộ giọng AI hiện chỉ có 9 câu mệnh giá và 3 câu trạng thái. Hàm đọc số (`doc_so.py`) đã có.

**Kiểm tra:** mô phỏng chuỗi kết quả (hai tờ giống nhau, máy đổi ý, chưa rõ, tắt giữa chừng), rồi thử thật 20 lượt, mỗi lượt 5 tờ; ghi số lượt tổng đúng, số lần cộng thừa và thiếu.

### 2.2. Vì sao giữ trọng số 4 và 8 bit

| | 4/8 bit (conv1, fc 8 bit; conv2–4 4 bit) | Tất cả 8 bit |
|---|---|---|
| ROM trọng số | 9 RAMB36 | 16 RAMB36 |
| Accuracy b04 (đo) | 83,3 % | 85,4 % |
| Accuracy `hoang1910` (đo) | **86,7 %** | 85,7 % |
| Ghép 2 phép nhân/DSP | Cộng đủ 9 tích rồi mới tách **một lần** | Phải tách **từng tích** trước khi cộng, tốn LUT hơn |

- Độ chính xác hai bản hơn kém nhau tùy tập, nên bản 4/8 bit có lợi hơn về tài nguyên. Phần kém 2,1 điểm ở b04 phải bù bằng dữ liệu và huấn luyện (ý 3, 7, 8).
- Giữ 8 bit ở conv1 có cơ sở: Schroeder 2026 ([`TAI_LIEU_THAM_KHAO.md`](TAI_LIEU_THAM_KHAO.md), F1) cho thấy vài lớp đầu nhạy nhất khi giảm bit. Bài đó dùng EfficientNet-B0 và lượng tử hóa sau huấn luyện, khác mạng của nhóm (conv thường, có QAT), nên chỉ dùng làm định hướng.
- Thầy từng gợi ý một cỡ 8 bit cho gọn. Khi báo cáo thầy thì đưa bảng trên làm lý do.

### 2.3. Ý 11: ghép hai phép nhân vào một DSP

Tám làn tính của `conv_engine` dùng **chung một cửa sổ ảnh**, mỗi làn một bộ trọng số. Vì vậy hai làn cạnh nhau tính được bằng một bộ nhân:

`P = (w1·2^16 + w0) · x = (w1·x)·2^16 + w0·x`, lấy 16 bit thấp ra `w0·x`, phần còn lại là `w1·x`.

Đã kiểm tra **số học** bằng `model/danh_gia/kiem_tra_ghep_dsp.py` (02/01):

| | Số ca thử | Sai | Cổng A cần (DSP48E1 có 25 bit) |
|---|---|---|---|
| Trọng số 4 bit, dời 16 bit, mọi trường hợp | 57.600 | 0 | 20 bit |
| Trọng số 8 bit, dời 17 bit, mọi trường hợp | 16.646.400 | 0 | 25 bit, vừa khít |
| 4 bit: cộng 9 tích rồi tách một lần | 2.000.000 (ngẫu nhiên) | 0 | |
| 8 bit: cộng 9 tích rồi tách một lần | 2.000.000 (ngẫu nhiên) | 88.984 | Không làm được, phải tách từng tích |

conv1 vẫn là 8 bit nên mạch dùng chung phải theo cách tách từng tích, hoặc có hai đường. **Chưa viết RTL, chưa biết LUT và timing.** Cơ sở: kỹ thuật này đã có trong tài liệu (F2).

36 DSP dư ra có hai cách dùng: để trống (ít tài nguyên), hoặc tăng lên 16 làn cho nhanh gấp đôi. Chọn **để trống**, vì sau ý 1 phần chậm nhất là SPI chứ không phải bộ nhân.

## 3. Tính tốc độ dự kiến (ước tính, chưa viết mạch)

Số cửa sổ 3×3 phải tính = (số điểm ảnh) × (kênh vào) × (kênh ra / 8 làn):

| Tầng | Điểm ảnh | Kênh vào | Nhóm 8 kênh ra | Số cửa sổ | V1: ×13 chu kỳ | V2: ×1 chu kỳ |
|---|---|---|---|---|---|---|
| conv1 | 64×64 | 3 | 2 | 24.576 | 319.488 | 24.576 |
| conv2 | 32×32 | 16 | 4 | 65.536 | 851.968 | 65.536 |
| conv3 | 16×16 | 32 | 8 | 65.536 | 851.968 | 65.536 |
| conv4 | 8×8 | 64 | 8 | 32.768 | 425.984 | 32.768 |
| fc | | | | | 10.240 | 10.240 |
| Nạp trọng số, chuyển tầng | | | | | 124.552 | 124.552 |
| **Tổng** | | | | 188.416 | **2.584.200** (đo) | **323.208** |

| Cấu hình | FPGA | SPI | Cộng | FPS của máy | FPS gồm SPI |
|---|---|---|---|---|---|
| Version 1 (đo) | 129,2 ms | 24,9 ms | 154,1 ms | 7,7 | 6,5 |
| V2: ý 1, vẫn 20 MHz, SPI 4 MHz | 16,2 ms | 24,9 ms | 41,1 ms | 62 | 24 |
| V2: ý 1 + 12, 20 MHz, SPI 4 MHz | 16,2 ms | 24,9 ms | 41,1 ms | 62 | 40 |
| V2: ý 1 + 5, 50 MHz, SPI 10 MHz | 6,5 ms | 9,8 ms | 16,3 ms | 155 | 61 |

Thêm tiền Yên (19 lớp) thì tầng fc thêm 9.216 chu kỳ, tức 0,46 ms ở 20 MHz.

Camera Pi chạy 30 khung/giây, nên FPS toàn hệ thống **không thể vượt 30**. Sau ý 1, phần chậm nhất là SPI chứ không còn là FPGA.

## 4. Tài nguyên dự kiến (ước tính)

| Cấu hình | RAMB36 / 45 | DSP / 80 |
|---|---|---|
| Version 1 (đo) | 33 | 72 |
| V2: ý 1 | 35 | 72 |
| V2: ý 1 + 11 | 35 | **36** |
| V2: ý 1 + 11 + tiền Yên 19 lớp | 37 | **36** |
| V2: ý 1 + 11 + tiền Yên + 12 | 40 | **36** |

Cả bốn đều vừa chip. RAMB36 tăng vì bộ đệm phải chia nhỏ để đọc 9 điểm một lúc; đây là chỗ duy nhất version 2 tốn hơn version 1, cần giải thích trong báo cáo bằng số FPS trên mỗi RAMB36.

## 5. Mục tiêu và bảng so sánh

"Phải đạt" là mức tối thiểu để nói version 2 hơn version 1. "Phấn đấu" là mức muốn tới. Cả hai là **đề xuất, chưa đạt**. Cột cuối điền khi đo xong.

**A. Độ chính xác (một khung, chưa bỏ phiếu)**

| Chỉ số | Version 1 | Phải đạt | Phấn đấu | Ý nào giúp | V2 (đo) |
|---|---|---|---|---|---|
| Accuracy b04 (cảnh chuẩn) | 83,3 % | ≥ 90 % | ≥ 95 % | 3, 7, 8 | |
| Precision / Recall / F1 b04 | 85,0 / 84,0 / 84,0 % | ≥ 90 % cả ba | ≥ 95 % | 3, 7, 8 | |
| mAP phân loại b04 | 93,3 % | ≥ 96 % | ≥ 98 % | 3, 7 | |
| Recall của lớp yếu nhất b04 | 63,3 % (500.000) | ≥ 80 % | ≥ 90 % | 3, 8 | |
| Accuracy `hoang1910` (ảnh người khác) | 86,7 % | ≥ 90 % | ≥ 93 % | 3, 7 | |
| Accuracy b02 (bếp, ban công, nền rối) | 36,8 % | ≥ 55 % | ≥ 70 % | 3, dữ liệu nền rối | |
| Accuracy camera Pi (b05 test) | chưa có, chấm cả V1 | ≥ 90 % | ≥ 95 % | 3 | |

**B. An toàn (sau ngưỡng và gộp nhiều khung)**

| Chỉ số | Version 1 | Phải đạt | Phấn đấu | Ý nào giúp | V2 (đo) |
|---|---|---|---|---|---|
| Đọc đúng mỗi lần giơ, b04 | 87,5 % (48 lần) | ≥ 93 % | ≥ 97 % | 2 | |
| Đọc nhầm mỗi lần giơ, b04 | 2,1 % (1/48) | ≤ 2 % | ≤ 1 % | 2, 8 | |
| Thử thật 1.000 lần: đúng / nhầm / không đọc | chưa đo | đúng ≥ 91,25 % (mốc ICERA 2024) | ≥ 95 %, nhầm ≤ 1 % | tất cả | |
| Cộng dồn: số lượt tổng đúng (20 lượt × 5 tờ) | không có | ≥ 18/20 | 20/20 | 10 | |

**C. Tốc độ**

| Chỉ số | Version 1 | Phải đạt | Phấn đấu | Ý nào giúp | V2 (đo) |
|---|---|---|---|---|---|
| Chu kỳ mỗi ảnh | 2.584.200 | ≤ 400.000 | ≤ 335.000 | 1 | |
| Thời gian FPGA mỗi ảnh | 129,2 ms | ≤ 20 ms | ≤ 7 ms | 1, 5 | |
| FPS của máy | 7,7 | ≥ 50 | ≥ 140 | 1, 5 | |
| FPS gồm SPI | 6,5 | ≥ 24 | ≥ 40 | 1, 5, 12 | |
| FPS toàn hệ thống | chưa đo, phải đo V1 trước | ≥ 20 | ≥ 28 (camera chỉ cho 30) | 1, 12 | |
| Từ lúc thấy hình tới lúc có kết quả | chưa đo | ≤ 0,5 s | ≤ 0,3 s | 1, 2 | |

**D. Tài nguyên và năng lượng**

| Chỉ số | Version 1 | Phải đạt | Phấn đấu | Ý nào giúp | V2 (đo) |
|---|---|---|---|---|---|
| DSP | 72 / 80 (90 %) | ≤ 72 | **≤ 40 (50 %)** | 11 | |
| LUT | 3.960 / 14.600 (27 %) | ≤ 7.300 (50 %) | ≤ 5.000 | 1, 11 làm tăng, phải giữ thấp | |
| FF | 2.298 / 29.200 (8 %) | ≤ 5.000 | ≤ 4.000 | | |
| RAMB36 | 33 / 45 (73 %) | ≤ 40 | ≤ 37 | giữ trọng số 4 bit | |
| Bộ nhớ trọng số | khoảng 39,7 KB | ≤ 50 KB khi có 19 lớp | ≤ 39,7 KB với 10 lớp | giữ 4/8 bit | |
| Phép nhân mỗi chu kỳ trên mỗi DSP | 0,07 | ≥ 0,5 | ≥ 1,0 | 1, 11 | |
| FPS của máy trên mỗi DSP | 0,11 | ≥ 0,7 | ≥ 1,7 | 1, 11 | |
| Năng lượng FPGA mỗi ảnh | khoảng 14 mJ (0,108 W × 129,2 ms, ước tính) | ≤ 3 mJ | ≤ 2 mJ | 1 | |
| WNS ở xung đã chọn | +31,78 ns (20 MHz) | ≥ 0 | ≥ 1 ns ở 50 MHz | 5 | |

**E. Chức năng và dữ liệu**

| Chỉ số | Version 1 | Phải đạt | Phấn đấu | V2 (đo) |
|---|---|---|---|---|
| Số mệnh giá đọc được | 9 VND | 9 VND + 3 tờ Yên, nếu đủ dữ liệu | thêm 6 xu Yên | |
| Accuracy tờ Yên / xu Yên (ảnh có sẵn) | không đọc được | tờ ≥ 90 % | xu ≥ 85 % | |
| Cộng dồn từng tờ | không | có | có | |
| Ảnh train chưa có giấy phép | 12,9 % | **0 %** | 0 % | |
| Ảnh test trùng ảnh train (kiểm bằng dấu vân ảnh) | chưa kiểm hết các nguồn | 0 | 0 | |
| RTL khớp golden từng bit | 20/20 ảnh | 20/20 | ≥ 200 ảnh | |

Cách so sánh công bằng:

- Mỗi lần chỉ đổi **một** thứ, ghi thành một dòng riêng, để biết phần nào đem lại cải tiến.
- V1 và V2 chấm trên **cùng** tập test. Thêm dữ liệu mới thì đặt tên phiên bản mới (D6, D7...) và ghi vào bảng.
- Tập test chỉ chạy khi đã chốt; mọi lựa chọn làm trên val. Ý 2 mới chỉ là phép thử trên test, số N phải chọn lại trên val.

## 6. Lịch

| Tuần | Việc | Xong khi |
|---|---|---|
| 1: 01–08/01 | Gửi thư xin phép. Ý 1: viết và mô phỏng mạch. Quay b05 bằng camera Pi. Tải và lọc ảnh tiền Yên có sẵn | Mô phỏng 20/20 ảnh khớp golden; b05 có đủ train/val/test |
| 2: 09–15/01 | Ý 1 lên board, đo FPS thật. Ý 2 chọn N trên val. **12/01: chốt phần Yên** (tờ, xu, hay bỏ). Huấn luyện D6 (bỏ bộ chưa có phép nếu chưa được trả lời) | Có bảng V1/V2 về tốc độ |
| 3: 16–22/01 | Huấn luyện bản cuối (19, 13 hoặc 10 lớp tùy dữ liệu Yên), ghép DSP (ý 11), xuất ROM, bitstream mới. Ý 5, 12 nếu kịp | **22/01 chốt version 2** |
| 4: 23–31/01 | Đo đủ bảng mục 5, viết báo cáo | **Nộp 31/01** |

Nếu tới 12/01 chưa đủ ảnh Yên dùng được thì bỏ phần Yên khỏi bản nộp, chỉ trình bày như thí nghiệm và hướng mở rộng.

## 7. Cần thầy chốt

Đã rõ (01/01): IoU không bắt buộc, nhưng phải báo **đủ và chi tiết** các chỉ số ở mục 5, kèm bảng từng mệnh giá như `../version1/KET_QUA_V1.md` mục 2.

Đã rõ (02/01): giữ trọng số 4 và 8 bit, không cần chờ thầy; khi báo cáo thì đưa bảng mục 2.2 làm lý do.

1. Tiền Yên: nhóm không có tờ thật, chỉ dùng ảnh có sẵn (chưa rõ có mẫu 2024 hay không) và không demo trực tiếp, thầy thấy có đủ không? Thầy có thể cho mượn vài tờ không?
