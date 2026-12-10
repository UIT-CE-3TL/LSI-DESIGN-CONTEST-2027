# Nhật ký – Đọc tiền Việt Nam

Ghi theo ngày các quyết định, kết quả thí nghiệm và sự cố. Kết quả chi tiết do script tự ghi sẽ nằm ở `../model/results.md`.

## 10/12/2026

### Đã làm

- Tạo thư mục `class2_money/` trên nhánh `class2-money`: chỉ có tài liệu, chưa có code.
- Kiểm chứng trên trang tiền giấy của Ngân hàng Nhà nước (sbv.gov.vn, mục "A. Banknotes"): danh sách có 12 mệnh giá tiền giấy; 6 tờ polymer (10.000 – 500.000) và 6 tờ cotton (100 – 5.000), kèm kích thước và màu. Kích thước và màu dùng trong `TONG_QUAN.md` mục 2 lấy từ trang này.
- Kiểm chứng trên trang cuộc thi: Class 2 (ZERO7) đề tài tự do, bắt buộc báo cáo tổng hợp XC7S25CSGA225-1; hạn báo cáo CN 31/01/2027; thuyết trình T6 05/03/2027, hybrid, 10 phút / tối đa 10 slide + 5 phút hỏi đáp; giám khảo chấm tốc độ, diện tích và cả ý tưởng, tính độc đáo.
- Tính số tham số và MAC của `M8`, `L8` và các biến thể theo công thức của `class2_vehicle/model/net.py` (`model_spec.md`).

### Đề xuất, chờ nhóm chốt

Xem bảng `TONG_QUAN.md` mục 8. Tóm tắt:
- 10 lớp: nền + 9 mệnh giá 1.000 – 500.000.
- Chế độ 1: `M8`, ảnh màu 64×64.
- Chế độ 2: phương án C (`L8` tìm tờ + `M8` phân loại, chung một lõi); phương án B làm mốc so sánh và dự phòng.
- INT4 bằng QAT, chỉ dùng nếu giảm ≤ 1 điểm % và không tăng tỉ lệ đọc sai.

### Việc tiếp theo

Xem [`PLAN.md`](PLAN.md), tuần 0.
