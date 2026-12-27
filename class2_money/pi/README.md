# Raspberry Pi 5 – chương trình đọc tiền (chế độ 1)

Pi lo phần quanh FPGA: lấy khung hình, phát hiện chuyển động ở trạng thái Chờ, cắt vùng tờ tiền, gửi sang FPGA, bỏ phiếu nhiều khung, ghép câu đọc tiếng Việt và phát âm thanh. Pi dùng chung tiền xử lý và thuật toán bỏ phiếu với phần đánh giá trên laptop (`../model/chung/preprocess.py`, `../model/chung/bo_phieu.py`), giống cách `class2_vehicle/pi/` dùng chung file với `class2_vehicle/model/`.

| File | Nội dung |
|---|---|
| `money_reader.py` | Chương trình chính: máy trạng thái Tắt/Chờ/Đọc (chế độ 1; chế độ 2 chưa có), 3 backend `fake`/`golden`/`spi`, đo thời gian từng khâu |
| `spi_link.py` | Giao thức SPI Pi ↔ FPGA (`../docs/thiet_ke/PHAN_CUNG.md` mục 3) |
| `chuyen_dong.py` | Phát hiện chuyển động rất nhẹ cho trạng thái Chờ |
| `doc_so.py` | Đổi số tiền thành câu đọc tiếng Việt, có tự kiểm tra |
| `am_thanh.py` | Phát file `.wav`: cả câu nếu có, không thì ghép từng từ |
| `giong_doc/` | 12 file giọng đọc AI cho chế độ 1 (commit), nguồn và cách tạo lại trong `giong_doc/README.md` |
| `tao_giong_doc.py` | Tạo lại giọng AI trên laptop (không chạy trên Pi) |

Giải thích: [`../documentation/09_PHAN_MEM_PI.md`](../documentation/09_PHAN_MEM_PI.md). Cài đặt và chạy: [`../documentation/08_CHAY_TU_A_DEN_Z.md`](../documentation/08_CHAY_TU_A_DEN_Z.md) Phần C.

```bash
python3 pi/doc_so.py                                                     # tự kiểm tra đọc số
python3 pi/money_reader.py --source camera --backend fake                # thử camera, máy trạng thái, loa
python3 pi/money_reader.py --source camera --backend golden --run M8_64c # mô hình số nguyên trên CPU Pi
```

Ba backend giống `class2_vehicle/`: `fake` để làm phần mềm Pi trước khi có mô hình, `golden` chạy mô hình số nguyên trên CPU Pi (kết quả giống hệt FPGA, chậm hơn), `spi` chạy thật trên FPGA.

## Kiểm tra FPGA thật (H5, 21/12)

`python3 pi/kiem_tra_fpga.py` đọc STATUS. Thêm `--n 20` để gửi 20 ảnh kiểm thử của mô hình chốt (`model/exports/export_M16_64c_ck5_s2_w4f8/testvec/`) và so với golden.
Cần bật SPI (`sudo raspi-config`) và thêm `spidev.bufsiz=65536` vào `/boot/firmware/cmdline.txt`.

