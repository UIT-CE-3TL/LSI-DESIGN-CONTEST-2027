# Kịch bản nói: báo cáo thầy 29/12/2026

Đi kèm `BaoCao_TienDo_29-12-2026.pptx` (14 slide, bản rút gọn). Bản đầy đủ 36 slide: `BaoCao_TienDo_25-12-2026.pptx`.
Mỗi slide nói khoảng 1 phút.

| Slide | Nói gì | Câu hỏi dễ gặp → trả lời |
|---|---|---|
| 1. Bìa | Nhóm đổi từ Class 1 (phân loại động vật) sang Class 2 (đọc tiền cho người khiếm thị). | |
| 2. Bài toán | Giơ tờ tiền thì đọc, không chắc thì nói "chưa rõ", không có tiền thì im. | Sao đổi đề tài? Có người dùng thật, và Class 2 mọi đội dùng chung một chip. |
| 3. Hệ thống | Pi lo camera, bỏ phiếu, âm thanh. FPGA lo phép tính CNN. | 6,5 ảnh/giây đo chưa? Chưa, đó là số mô phỏng và tính toán. |
| 4. Dữ liệu | Chia theo tờ tiền và buổi quay, không chia ngẫu nhiên theo khung. | Vì sao? Khung liền nhau gần giống hệt, chia ngẫu nhiên thì điểm cao giả. |
| 5. Mạng CNN | 4 conv, 1 fc, 70.762 tham số, 13,58 triệu phép nhân. | Margin là gì? Điểm nhất trừ điểm nhì. |
| 6. Lượng tử hóa | 32 bit xuống 8 và 4 bit, nhẹ gần 7 lần, mất 0,7 điểm. | Sao hai loại bit? Bộ tính luôn 8 bit, 4 bit chỉ để lưu gọn. Bản 8 bit hết cũng đã huấn luyện, đúng hơn một chút nhưng BRAM ước tính 42/45. |
| 7. Độ chính xác | Cảnh chuẩn 83,3 %, nền rối 36,8 %. Nói thẳng nền rối còn kém. | Khắc phục? Trước mắt dùng ở cảnh chuẩn, sau đó thêm dữ liệu nền rối. |
| 8. An toàn | Ngưỡng margin và 4/7 phiếu. 48 lần giơ sai 1 lần. | 2,1 % có tin được không? Mẫu ít, cận trên 95 % là 10,9 %. |
| 9. Kiểm chứng | Cùng ảnh, cùng trọng số nguyên, Python và mạch phải ra giống từng số. Mở terminal cho thầy xem. | 20/20 là nhận đúng 20 tờ? Không, là mạch giống Python. Python đoán đúng 19/20. |
| 10. Kiến trúc mạch | 8 làn × 9 bộ nhân. Bộ đệm A, B đổi vai sau mỗi tầng. | fc sao 0 DSP? Chỉ 10.240 phép nhân, dùng 1 bộ nhân bằng LUT. |
| 11. Tài nguyên | Vừa chip: DSP 90 %, BRAM 73 %. | Mở rộng được không? Khó thêm làn, nên cải tiến cách đọc dữ liệu. |
| 12. Timing | Dư 32 ns ở 20 MHz, đã có bitstream. | Chạy nhanh hơn? Lý thuyết khoảng 55 MHz, cần MMCM, chưa thử. |
| 13. Trạng thái | Nói đúng đang ở bước nào. | Nạp bằng gì? FT232H và openFPGALoader; bitstream vẫn do Vivado tạo. |
| 14. Hạn chế, kế hoạch | Kết bằng câu hỏi xin ý kiến thầy về số bit. | |

## Mở terminal khi thầy hỏi kiểm chứng (trong `class2_money/`)

- `bash tb/chay_tb.sh`: mạch so với golden (mất vài phút, nên chạy sẵn).
- `grep -A 12 "^## Lượng tử hóa M16_64c_ck5_s2_w4f8" model/results.md`: bảng lượng tử hóa từng tầng.
