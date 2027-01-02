# Bộ kết quả cần có, đối chiếu với bài ICERA 2024

Bài V1 trong [`TAI_LIEU_THAM_KHAO.md`](TAI_LIEU_THAM_KHAO.md) đưa ra những kết quả nào, nhóm đã có tương ứng chưa, và còn thiếu gì.

## 1. Đối chiếu từng mục

| Trong bài | Nội dung | Nhóm có chưa | Ở đâu / cần làm |
|---|---|---|---|
| Hình 1 | Sơ đồ toàn hệ thống | Có | `figures/so_do/` |
| Hình 2 | Mỗi lớp một ảnh mẫu (12 lớp) | Có cho bộ công khai | `figures/so_do/public_mau.jpg`. Thiếu ảnh mẫu của 10 lớp từ camera Pi: lấy khi quay b05 |
| Mục 2.1 | Nguồn ảnh, số ảnh, tỉ lệ chia 75 : 12,5 : 12,5 | Có, chi tiết hơn | [`../version1/DU_LIEU_V1.md`](../version1/DU_LIEU_V1.md): D5 chia 57,3 : 14,7 : 28,0 |
| Hình 3 | Bảng từng tầng: cỡ ra, số tham số | Có | `../thiet_ke/model_spec.md` |
| Hình 5 (trên) | Đường học train và val | Có | `figures/huan_luyen/train_M16_64c_ck5_s2_w4f8.png` |
| Hình 5 (dưới) | Ma trận nhầm lẫn | Có (01/01) | [b04](../../figures/nham_lan/nham_M16_64c_ck5_s2_w4f8_single_b04_test.png), [hoang1910](../../figures/nham_lan/nham_M16_64c_ck5_s2_w4f8_pub_hoang1910_test.png); b02 phải chạy trên laptop |
| Hình 6 | Precision, recall, F1, số ảnh từng lớp; trung bình | Có, thêm AP và mAP | [`../version1/KET_QUA_V1.md`](../version1/KET_QUA_V1.md) mục 2 |
| Mục 3 | **Thử thật: 100 lần mỗi lớp, 1.200 lần, đúng 1.095 = 91,25 %** | **Chưa** | Mục 2 dưới đây |
| Không có | Độ trễ, FPS, tài nguyên, công suất | Có phần FPGA, thiếu toàn hệ thống | Việc V2-14 |

**Cách chia dữ liệu.** Bài trộn ngẫu nhiên rồi mới chia. Nhóm **không** làm theo cách này: các khung liền nhau trong một video gần như giống hệt, trộn rồi chia sẽ để ảnh gần trùng ở cả train và test, làm điểm test cao hơn thực lực.
Nhóm chia theo tờ tiền và buổi quay. Điểm vì vậy thấp hơn nhưng gần với lúc dùng thật hơn. Cần nói rõ điều này khi đặt hai bảng cạnh nhau.

## 2. Thử thật có đếm (phần còn thiếu)

**Để làm gì:** có một con số đo đúng cách của bài, trên máy thật, để đặt cạnh 91,25 %. Đây cũng là con số trả lời trực tiếp câu "đưa tờ tiền trước máy thì đúng bao nhiêu phần".

**Cách làm**

1. Chạy máy thật (camera Pi, FPGA, ngưỡng và bỏ phiếu như lúc demo). Ghi lại nền, đèn, khoảng cách, tên bitstream.
2. Mỗi lớp 100 lần giơ, 10 lớp là 1.000 lần. Thử trước 30 lần mỗi lớp để tập quy trình.
3. Một lần = đưa tờ vào, giữ tối đa 5 giây, ghi kết quả, rút ra. Đổi mặt, đổi chiều, đổi tờ giữa các lần; thứ tự mệnh giá xáo trộn, người giơ không chọn lại khi máy đọc sai.
4. Ghi một trong ba kết quả: **đúng**, **nhầm** (ghi máy đọc thành gì), **không đọc**.
5. Không dùng các ảnh này để huấn luyện.

| Lớp | Số lần | Đúng | Nhầm | Nhầm thành | Không đọc |
|---|---|---|---|---|---|
| nền (không có tiền) | | | | | |
| 1.000 … 500.000 | | | | | |

Báo cáo ba số: đúng %, nhầm %, không đọc %. Bài chỉ có số đúng; với người khiếm thị, số nhầm quan trọng hơn.
Khoảng tin cậy 95 % nếu đúng 87,5 %: 1.000 lần cho 85,3–89,4 %, 300 lần cho 83,3–90,8 % (Wilson). Một lớp 30 lần thì chưa đủ để kết luận riêng lớp đó.

## 3. Hình hay trong bài khác cùng cuốn sách

Hình 8, 9 của một bài về **hỏng bánh răng** (không phải bài tiền): dùng autoencoder nén dữ liệu còn 2 đặc trưng rồi tô vùng của từng lớp. Không dùng thẳng được, nhưng có thể vẽ kiểu tương tự cho 10 lớp tiền
(lấy vector trước tầng fc, chiếu xuống 2 chiều) để thấy các cặp nằm chồng lên nhau như 500.000 và 20.000. Hình minh họa, làm khi còn thời gian.
