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

### Chiều 10/12: nhóm đồng ý, viết code chế độ 1

**Quyết định:** Ngọc Thắng đọc tài liệu và đồng ý; yêu cầu viết luôn code Python và hướng dẫn chạy từ A đến Z, trình bày giống
`class1_level2/documentation/`, cập nhật nhánh `class2-money` liên tục, đánh dấu tiến độ trong `PLAN.md` và `TONG_QUAN.md` mục 10.
Các điểm ở `TONG_QUAN.md` mục 8 **chưa chốt riêng từng điểm**; code dùng các giá trị đề xuất (10 lớp, `M8` ảnh màu 64×64, INT8 và thử INT4).

**Đã làm (Claude):**
- `model/`: `config`, `preprocess`, `make_synthetic` (dữ liệu giả), `xem_khung`, `prepare_single`, `data`, `net`, `qat`, `train`
  (float + QAT INT8/INT4), `bo_phieu`, `evaluate`, `chon_nguong`, `thi_nghiem`, `quantize`, `golden_int`, `export`, `predict_image`, `report`.
- `pi/`: `money_reader` (máy trạng thái, backend fake/golden/spi), `chuyen_dong`, `doc_so`, `am_thanh`, `spi_link`.
- `documentation/`: 11 chương kiểu `class1_level2/documentation/`, chương 08 là hướng dẫn chạy từ A đến Z.
- Sửa `docs/CAU_TRUC_CODE.md`, `docs/HUONG_DAN_MAY_BAN.md` cho khớp tên lệnh thật (bảng khác biệt: `documentation/10` mục 4).

**Đã chạy (máy của Claude):**
- `net.py`: `M8_64c` 20.410 tham số, 3.838.976 MAC, đúng như `model_spec.md`.
- `make_synthetic.py` + `data.py`: 3.552 khung, 222 video; train/val/test 2.560 / 496 / 496 khung; kiểm tra rò rỉ: không có.
- `pi/doc_so.py`: mọi trường hợp đúng. `money_reader.py --backend fake` trên ảnh giả: chạy đúng máy trạng thái, đọc 9 mệnh giá.
- `golden_int`, `evaluate --int`, `chon_nguong`, `export`, `predict_image --int`, `money_reader --backend golden`: chạy không lỗi với
  **tham số ngẫu nhiên** dựng tạm (chỉ để thử đường code; số in ra vô nghĩa, không ghi; đã xóa).
- Trong lúc thử đã sửa: `export.py` lỗi khi thiếu trường `w_shape`; ảnh kiểm thử RTL đổi sang lấy từ val; dữ liệu giả không bị trộn vào
  dữ liệu thật; bỏ phiếu xóa cửa sổ phiếu khi tờ rời khung.

**Chưa chạy được:** huấn luyện, QAT, `quantize.py` (cần PyTorch; máy của Claude bị chặn tải PyTorch hôm nay). Sẽ chạy trong một phiên mới
có PyTorch; nhóm chạy lại trên laptop theo `documentation/08_CHAY_TU_A_DEN_Z.md` Phần A để so.

## 12/12/2026

### Quyết định cách làm việc

- Ngọc Thắng yêu cầu Claude làm tiếp **từ A đến Z**: thử **nhiều kiến trúc** (như vòng chọn B3c của Class 1) rồi chọn
  những bản tốt nhất; chạy luôn huấn luyện; viết đủ tài liệu kiểu `class1_level2/` và `class2_vehicle/`; lộ trình phần cứng cụ thể.
- Việc nhóm phải làm bằng tay được chia thành mục nhỏ trong [`VIEC_CUA_BAN.md`](VIEC_CUA_BAN.md). Claude gửi **từng mục một**
  trong chat; xong mục nào thì đánh `[x]` và ghi nhật ký ở đây.
- Giao code bằng patch vào `D:\LSI DESIGN\reference\`, nhóm chạy `git am` rồi `git push` trên nhánh `class2-money`.

### Dữ liệu công khai tìm được (chưa kiểm tra giấy phép từng bộ)

Máy của Claude chỉ vào được GitHub (Kaggle, Roboflow, Hugging Face bị chặn), nên dùng các repo GitHub công khai có kèm ảnh:

| Repo | Nội dung | Dùng cho |
|---|---|---|
| `anh10010/VND_banknotes_classification_streamlit_app` | khoảng 5.200 ảnh, thư mục theo 9 mệnh giá 1.000 – 500.000 | Chế độ 1 |
| `Hoang-1910/yolo_vietnamese_currency` | bản xuất Roboflow "Money-Detection-1", khoảng 3.100 ảnh có khung bao | Cắt từng tờ (chế độ 1), nhiều tờ (chế độ 2) |
| `MonHauVD/nhan_dang_tien_Viet_Nam` | bản xuất Roboflow "Vietnamese Currency v1", khoảng 2.200 ảnh có khung bao | Như trên |
| `trongdat102/Vietnamese-currency-recognition` | khoảng 4.100 ảnh, 4 thư mục (00000, 10000, 20000, 50000) | Có thể có ảnh nền |

Bộ lớn hơn trên Roboflow/Kaggle (ví dụ BlindTrix "Money_VN_Regconization 2", CC BY 4.0) phải tải từ laptop của nhóm (mục 1.3).
Các bộ công khai **không có mã tờ, mã buổi quay**: chỉ dùng để so sánh kiến trúc sơ bộ; mô hình đi thi phải chấm trên tập test tự quay.
