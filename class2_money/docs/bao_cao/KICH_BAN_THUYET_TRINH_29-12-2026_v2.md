# Kịch bản nói: báo cáo thầy 29/12/2026

Đi kèm `BaoCao_TienDo_29-12-2026_v2.pptx` (32 slide, cập nhật sau khi chạy board trưa 29/12): A. Class 1 đã hoàn thành, B. Class 2, C. trạng thái và kế hoạch.
Thiếu giờ thì lướt nhanh các slide có dấu (*). Bản 36 slide ngày 25/12 vẫn giữ trong thư mục này.

| Slide | Nói gì | Câu hỏi dễ gặp → trả lời |
|---|---|---|
| 1–2. Bìa, nội dung | Hai phần: Class 1 đã xong phần Python, Class 2 là đề tài mới. | |
| 3. A. Bài toán Class 1 | Ảnh 32×32, 4 lớp động vật. Xong mô hình, lượng tử hóa, file xuất cho phần cứng. | CINIC có trùng test không? Đã loại ảnh trùng. |
| 4. A. Chọn mô hình | B3c 87,60 %, kém E khoảng 3 điểm nhưng nhanh hơn khoảng 5 lần. | Sao không chọn E? Cuộc thi chấm cả tốc độ. |
| 5. A. Lượng tử hóa, kết quả | Mất 0,07 điểm, nhẹ khoảng 4 lần. Chuyển ý sang đổi đề tài. | Sao conv1 16 bit? Sau khi gộp BatchNorm trọng số rất lớn. |
| 6. Đổi đề tài | Giơ tờ tiền thì đọc, không chắc thì nói "chưa rõ". | Sao đổi? Có người dùng thật, Class 2 mọi đội dùng chung một chip. |
| 7. Hệ thống | Pi lo camera, bỏ phiếu, âm thanh. FPGA lo CNN. | 6,5 ảnh/giây đo chưa? Đã đo trên board: 154 ms mỗi ảnh, gồm gửi, tính, đọc kết quả. |
| 8. Dữ liệu D1 → D5 | Mỗi bản thêm một nguồn để so sánh công bằng. | Vì sao D5? Có cảnh chuẩn b04. |
| 9. Video tự quay | Chia theo tờ và buổi quay. | Sao không chia ngẫu nhiên? Khung liền nhau gần giống hệt. |
| 10. Tăng cường ảnh (*) | Tạo thêm tình huống lóa, che, nghiêng. | Test có tăng cường không? Không. |
| 11. Chọn kiến trúc | So 12 mạng, M16 đúng nhất khi thêm dữ liệu. | M16 nhiều phép tính nhất? Đúng, nhưng vẫn vừa chip. |
| 12. Mạng CNN | 70.762 tham số, 13,58 triệu phép nhân. | Margin là gì? Điểm nhất trừ điểm nhì. |
| 13. Huấn luyện (*) | 40 epoch số thực, 12 epoch QAT. | QAT là gì? Giả lập làm tròn khi học. |
| 14. Lượng tử hóa | 32 bit xuống 8 và 4 bit, mất 0,7 điểm. | Sao hai loại bit? Bộ tính luôn 8 bit, 4 bit chỉ để lưu gọn. Bản 8 bit hết đã huấn luyện, BRAM ước tính 42/45. |
| 15. Một phép tính | Nhân, cộng dồn, dịch bit, kẹp 0..255. | Cộng 8 để làm gì? Để làm tròn khi chia 16. |
| 16. Độ chính xác | 86,7 %, 83,3 %, nền rối 36,8 %. | Nền rối sao kém? Mạng dựa vào cảnh nền, trước mắt dùng cảnh chuẩn. |
| 17. Ma trận nhầm lẫn | Nhầm nhiều nhất 500k→20k, 2k→1k. | Sao nhầm? Màu gần nhau, ảnh lại cháy sáng. |
| 18. Lớp và margin | Margin nhỏ là mạng phân vân. | T = 2 là sao? Điểm nhất gấp nhì khoảng 7,4 lần. |
| 19. Bỏ phiếu 4/7 | 4 trong 7 khung cùng lớp mới đọc. | Một khung sai thì sao? Chỉ 1 phiếu, không đủ để đọc. |
| 20. Chọn T, K/N (*) | Đặt luật trước, chọn trên val. | Có nhìn test không? Không. |
| 21. Kết quả an toàn | 48 lần giơ sai 1. | 2,1 % tin được không? Mẫu ít, cận trên 95 % là 10,9 %. |
| 22. Kiểm chứng | Python, mô phỏng và FPGA thật ra giống từng số. | 20/20 là đúng 20 tờ? Không, là mạch giống Python. Python đoán đúng 19/20. |
| 23. Kiến trúc mạch | 8 làn × 9 bộ nhân. Bộ đệm A, B đổi vai. | fc sao 0 DSP? Chỉ 10.240 phép nhân, 1 bộ nhân bằng LUT là đủ. |
| 24. SPI (*) | Gửi ảnh, chờ, đọc lớp và margin. | Sao 4 MHz? FPGA lấy mẫu bằng 20 MHz. |
| 25. Thời gian từng tầng | 129 ms, chậm vì đọc dữ liệu. | Tăng tốc sao? Đọc cả cửa sổ 3×3 trong 1 chu kỳ. |
| 26. Vivado tài nguyên | DSP 90 %, BRAM 73 %. | Mở rộng được không? Khó thêm làn. |
| 27. Vivado timing | Dư 32 ns ở 20 MHz, có bitstream. | Chạy nhanh hơn? Lý thuyết khoảng 55 MHz, chưa thử. |
| 28. FPGA thật | 20/20 ảnh khớp từng bit, 154 ms mỗi ảnh. Đây là kết quả chính hôm nay. | Đo thật hay mô phỏng? Đo thật, Pi gửi ảnh qua SPI 4 MHz. |
| 29. Lỗi ROM lúc khởi động | Lần nạp đầu lệch margin. Loại dần dây, mạch, rồi tìm ra 3 dòng ROM bị hỏng. Sửa xong nạp 10 lần đều khớp (trước đó 3/6). | Sao mô phỏng không thấy? Mô phỏng không có hiện tượng vi phạm thời gian lúc chip khởi động. Chắc nguyên nhân chưa? Nhiều khả năng nhất, suy từ địa chỉ các dòng hỏng. |
| 30. Demo | Mở trang web, giơ một tờ đọc ổn định. Nói luôn hai cặp hay nhầm. | Sao nhầm 5k với 500k? Gần màu, camera Pi khác camera lúc học. Sẽ quay thêm dữ liệu và học lại. |
| 31. Trạng thái | Nói đúng phần nào xong, phần nào chưa. | Nạp bằng gì? FT232H và openFPGALoader; bitstream vẫn do Vivado tạo. |
| 32. Hạn chế, kế hoạch | Kết bằng câu hỏi xin ý kiến thầy về số bit. | |

## Chuẩn bị demo (làm trước khi thầy tới)

1. Bật hotspot `thang`, cắm nguồn Pi, chờ khoảng 1 phút, `ssh thang@money.local`.
2. Nạp FPGA (mất điện là phải nạp lại), rồi kiểm tra 20 ảnh. Chưa 20/20 thì nạp lại:
   ```bash
   cd ~/LSI-DESIGN-CONTEST-2027/class2_money
   sudo openFPGALoader -c ft232 --freq 1000000 -m ~/money_top_v2.bit
   python3 pi/kiem_tra_fpga.py --n 20
   ```
3. Chạy `python3 pi/xem_truc_tiep.py`, mở `http://money.local:8000` trên laptop. Để camera nhìn vào nền trơn, đủ sáng.
4. Demo trục trặc thì mở video đã quay sẵn.

## Mở terminal khi thầy hỏi kiểm chứng (trong `class2_money/`)

- `bash tb/chay_tb.sh`: mạch so với golden (mất vài phút, nên chạy sẵn).
- `grep -A 12 "^## Lượng tử hóa M16_64c_ck5_s2_w4f8" model/results.md`: bảng lượng tử hóa từng tầng.
