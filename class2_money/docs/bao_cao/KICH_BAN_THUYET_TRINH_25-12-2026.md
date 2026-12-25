# Kịch bản nói: báo cáo tiến độ 25/12/2026

Đi kèm `BaoCao_TienDo_25-12-2026.pptx` (36 slide). Mỗi slide ghi ý chính nên nói (1–2 câu) và câu hỏi dễ gặp.
Số liệu lấy từ `documentation/00_HUONG_DAN_TOAN_BO.md` và `docs/ket_qua/`. Phần A nói nhanh (khoảng 1 phút mỗi slide), trọng tâm là phần B.

## Mở đầu

| Slide | Nói gì |
|---|---|
| 1. Tiêu đề | Giới thiệu nhóm, hai phần: Class 1 đã làm, Class 2 mới làm. |
| 2. Nội dung | A nhắc lại ngắn, B là trọng tâm, C là trạng thái, hạn chế và kế hoạch. |

## A. Class 1 (đã làm)

| Slide | Nói gì | Câu hỏi dễ gặp → trả lời |
|---|---|---|
| 4. Bài toán, dữ liệu | Phân loại 4 lớp ảnh 32×32. Train CIFAR-4 cộng CINIC (ảnh ImageNet), đã loại ảnh trùng tập test. | CINIC có trùng test không? Đã loại trùng từng điểm ảnh; ảnh gần trùng 5–8 % chỉ đổi điểm 0,1–0,4. |
| 5. Mô hình B3c | 4 conv + Linear, 105.636 tham số, 3,99 triệu MAC, khoảng 104 KB sau lượng tử. | Sao không chọn mạng chính xác hơn? Cuộc thi chấm cả tốc độ; B3c ít phép tính nhất trong nhóm trên 85 %. |
| 6. Huấn luyện | Bước 1 học với CINIC 30 epoch, bước 2 tinh chỉnh trên CIFAR 15 epoch. | Bước 1 và 2 cùng CIFAR có trùng không? Cùng tập train, test luôn tách riêng. |
| 7. So sánh 5 mô hình | B3c kém E khoảng 3 điểm nhưng nhanh hơn khoảng 5 lần. 3 seed: 87,06 % ± 0,51. | |
| 8. Kiểu số | float32 → trọng số int8 (conv1 int16), bias int32, activation uint8, thang lũy thừa 2: phần cứng chỉ cộng, nhân, dịch bit. | Requant là gì? Dịch phải s bit có làm tròn, ReLU, kẹp 0..255. |
| 9. Bảng lượng tử từng tầng | f_in, fw, f_out, shift từng tầng. Float 87,67 % → số nguyên 87,60 %. | Sao conv1 int16? Sau khi gộp BN trọng số conv1 rất lớn; int16 × uint8 vẫn vừa một DSP48E1. |
| 10. Kết quả | Test 87,60 % (số nguyên), ảnh thật 91,7 % ± 5. Nhầm nhiều nhất cat ↔ dog. | |
| 11. Kiểm chứng | golden_int.py trùng PyTorch số nguyên từng bit; đã xuất file cho RTL. Class 1 giữ làm dự phòng. | |

## B. Class 2 (mới làm)

| Slide | Nói gì | Câu hỏi dễ gặp → trả lời |
|---|---|---|
| 12. Mốc thời gian | 10/12 đề xuất → 21/12 có bitstream đạt timing. | |
| 13. Vì sao, bài toán | Board ZERO7 hợp Class 2; bài toán thực tế. Nguyên tắc: **đọc sai nguy hiểm hơn không đọc**. | |
| 14. Hệ thống | Pi cắt ô vuông giữa, thu về 64×64, gửi SPI; FPGA trả lớp + margin; Pi bỏ phiếu rồi phát âm thanh. | Sao Pi không tự chạy mạng? Mục tiêu cuộc thi là bộ tăng tốc trên FPGA; sẽ đo so với CPU Pi. |
| 15. Dữ liệu D1 → D5 | 10 lớp (nền + 9 mệnh giá); chia theo từng tờ và từng buổi quay; test chỉ là ảnh thật. | Sao chia theo tờ? Khung liền nhau gần giống hệt, chia ngẫu nhiên sẽ lẫn test vào train. |
| 16. Video b01, b02, b04 | b01 trong nhà (train, val), b02 bếp/ban công (test), b04 tường trơn đèn cố định (t07 train, t08 test). | Không có b03? Dự kiến rồi bỏ. |
| 17. Mỗi bản dữ liệu dùng làm gì | Mỗi bản huấn luyện lại từ đầu cùng công thức; mô hình chốt học từ đầu trên D5. | Có học nối tiếp D1 → D5 không? Không. |
| 18. Tăng cường ảnh | Xoay, cắt, sáng tối, vệt chói, ngón tay che, mờ, nhiễu, JPEG; không lật gương; chỉ lúc train. | Ảnh cháy sáng b04 xử lý sao? Không bỏ, không sửa; tăng cường độ sáng đã tạo ảnh tương tự. Demo sẽ khóa phơi sáng camera. |
| 19. Sàng lọc 12 mạng | M16 dẫn đầu khi thêm dữ liệu (D2: 77,3 % trên test khác nguồn). | |
| 20. M16 từng tầng | 70.762 tham số, 13,58 triệu MAC; conv2 + conv3 chiếm 70 % MAC. | |
| 21. INT4/INT8 | Quy tắc đặt trước: chỉ dùng INT4 nếu giảm ≤ 1 điểm và đọc sai không tăng. M16 đạt, 71,3 → 41,4 KB. E8 trượt. | Sao conv1, fc giữ INT8? Hai tầng nhạy nhất, lại ít trọng số. |
| 22. Độ chính xác | Ba số trên là golden số nguyên trên ba tập test. Biểu đồ là float, D3 so với D5 trên test b04: khung có tiền 78,1 → 84,0 %. | Sao biểu đồ float? Lúc chấm số nguyên D3 chưa có b04; sẽ thống nhất sang số nguyên ở báo cáo cuối. |
| 23. Lớp và margin | FPGA trả 2 số: lớp và margin = logit nhất − nhì. Số trong bảng là minh họa. | T = 2 nghĩa là gì? Lớp nhất có xác suất gấp e² ≈ 7,4 lần lớp nhì. |
| 24. Bỏ phiếu 4/7 | 4 trong 7 khung gần nhất cùng lớp mới đọc; khung lẻ sai không đủ phiếu. | 7 khung không đủ 4 thì sao? Cửa sổ trượt: có khung mới thì bỏ khung cũ nhất, đếm lại ngay. |
| 25. Quét T và K/N | Luật đặt trước: đọc sai ≤ 1 %, không đọc nhầm trên nền, rồi lấy đọc được nhiều nhất → T = 2, 4/7. Phần còn lại khoảng 0,7 % là im lặng. | |
| 26. Ngưỡng riêng | 1k 2,75, 5k 3,25, 10k 2,5; chọn trên val, sai từng khung ≤ 2 %. Bảng trái theo khung (val), bảng phải theo lần giơ tờ (test). | Ngưỡng gắn với lớp thật hay lớp đọc ra? Lớp mạng đọc ra. |
| 27. An toàn | Ba lần chọn ngưỡng: 6,2 → 4,2 → 2,1 % đọc sai (1/48), đúng 87,5 %. Cận trên 95 % là 10,9 %, chưa khẳng định ≤ 1 %. | 48 lần từ đâu? 9 video test cắt đoạn 5 giây. Cần bao nhiêu lần để chứng minh ≤ 1 %? Khoảng 380 lần không sai lần nào (slide ghi khoảng 370 là số làm tròn, cho cận trên 1,03 %). |
| 28. RTL | money_top: SPI + lõi CNN + argmax/margin; 20/20 ảnh khớp golden; 30/30 testbench PASS. | |
| 29. Thời gian từng tầng | 129 ms/ảnh ở 20 MHz (mô phỏng); hiệu suất 5,3 MAC/chu kỳ trên 72, vì cửa sổ 3×3 đọc tuần tự. | Tăng tốc thế nào? Bộ đệm 9 bank đọc cả cửa sổ trong 1 chu kỳ; timing còn dư tới khoảng 47 MHz. |
| 30. Vivado | Sau route: LUT 27 %, DSP 90 %, BRAM 73 %, WNS +32 ns, có bitstream. Công suất 0,108 W là ước lượng. | |
| 31. Hướng đã dừng | Cắt sát bằng YOLO/L8, chế độ nhiều tờ, INT4 cho E8, ngưỡng trên ảnh rời. Đều có số liệu trong nhật ký. | |

## C. Trạng thái, hạn chế, kế hoạch

| Slide | Nói gì |
|---|---|
| 32. Kết quả chính | So sánh Class 1 và Class 2 trên cùng chỉ số; số nguyên bằng đúng kết quả FPGA. |
| 33. Trạng thái | Python, ngưỡng, RTL (mô phỏng), Vivado xong; chưa nạp board, chưa đo tốc độ và công suất thật. |
| 34. Hạn chế | Nền rối đọc kém (36,8 %), mẫu an toàn ít, lõi còn chậm, chưa thử tờ cũ/gấp. |
| 35. Kế hoạch | Nạp board → demo trọn vẹn → đo thời gian, công suất → thêm lần thử an toàn → tăng tốc lõi, viết báo cáo cuối (31/01/2027). |
| 36. Phụ lục | Nguồn và giấy phép bộ ảnh công khai; hai bộ không ghi giấy phép chỉ dùng nội bộ. |

## Câu trả lời ngắn cho câu hỏi khó

- **Float hay số nguyên?** Mọi số chính (ba số slide 22, an toàn slide 27) là golden số nguyên, bằng đúng kết quả FPGA. Riêng biểu đồ theo mệnh giá slide 22 là float.
- **Số 6,5 khung/giây đã đo chưa?** Chưa. Là ước lượng: 129 ms lõi (mô phỏng) + khoảng 25 ms SPI (tính toán).
- **Sao chọn trên val mà không chọn trên test?** Test chỉ dùng để kiểm tra một lần; chọn trên test thì kết quả không còn khách quan.
- **Kết quả dùng được ở đâu?** Chỉ ở cảnh chuẩn: tường trơn, đèn cố định, camera cố định.
