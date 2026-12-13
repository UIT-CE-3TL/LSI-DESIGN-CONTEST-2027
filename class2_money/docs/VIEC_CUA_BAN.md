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
- [x] 1.5 Áp patch 06–07, chạy lại `prepare_public.py` (thêm BlindTrix, lọc ảnh trùng test), chạy vòng chung kết `chung_ket.py` (E8_64c, P5_64c, M16_64c)
  - [x] 1.5c Commit kết quả chung kết + sàng lọc D2 + log lên GitHub (`8715d28`, 13/12). Từ nay Claude tự kéo kết quả từ GitHub.

## Phần 2 – Dữ liệu của nhóm (tự quay)

Chốt 13/12: quay **một lần** ở nhà, đổi vị trí; 6 tờ mỗi mệnh giá: `t01`–`t03` train, `t04` val, `t05`–`t06` test. Khu `b01` (tường, ghế,
bàn, tối) cho train/val; khu `b02` (bếp, ban công) chỉ cho tờ test. Cấu trúc thư mục, tên file: `DU_LIEU.md` mục 3.

- [x] 2.1 Gom tiền mẫu (6 tờ mỗi mệnh giá), tạo `danh_sach_to.csv`, `danh_sach_buoi.csv`, `danh_sach_video.txt`
- [x] 2.2 Quay video (camera cố định ngang ngực, quay ra phía trước, không thấy mặt người quay; 30–40 giây/video)
- [x] 2.3 Quay video nền: `nen_x_b01_thang_{tuong,toi,ghe}`, `nen_x_b02_thang_{bep,bancong}`
- [x] 2.4 Đưa video lên Google Drive theo đúng cấu trúc thư mục (kiểm 13/12: 120 video tiền + 5 video nền, khoảng 30 GB, đủ, không trùng)
- [ ] 2.5 Tải từ Drive về `data/class2_money/videos/` (tải bản gốc, không nén lại)
  - [x] 2.5a Áp patch 09, 10, 11 và push (`3ccd0a7`)
  - ⏳ 2.5b Tải thư mục `LSI_tien` từ Drive (trình duyệt tự chia zip khoảng 2 GB) vào `D:\LSI DESIGN\videos_zip\`
  - [ ] 2.5c Giải nén vào `data/class2_money/videos/`, `python model/tao_danh_sach.py`, `xu_ly_video.py --kiem-tra`
- [ ] 2.6 `xu_ly_video.py` (trích khung, bỏ khung mờ) → `danh_dau_nen.py` (đánh dấu đầu/cuối không có tiền, xem ảnh kiểm tra)
      → `prepare_single.py` → `data.py`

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
