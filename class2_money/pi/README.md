# Raspberry Pi 5 – chương trình đọc tiền (chưa viết)

Pi lo phần quanh FPGA: lấy khung hình, phát hiện chuyển động ở trạng thái Chờ, cắt vùng tờ tiền, gửi sang FPGA, bỏ phiếu nhiều khung, ghép câu đọc tiếng Việt và phát âm thanh. Pi dùng chung tiền xử lý và thuật toán bỏ phiếu với phần đánh giá trên laptop (`../model/preprocess.py`, `../model/bo_phieu.py`), giống cách `class2_vehicle/pi/` dùng chung file với `class2_vehicle/model/`.

| File (dự kiến) | Nội dung |
|---|---|
| `money_reader.py` | Chương trình chính: máy trạng thái Tắt/Chờ/Đọc, tự chọn chế độ 1/2, 3 backend `fake`/`golden`/`spi`, đo thời gian từng khâu |
| `spi_link.py` | Giao thức SPI Pi ↔ FPGA (`../docs/PHAN_CUNG.md` mục 3) |
| `chuyen_dong.py` | Phát hiện chuyển động rất nhẹ cho trạng thái Chờ |
| `doc_so.py` | Đổi số tiền thành câu đọc tiếng Việt, có tự kiểm tra |
| `am_thanh.py` | Ghép và phát các file `.wav` ghi sẵn |

Chi tiết và lệnh mẫu: [`../docs/CAU_TRUC_CODE.md`](../docs/CAU_TRUC_CODE.md) mục 2. Cài đặt Pi: [`../docs/HUONG_DAN_MAY_BAN.md`](../docs/HUONG_DAN_MAY_BAN.md) bước 7.

Ba backend giống `class2_vehicle/`: `fake` để làm phần mềm Pi trước khi có mô hình, `golden` chạy mô hình số nguyên trên CPU Pi (kết quả giống hệt FPGA, chậm hơn), `spi` chạy thật trên FPGA.
