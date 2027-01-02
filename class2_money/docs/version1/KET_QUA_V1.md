# Kết quả version 1: mốc để so sánh với version 2

Mô hình `M16_64c_ck5_s2_w4f8`, ảnh màu 64×64, 70.762 tham số, 13,58 triệu phép nhân-cộng, bitstream ngày 29/12/2026.

## 1. Các từ thầy đọc là gì

| Nghe được | Từ đúng (khả năng cao) | Nghĩa | Ví dụ với tờ 50.000 |
|---|---|---|---|
| accuarage | **Accuracy** | Số ảnh đoán đúng / tổng số ảnh | 100 ảnh, đúng 83 → 83 % |
| resition | **Precision** | Trong các lần máy nói "50.000", bao nhiêu lần đúng là 50.000 | Cao = ít đọc nhầm tờ khác thành 50.000 |
| recall | **Recall** | Trong các tờ 50.000 đưa vào, máy đọc ra được bao nhiêu | Cao = ít bỏ sót |
| amp | **AP** (Average Precision) | Gộp precision và recall của **một lớp** khi thay đổi ngưỡng | AP của lớp 50.000 |
| map | **mAP** (mean AP) | Trung bình AP của mọi lớp | |
| mp | **mP** (mean Precision), hoặc nghe thiếu của mAP | Trung bình precision của mọi lớp | |
| iou | **IoU** (Intersection over Union) | Hộp máy vẽ trùng hộp thật bao nhiêu phần (0 đến 1) | Chỉ có khi máy **vẽ hộp** quanh tờ tiền |

**Điểm quan trọng:** mạng version 1 là mạng **phân loại** (cả ảnh → một mệnh giá), không vẽ hộp, nên **không có IoU**. mAP dưới đây là mAP của bài phân loại.
mAP@0.5 trong các bài báo YOLO là của bài **phát hiện** (vừa vẽ hộp vừa gọi tên). Hai con số này không so trực tiếp với nhau được.

## 2. Độ chính xác (golden số nguyên, giống FPGA từng bit)

Mỗi ảnh một lần nhìn, chưa ngưỡng, chưa bỏ phiếu. Precision, Recall, F1 là trung bình cộng 10 lớp.

| Tập test | Ảnh | Accuracy | Precision | Recall | F1 | mAP (phân loại) |
|---|---|---|---|---|---|---|
| b04: tường + đèn cố định (cảnh chuẩn) | 2.245 | 83,3 | 85,0 | 84,0 | 84,0 | 93,3 |
| `hoang1910`: ảnh của người khác | 3.939 | 86,7 | 87,0 | 86,0 | 85,6 | 95,6 |
| b02: bếp, ban công (nền rối) | 20.140 | 36,8 | 50,5 | 37,3 | 37,0 | 41,4 |

Từng mệnh giá, cảnh chuẩn b04:

| Lớp | Ảnh | Precision % | Recall % | F1 % | AP % | Hay bị nhầm thành |
|---|---|---|---|---|---|---|
| nền | 126 | 92,5 | 97,6 | 95,0 | 99,0 | |
| 1.000 | 258 | 68,9 | 90,3 | 78,2 | 92,2 | 2.000 |
| **2.000** | 239 | 88,5 | **70,7** | 78,6 | 93,1 | 1.000 (65 ảnh) |
| 5.000 | 212 | 75,5 | 88,7 | 81,6 | 91,3 | 500.000 (11), 1.000 (7) |
| 10.000 | 261 | 84,9 | 84,3 | 84,6 | 92,4 | 1.000 (19) |
| 20.000 | 249 | 76,7 | 84,7 | 80,5 | 91,3 | 5.000 (31) |
| 50.000 | 229 | 96,9 | 81,7 | 88,6 | 96,4 | 10.000 (31) |
| 100.000 | 251 | 99,5 | 82,9 | 90,4 | 98,4 | 500.000 (32) |
| 200.000 | 205 | 96,1 | 95,6 | 95,8 | 99,1 | |
| **500.000** | 215 | 70,1 | **63,3** | 66,5 | 80,3 | 20.000 (54), 5.000 (25) |

Ma trận nhầm lẫn: [b04](../../figures/nham_lan/nham_M16_64c_ck5_s2_w4f8_single_b04_test.png), [hoang1910](../../figures/nham_lan/nham_M16_64c_ck5_s2_w4f8_pub_hoang1910_test.png).

Từng mệnh giá trên `hoang1910`: lớp yếu nhất là 10.000 (recall 58,6 %, bị đọc thành 200.000 ở 91/343 ảnh) và 500.000 (recall 73,2 %, thành 20.000 ở 68/351 ảnh).

Từng mệnh giá trên b02 (bếp, ban công), tính trên laptop ngày 01/01/2027:

| Lớp | Ảnh | Precision % | Recall % | F1 % | AP % |
|---|---|---|---|---|---|
| nền | 829 | 14,1 | 44,5 | 21,4 | 14,4 |
| 1.000 | 2.214 | 56,6 | 34,4 | 42,8 | 47,8 |
| 2.000 | 2.053 | 70,2 | 11,3 | 19,4 | 38,0 |
| 5.000 | 2.138 | 63,9 | 41,9 | 50,6 | 57,4 |
| 10.000 | 2.189 | 44,1 | 27,8 | 34,1 | 37,3 |
| 20.000 | 1.772 | 70,9 | 43,3 | 53,7 | 57,2 |
| 50.000 | 2.171 | 53,3 | 24,2 | 33,3 | 37,1 |
| 100.000 | 2.210 | 21,8 | 82,4 | 34,5 | 39,5 |
| 200.000 | 2.315 | 62,8 | 33,0 | 43,3 | 46,0 |
| 500.000 | 2.249 | 47,4 | 29,9 | 36,7 | 38,9 |

Lớp 100.000 có recall 82,4 % nhưng precision chỉ 21,8 %: gặp nền rối, mạng hay đoán thành 100.000. Lớp nền có precision 14,1 %: nhiều tờ tiền bị coi là nền.
Đây là lý do version 1 yêu cầu nền trơn, và là chỗ version 2 cần thêm dữ liệu nền rối.

Sau khi có ngưỡng và bỏ phiếu 4/7 (48 lần giơ tờ ở b04): đọc đúng **87,5 %**, đọc sai **2,1 %** (1 lần, cận trên 95 % là 10,9 %), còn lại là "chưa rõ" hoặc im lặng.

## 3. Tốc độ: hai loại FPS

| | Nghĩa | Version 1 | Cách có số |
|---|---|---|---|
| **FPS của máy** (model FPS) | Chỉ tính thời gian FPGA chạy mạng | **7,7** (129,2 ms/ảnh) | Đo: bộ đếm 2.584.200 chu kỳ ở 20 MHz |
| FPS gồm truyền SPI | Gửi ảnh + tính + nhận kết quả | **6,5** (154,1 ms) ở SPI 4 MHz; 4,4 (227,8 ms) ở 1 MHz | Đo trên board 29/12, 20 ảnh |
| **FPS toàn hệ thống** | Gồm cả camera, cắt ảnh, hiển thị | **chưa đo** | Phải đo trên Pi |
| **Độ trễ từ lúc thấy hình tới lúc có kết quả** | Cần ít nhất 4 lần nhìn giống nhau | tối thiểu khoảng 0,62 s (4 × 154 ms, **ước tính**); mô phỏng trên video b04: trung bình 1,34 s ở 10 lần nhìn/giây | Phải đo trên Pi |

## 4. Tài nguyên (Vivado, XC7S25, bitstream 29/12)

| LUT | FF | RAMB36 | DSP | Xung | Dư thời gian (WNS) | Công suất |
|---|---|---|---|---|---|---|
| 3.960 / 14.600 (27 %) | 2.298 / 29.200 (8 %) | 33 / 45 (73 %) | 72 / 80 (90 %) | 20 MHz | +31,78 ns trên chu kỳ 50 ns | 0,108 W (ước tính của Vivado) |

## 5. Chạy lại

```bash
# laptop (WSL), trong class2_money/
python model/danh_gia/chi_so_day_du.py --run M16_64c_ck5_s2_w4f8 --sources pub_hoang1910,single,single_b04
```

Đã chạy trên laptop ngày 01/01/2027, kết quả ở [`chi_so_M16_64c_ck5_s2_w4f8.md`](../ket_qua/chi_so_M16_64c_ck5_s2_w4f8.md). Hai tập `hoang1910` và b04 được tính độc lập hai lần (laptop và máy ảo), ra cùng số; accuracy khớp bảng chung kết 19/12.
