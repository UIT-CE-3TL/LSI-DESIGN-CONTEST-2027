# Tìm thêm dữ liệu tiền Việt cho version 2 (02/01/2027)

Để làm gì: thay hai bộ chưa có phép (`anh10010`, `trongdat102`, 12,9 % ảnh train), và thêm ảnh cho các lớp yếu (500.000, 2.000, 10.000).

| Nguồn | Có gì | Giấy phép | Nhận xét |
|---|---|---|---|
| [CS231, nhóm Chef221](https://github.com/Chef221/CS231-Computer-Vision-Currency-Classification) (GitHub, 11/2026) | **15.611 ảnh đã cắt sát tờ**, 6 mệnh giá 10.000 → 500.000, gộp từ 4 bộ Roboflow | 4 nguồn đều CC BY 4.0 theo README của họ | **Tốt nhất.** Trừ phần `blindtrix` nhóm đã có, còn **10.683 ảnh mới** |
| [Vietnamese Banknote](https://universe.roboflow.com/bao-vu/vietnamese-banknote) (Roboflow, bao-vu, 2026) | 12.022 ảnh | CC BY 4.0 | Cùng tác giả với nguồn `money_v1` của CS231, có thể trùng nhau |
| [Vietnam Money recognize](https://universe.roboflow.com/quan11/vietnam-money-recognize-dy4cd) (Roboflow, quan11) | 1.922 ảnh | CC BY 4.0 | Chưa xem ảnh |
| [My First Project](https://universe.roboflow.com/vietnam-banknote/my-first-project-stn4p) (Roboflow, Vietnam banknote) | 2.381 ảnh | CC BY 4.0 | Nhãn đặt tên là `0`, chưa rõ nghĩa |
| [VN-Polymer-Adverse](https://www.researchsquare.com/article/rs-11662897/v1) (Mai Quốc Thái và cộng sự, bản thảo 11/2026) | 1.812 ảnh, 6 mệnh giá, 6 kiểu ánh sáng xấu, có lóa và tờ rách | Không thấy link tải ảnh | Hợp để thử lúc lóa đèn. Muốn dùng phải viết thư hỏi |

## Bộ CS231 gồm những gì (đếm từ `DATA/metadata/dataset.csv` của họ)

| Nguồn con | 10.000 | 20.000 | 50.000 | 100.000 | 200.000 | 500.000 | Tổng | Nhóm đã có? |
|---|---|---|---|---|---|---|---|---|
| `money_v1` (bao-vu) | 1.237 | 1.036 | 1.021 | 1.222 | 1.664 | 1.108 | 7.288 | Chưa |
| `banknotes_v2` (money-recognition) | 436 | 227 | 239 | 471 | 359 | 365 | 2.097 | Chưa |
| `currency_v6` (first) | 329 | 235 | 87 | 44 | 247 | 356 | 1.298 | Chưa |
| `blindtrix_v1` | 893 | 880 | 717 | 678 | 881 | 879 | 4.928 | **Rồi** |

Không có 1.000, 2.000, 5.000. Ba mệnh giá này vẫn phải dựa vào ảnh tự quay (b05) và bộ 9 lớp.

## Phải làm trước khi trộn vào D6

1. **Lọc trùng** bằng dấu vân ảnh (perceptual hash) giữa các bộ mới với nhau và với **mọi tập test** đang có, nhất là `hoang1910`. Trùng với test thì bỏ khỏi train, nếu không điểm sẽ cao giả.
2. Nhìn bằng mắt ít nhất 50 ảnh mỗi lớp mỗi nguồn để kiểm nhãn.
3. Cân số ảnh giữa các lớp: thêm 10.683 ảnh chỉ thuộc 6 mệnh giá lớn sẽ làm 1.000, 2.000, 5.000 ít đi tương đối.
4. Ghi nguồn từng bộ trong báo cáo (điều kiện của CC BY).

Tham khảo thêm: nhóm CS231 đạt 97,36 % với CNN tự xây và 99,68 % với ResNet-18 trên 1.553 ảnh test **cùng nguồn với ảnh train**, 6 lớp, ảnh đã cắt sát. Không so trực tiếp với 83,3 % của nhóm (test tách theo buổi quay, 10 lớp, ảnh cả khung).
