# Việc của nhóm – checklist từng mục nhỏ

Cách làm việc (Ngọc Thắng chốt ngày 12/12/2026):

- Việc nào cần nhóm làm bằng tay (trên laptop, điện thoại, board) thì ghi ở đây, chia thành **mục nhỏ**.
- Trong chat, Claude gửi **từng mục một**, kèm lệnh copy–paste. Làm xong mục đó, báo lại (chụp màn hình kết quả),
  Claude mới gửi mục tiếp theo.
- Xong mục nào thì đánh `[x]` ở đây và ghi vào [`NHAT_KY.md`](NHAT_KY.md).
- Việc Claude tự làm (viết code, chạy thử trên máy cloud) ghi ở [`PLAN.md`](PLAN.md) và `NHAT_KY.md`, không ghi ở đây.

Ký hiệu: `[ ]` chưa làm · `[x]` xong · ⏳ đang làm.

## Phần 0 – Chuẩn bị máy

- [x] 0.1 Lấy nhánh `class2-money` về laptop và áp patch đầu tiên (file checklist này)
- [x] 0.2 Kiểm tra môi trường Python (PyTorch, OpenCV) chạy được code `class2_money/`

## Phần 1 – Dữ liệu công khai (có ảnh tiền thật ngay, chưa cần tự quay)

- [x] 1.1 Tải các bộ ảnh tiền Việt công khai trên GitHub về laptop (script tải sẵn)
- [x] 1.2 Chuyển các bộ đó thành file `.npz` của đề tài (`prepare_public.py`)
- [x] 1.3 (Nên làm) Tạo tài khoản Roboflow miễn phí, tải thêm bộ lớn hơn (BlindTrix)
- [x] 1.4 Chạy vòng sàng lọc kiến trúc trên laptop (cả 12 mạng: `sang_loc_b` 4 mạng lớn + `sang_loc_a` 8 mạng nhỏ)
- [ ] 1.5 Áp patch 06–07, chạy lại `prepare_public.py` (thêm BlindTrix, lọc ảnh trùng test), chạy vòng chung kết `chung_ket.py` (E8_64c, P5_64c, M16_64c)

## Phần 2 – Dữ liệu của nhóm (tự quay)

- [ ] 2.1 Gom tiền mẫu: mỗi mệnh giá nhiều tờ khác nhau, ghi `danh_sach_to.csv`
- [ ] 2.2 Quay buổi 1 (train)
- [ ] 2.3 Quay buổi 2 (val) và buổi 3 (test) ở nơi khác, ánh sáng khác
- [ ] 2.4 Quay video nền (tay không, bàn, áo, chợ…)
- [ ] 2.5 Chép video từ điện thoại lên laptop (không qua Zalo/Messenger)
- [ ] 2.6 Trích khung, tạo `single.npz`, xem thống kê

## Phần 3 – Huấn luyện trên laptop

- [ ] 3.1 Chạy lại vòng so sánh kiến trúc trên dữ liệu của nhóm
- [ ] 3.2 QAT INT8 / INT4, lượng tử hóa, golden, xuất `.mem`
- [ ] 3.3 Chọn ngưỡng bỏ phiếu, chấm tập test một lần, chốt mô hình

## Phần 4 – Chế độ 2 (nhiều tờ, tính tổng)

- [ ] 4.1 Chụp từng tờ trên nền trơn (để ghép ảnh nhiều tờ)
- [ ] 4.2 Chụp ảnh nhiều tờ thật làm tập test
- [ ] 4.3 Huấn luyện bộ tìm tờ, chấm tính tổng

## Phần 5 – Phần cứng (lộ trình: `documentation/14_LO_TRINH_PHAN_CUNG.md`)

- [ ] 5.1 Cài `iverilog`, `verilator`, `yosys` trong WSL; chạy `bash tb/chay_tb.sh` (3 khối số học đầu tiên phải PASS)
- [ ] 5.2 Mở Vivado trên Windows, tổng hợp thử `mac9` cho `xc7s25csga225-1` (int8 / int4), gửi báo cáo utilization
- (các mục sau chia khi tới giai đoạn H2–H7)

## Phần 6 – Raspberry Pi và demo

Chia mục nhỏ sau.
