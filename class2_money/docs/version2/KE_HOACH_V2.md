# Kế hoạch version 2 (01/01/2027 → 31/01/2027)

Version 1 = toàn bộ những gì đã làm trong `class2_money/` tới 01/01/2027: [`../version1/`](../version1/). Version 2 phải **hơn version 1 ở những con số đo được**, và mỗi thay đổi phải có lý do.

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

## 2. Các ý tưởng, xếp theo thứ tự nên làm

| # | Ý tưởng | Sửa vấn đề | Cách làm | Lợi ích | Giá phải trả |
|---|---|---|---|---|---|
| **1** | **Đọc cả cửa sổ 3×3 trong 1 chu kỳ** | A | Chia mỗi bộ đệm ảnh thành 9 khối BRAM, mỗi khối giữ 1 trong 9 điểm của cửa sổ | 2.584.200 → khoảng 323.000 chu kỳ, **nhanh 8 lần** (ước tính, mục 3) | +2 RAMB36, thêm LUT để xoay dữ liệu, 0 DSP |
| **2** | **Cộng điểm nhiều lần nhìn** thay vì bỏ phiếu từng lần | D | Pi cộng logit của N khung rồi mới chọn mệnh giá | Trên test b04: 1 khung 83,3 % → 7 khung **89,2 %** (đo, chưa có ngưỡng an toàn) | 0 tài nguyên FPGA |
| **3** | **Dữ liệu từ chính camera Pi**, khóa phơi sáng | C, D | Quay buổi b05: 9 mệnh giá × ≥ 3 tờ, 2 người, 2 nơi | Chưa biết trước, phải đo | Khoảng 2 buổi quay |
| **4** | **Thêm tiền Yên** (ý của thầy), **có điều kiện** | F | Một mạng, 13 lớp: nền + 9 mệnh giá VND + 1.000/5.000/10.000 yên. Chỉ dùng ảnh có sẵn, nhóm không có tờ thật để quay | Đề tài thành "đọc tiền đa quốc gia", hợp nơi thi | +1 RAMB36 (ước tính). Chỉ đưa vào bản nộp nếu xin được bộ JCB trước 12/01 và không làm tiền Việt kém đi. Chi tiết: [`TIEN_YEN.md`](TIEN_YEN.md) |
| 5 | Tăng xung 20 → 50 MHz và SPI 4 → 10 MHz | B | Khối MMCM có sẵn trong chip | Thêm 2,5 lần (ước tính) | Phải đạt lại timing và thử lại trên board |
| 6 | Dùng **một cỡ 8 bit** cho mọi trọng số (ý của thầy) | | Đã có sẵn bản 8 bit `_q8` | Thiết kế gọn, bỏ khối giải nén. Accuracy b04 85,4 % so với 83,3 %; `hoang1910` 85,7 % so với 86,7 % (đo) | ROM 9 → 16 RAMB36 |
| 7 | Học từ mạng lớn (distillation) | D | Mạng thầy lớn chạy trên laptop, M16 học theo; Class 1 đã có sẵn quy trình này | Chưa biết, phải đo | Chỉ tốn thời gian huấn luyện |
| 8 | Phạt nặng hơn các cặp hay nhầm | D | Tăng trọng số loss cho cặp 500k–20k, 2k–1k, 50k–10k | Chưa biết, phải đo | 0 |
| 9 | Vẽ hộp quanh tờ tiền rồi mới đọc | E, có IoU | Chạy mạng tìm tờ L8 trước, M16 sau, cùng một lõi | Có **IoU và mAP@0.5** như bài YOLO | Từng thử 14–15/12 và **kém hơn** (28 % so với 49 % ở bếp). Thầy không bắt buộc IoU (01/01), nên để sau cùng |
| **10** | **Cộng dồn từng tờ** (Thắng chốt 02/01) | I | Nút bật/tắt tính tổng; giơ lần lượt từng tờ, Pi cộng dồn. Chi tiết: mục 2.1 | Người dùng biết tổng số tiền mà không cần mạng tìm nhiều tờ | 0 tài nguyên FPGA; thêm code Pi và file âm thanh |

Ý 1, 2, 3 và 10 là phần chính. Ý 4 tùy thuộc việc xin được dữ liệu. Ý 5, 6 làm khi ý 1 xong. Ý 7, 8 chạy song song trên laptop. Ý 9 chỉ làm khi còn thời gian.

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
| V2: ý 1 + 5, 50 MHz, SPI 10 MHz | 6,5 ms | 9,8 ms | 16,3 ms | 155 | 61 |

Camera Pi chạy 30 khung/giây, nên FPS toàn hệ thống **không thể vượt 30**. Sau ý 1, phần chậm nhất là SPI chứ không còn là FPGA.

## 4. Tài nguyên dự kiến (ước tính)

| Cấu hình | RAMB36 / 45 | DSP / 80 |
|---|---|---|
| Version 1 (đo) | 33 | 72 |
| V2: ý 1 | 35 | 72 |
| V2: ý 1 + tiền Yên, trọng số 4/8 bit | 36 | 72 |
| V2: ý 1 + tiền Yên, tất cả 8 bit | 42 | 72 |

Cả bốn đều vừa chip. Bản 8 bit chỉ còn dư 3 RAMB36, nên nếu làm thêm ý 9 thì phải giữ trọng số 4 bit.

## 5. Bảng so sánh phải điền được khi xong

| Chỉ số | Version 1 | Mục tiêu version 2 | Version 2 (đo) |
|---|---|---|---|
| Accuracy b04, 1 khung | 83,3 % | ≥ 90 % | |
| Precision / Recall b04 | 85,0 / 84,0 % | ≥ 90 / 90 % | |
| mAP phân loại b04 | 93,3 % | ≥ 96 % | |
| Accuracy với ảnh camera Pi (b05 test) | chưa có | đo cả V1 và V2 trên cùng tập | |
| Accuracy tiền Yên (trên ảnh có sẵn, không phải tờ thật) | không đọc được | đo nếu có dữ liệu | |
| Đọc sai sau khi gộp khung, b04 | 2,1 % (1/48) | ≤ 2,1 % với cỡ mẫu lớn hơn | |
| Thời gian FPGA mỗi ảnh | 129,2 ms | ≤ 20 ms | |
| FPS của máy | 7,7 | ≥ 50 | |
| FPS toàn hệ thống | chưa đo | ≥ 20 | |
| Từ lúc thấy hình tới lúc có kết quả | chưa đo | ≤ 0,5 s | |
| LUT / RAMB36 / DSP | 3.960 / 33 / 72 | vừa chip | |
| Dữ liệu chưa có giấy phép | 12,9 % train | **0 %** | |
| Cộng dồn: số lượt tổng đúng (20 lượt × 5 tờ) | không có | đo, kèm số lần cộng thừa/thiếu | |

Cách so sánh công bằng:

- Mỗi lần chỉ đổi **một** thứ, ghi thành một dòng riêng, để biết phần nào đem lại cải tiến.
- V1 và V2 chấm trên **cùng** tập test. Thêm dữ liệu mới thì đặt tên phiên bản mới (D6, D7...) và ghi vào bảng.
- Tập test chỉ chạy khi đã chốt; mọi lựa chọn làm trên val. Ý 2 mới chỉ là phép thử trên test, số N phải chọn lại trên val.

## 6. Lịch

| Tuần | Việc | Xong khi |
|---|---|---|
| 1: 01–08/01 | Gửi thư xin phép. Ý 1: viết và mô phỏng mạch. Quay b05 bằng camera Pi. Tải và lọc ảnh tiền Yên có sẵn | Mô phỏng 20/20 ảnh khớp golden; b05 có đủ train/val/test |
| 2: 09–15/01 | Ý 1 lên board, đo FPS thật. Ý 2 chọn N trên val. **12/01: chốt có làm Yên hay không.** Huấn luyện D6 (bỏ bộ chưa có phép nếu chưa được trả lời) | Có bảng V1/V2 về tốc độ |
| 3: 16–22/01 | Huấn luyện bản cuối (13 lớp nếu có dữ liệu Yên, không thì 10 lớp), xuất ROM, bitstream mới. Ý 5, 6 nếu kịp | **22/01 chốt version 2** |
| 4: 23–31/01 | Đo đủ bảng mục 5, viết báo cáo | **Nộp 31/01** |

Nếu tới 12/01 chưa xin được bộ JCB thì bỏ phần Yên khỏi bản nộp, chỉ trình bày như thí nghiệm và hướng mở rộng.

## 7. Cần thầy chốt

Đã rõ (01/01): IoU không bắt buộc, nhưng phải báo **đủ và chi tiết** các chỉ số ở mục 5, kèm bảng từng mệnh giá như `../version1/KET_QUA_V1.md` mục 2.

1. Dùng **một cỡ 8 bit** cho toàn bộ hay giữ 4 và 8 bit?
2. Tiền Yên: nhóm không có tờ thật, chỉ dùng ảnh có sẵn (nhiều khả năng mẫu 2004) và không demo trực tiếp, thầy thấy có đủ không? Thầy có thể cho mượn vài tờ không?
