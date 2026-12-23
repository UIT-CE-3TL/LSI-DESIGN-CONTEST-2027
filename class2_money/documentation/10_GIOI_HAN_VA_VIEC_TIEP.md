# 10 – Đã kiểm tra gì, giới hạn, việc tiếp theo

← [09_PHAN_MEM_PI.md](09_PHAN_MEM_PI.md) · [Mục lục](README.md) · [11_GIAI_THICH_CODE.md](11_GIAI_THICH_CODE.md) →

Đọc chương này trước khi viết báo cáo hoặc trả lời giám khảo. Cập nhật mỗi khi chạy thêm.

---

## 1. Đã chạy và kết quả (10/12/2026, máy của Claude, chưa có PyTorch)

| Đã chạy | Kết quả |
|---|---|
| `net.py` cho `M8`, `M16`, các cỡ ảnh | khớp số trong `../docs/thiet_ke/model_spec.md` (20.410 tham số, 3.838.976 MAC cho `M8_64c`) |
| `make_synthetic.py` | 3.552 khung, 222 video; train/val/test = 2.560 / 496 / 496 khung |
| `data.py`, `data.py --save-aug` | chia tập đúng theo tờ và buổi; "rò rỉ: KHÔNG CÓ"; ảnh tăng cường nhìn hợp lý |
| `pi/doc_so.py` | mọi trường hợp tự kiểm tra đúng, kể cả câu chế độ 2 |
| `pi/money_reader.py --backend fake` trên ảnh giả | máy trạng thái chạy, đọc lần lượt 9 mệnh giá, in bảng thời gian |
| `golden_int.py`, `evaluate.py --int`, `chon_nguong.py`, `export.py`, `predict_image.py --int`, `money_reader.py --backend golden` | chạy hết, không lỗi, với một bộ **tham số ngẫu nhiên** dựng tạm (chỉ để thử đường code). Các con số in ra vô nghĩa nên không ghi lại; thư mục tạm đã xóa |
| `bo_phieu.py` | ví dụ ở chương 05 in đúng như mong đợi |

## 2. Chưa chạy

- **`train.py`, `quantize.py`, `thi_nghiem.py`, `evaluate.py` không có `--int`**: cần PyTorch. Máy của Claude bị chặn tải PyTorch ngày
  10/12. Sẽ chạy trong một luồng mới có PyTorch, hoặc nhóm chạy trên laptop (Phần A của chương 08).
- Vì vậy **chưa kiểm chứng** được: dòng "khớp từng bit: CÓ" của `quantize.py`, độ chính xác QAT, file `.mem` từ tham số thật.
- `xem_khung.py`: cần màn hình (cửa sổ OpenCV), chưa chạy.
- `prepare_single.py`: chưa có video thật. Đã đọc kỹ code, chưa chạy với dữ liệu.
- `money_reader.py --source camera`, `--backend spi`, `am_thanh.py` phát loa: cần Pi, camera, loa, board.

## 3. Giới hạn đã biết

| Giới hạn | Ảnh hưởng | Cách xử lý |
|---|---|---|
| Dữ liệu giả không giống tiền thật | điểm số trên dữ liệu giả không dự đoán được gì | chỉ dùng để kiểm tra code chạy |
| Số tờ ít (6 tờ mỗi mệnh giá) | val/test mỗi mệnh giá chỉ 1–2 tờ, độ chính xác dao động mạnh | mượn thêm tờ; báo cáo kèm số video |
| T, K/N mặc định (2,0; 5/7) chưa có căn cứ | chỉ để chạy thử | luôn chạy `chon_nguong.py` trên val |
| Ngưỡng chuyển động (25 mức, 8%) | có thể quá nhạy hoặc quá trơ | chỉnh khi có camera |
| Picamera2 "RGB888" coi là thứ tự B, G, R | nếu sai, màu bị đảo, mạng màu đọc sai | kiểm tra trên Pi: chụp tờ 20.000 (xanh) xem ảnh lưu có xanh không |
| `spidev.bufsiz` | ảnh 12.288 byte lớn hơn mặc định 4.096 | kiểm tra trên board |
| Bộ dữ liệu không có tờ 100, 200, 500 đồng và ngoại tệ | gặp ngoài đời thì có thể đọc nhầm | quay chúng làm video **nền** |
| Pi 5 tốn điện | không phải thiết bị cuối | nói rõ trong báo cáo: Pi là nền thử nghiệm |

## 4. Thay đổi so với tài liệu thiết kế (`../docs/`)

| Chỗ | Tài liệu thiết kế viết | Code làm |
|---|---|---|
| Tên lượt QAT int8 | "chốt khi viết code" | `M8_64c_q8` |
| Lệnh QAT | có `--arch --img --tag w4` | chỉ cần `--qat --wbits 4 --from M8_64c` (tự đặt tên `_w4`) |
| `prepare_single.py` | `--split <file>` | không có cờ này: luôn đọc `data/class2_money/split.csv`, chưa có thì tự tạo |
| `money_reader.py` | `--speak` / `--no-speak` | mặc định có tiếng; `--no-sound` để tắt |
| Ảnh kiểm thử của `export.py` | lấy từ test | lấy từ **val** (không đụng test trước cổng) |
| Nguồn dữ liệu mặc định | mọi `.npz` | mọi `.npz` **trừ** `synthetic` (trừ khi chỉ có `synthetic`) |
| Bỏ phiếu khi tờ rời khung | quên mệnh giá vừa đọc | quên mệnh giá **và xóa cửa sổ phiếu** (phiếu của tờ cũ không cộng cho tờ mới) |

`../docs/huong_dan/HUONG_DAN_MAY_BAN.md` và `../docs/thiet_ke/CAU_TRUC_CODE.md` đã sửa theo cột "Code làm".

## 5. Việc tiếp theo (theo `../docs/quan_ly/PLAN.md`)

1. Chạy Phần A của chương 08 trên máy có PyTorch; đối chiếu kết quả giữa máy Claude và laptop nhóm.
2. Gom tiền mẫu, điền `danh_sach_to.csv`, quay đợt 1.
3. Ghi âm từng từ.
4. Chế độ 2 (`L8`, `make_composite.py`, `label_notes.py`, `tach_to.py`): viết sau khi chế độ 1 chạy trên dữ liệu thật.
5. RTL: theo `../docs/thiet_ke/PHAN_CUNG.md`, kiểm tra với `export_<run>/testvec/`.

---

← [09_PHAN_MEM_PI.md](09_PHAN_MEM_PI.md) · [Mục lục](README.md) · [11_GIAI_THICH_CODE.md](11_GIAI_THICH_CODE.md) →
