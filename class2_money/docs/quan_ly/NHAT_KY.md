# Nhật ký – Đọc tiền Việt Nam

Ghi theo ngày các quyết định, kết quả thí nghiệm và sự cố. Kết quả chi tiết do script tự ghi sẽ nằm ở `../../model/results.md`.

## 10/12/2026

### Đã làm

- Tạo thư mục `class2_money/` trên nhánh `class2-money`: chỉ có tài liệu, chưa có code.
- Kiểm chứng trên trang tiền giấy của Ngân hàng Nhà nước (sbv.gov.vn, mục "A. Banknotes"): danh sách có 12 mệnh giá tiền giấy; 6 tờ polymer (10.000 – 500.000) và 6 tờ cotton (100 – 5.000), kèm kích thước và màu. Kích thước và màu dùng trong `TONG_QUAN.md` mục 2 lấy từ trang này.
- Kiểm chứng trên trang cuộc thi: Class 2 (ZERO7) đề tài tự do, bắt buộc báo cáo tổng hợp XC7S25CSGA225-1; hạn báo cáo CN 31/01/2027; thuyết trình T6 05/03/2027, hybrid, 10 phút / tối đa 10 slide + 5 phút hỏi đáp; giám khảo chấm tốc độ, diện tích và cả ý tưởng, tính độc đáo.
- Tính số tham số và MAC của `M8`, `L8` và các biến thể theo công thức của `class2_vehicle/model/chung/net.py` (`model_spec.md`).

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
- Sửa `docs/thiet_ke/CAU_TRUC_CODE.md`, `docs/huong_dan/HUONG_DAN_MAY_BAN.md` cho khớp tên lệnh thật (bảng khác biệt: `documentation/10` mục 4).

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

### Việc nhóm đã làm (theo `VIEC_CUA_BAN.md`)

- 0.1 Lấy nhánh `class2-money`, áp patch checklist, push (commit `447c37b` trên GitHub).
- 0.2 Môi trường laptop: PyTorch 2.15 (CPU, 4 luồng), OpenCV 5.1, NumPy 2.5; 8 nhân, RAM 7,3 GB; ổ WSL còn 921 GB, ổ D còn 76 GB.
- 1.1 Tải 4 bộ công khai về `data/class2_money/raw_public/` (4,7 GB kể cả lịch sử git): anh10010 4,0 GB, hoang1910 209 MB,
  monhauvd 186 MB, trongdat102 274 MB.

### Claude: dữ liệu công khai -> .npz (`model/du_lieu/prepare_public.py`)

- Xem ảnh mẫu: `anh10010` là khung webcam một người giơ tờ trước mặt (rất giống cảnh dùng thật); `trongdat102` cũng là
  webcam, thư mục `00000` là **nền** (tay không, không tiền); hai bộ Roboflow có khung bao, `monhauvd` nhiều ảnh nhiều tờ trên bàn.
  Hai bộ webcam bị **lật gương** (chữ số ngược) như webcam selfie; hoang1910 có bản lật ngang do Roboflow tăng cường.
- Giấy phép: hai bộ Roboflow ghi CC BY 4.0; anh10010, trongdat102 không ghi giấy phép → chỉ thí nghiệm nội bộ, không commit ảnh
  (kể cả ảnh xem thử `figures/so_do/public_mau.jpg`, đã thêm vào `.gitignore`).
- Chia tập: lần đầu gom ảnh gần trùng bằng mã băm cho cả 4 bộ thì **hỏng** (bộ webcam nền giống nhau nên cả lớp dính một nhóm,
  trongdat102 còn 3 nhóm). Đổi: bộ webcam chia theo khối 60 khung liền nhau, bỏ 8 khung mỗi bên ranh giới hai tập; bộ Roboflow
  gom theo tên ảnh gốc + ảnh trùng gần tuyệt đối.
- **Tập test = cả bộ hoang1910** (người khác, máy khác, phòng khác), mô hình không bao giờ thấy khi huấn luyện.
- Kết quả: 18.841 ảnh 96×96 – train 12.536, val 2.366, test 3.939; lớp nào cũng có ở cả 3 tập; `data.py`: không rò rỉ.
- Huấn luyện thử `M8_64c` 1 epoch trên máy Claude (2 nhân): 0,6 phút/epoch, đúng val 0,490 sau 1 epoch (chỉ để đo thời gian).

### Claude: nhiều kiến trúc (`config.ARCHS`, `net.py`)

Mô tả kiến trúc đổi sang danh sách tầng (số kênh, có pool không) giống `class1_level2/model/net.py`. 8 họ: `T4`, `M8`, `M12`,
`M16` (4 conv, đều có pool, khác độ rộng), `D8` (M8 + conv 64 ở 4×4, ý tưởng B3c), `E8` (cặp conv ở 8×8, ý tưởng E2_lite),
`P5` (5 lần pool, Linear nhỏ), `B3c` (đúng kiến trúc Class 1, ảnh 32×32). `python model/chung/net.py --all` in bảng tham số/MAC.

### Tối 12/12

- 1.2 (nhóm): `prepare_public.py` + `data.py` trên laptop cho **đúng từng con số** như máy Claude (18.841 ảnh; train 12.536 /
  val 2.366 / test 3.939; không rò rỉ).
- Claude: vòng sàng lọc 12 biến thể (`thi_nghiem.py --round sang_loc --epochs 15`) chạy trên máy Claude; vì máy Claude chậm
  (2 nhân, khoảng 1 phút/epoch), 4 mạng lớn nhất chuyển sang laptop (mục 1.4). Nguồn của vòng sàng lọc cố định 4 bộ `pub_*`
  (`thi_nghiem.ROUND_SOURCES`) để hai máy chạy giống nhau dù sau này thêm bộ BlindTrix.
- Kết quả đầu tiên: `T4_64c` đúng val 74,6% nhưng **test khác nguồn chỉ 38,9%**, rủi ro một lần nhìn (khung "chắc" mà sai)
  62,8%. Mạng tí hon học theo phòng/người quay chứ chưa học được tờ tiền. Đây đúng là lý do tập test phải khác nguồn.
- Chế độ 2, code mới: `prepare_multi.py` (ảnh nhiều tờ có khung bao, cùng cách chia tập với chế độ 1), `make_composite.py`
  (3.000 ảnh ghép, chỉ dùng để train), `finder.py` (bộ tìm tờ L8: train/eval/quantize/show), `doc_tong.py` (trọn chuỗi: tìm tờ →
  cắt → phân loại → luật an toàn → tổng tiền). `qat.py`, `golden_int.py`, `quantize.py`, `export.py` hiểu thêm tầng `head`
  (conv 1×1 từng ô) nên bộ tìm tờ cũng lượng tử hóa int8 và khớp từng bit (đã chạy thử 1 epoch: golden khớp PyTorch: có).

### 20:40 12/12 – Phát hiện ám màu camera, đổi tăng cường màu

- Trên test khác nguồn, `M8_32c` đoán gần như mọi tờ là **50.000** hoặc **20.000** (1.000: 2% đúng, 2.000: 0%, 10.000: 1%).
  Xem ảnh: bộ hoang1910 **ám hồng tím** (cân bằng trắng của camera khác), nên tờ nào cũng ngả màu giống tờ 50.000. Mạng dựa quá
  nhiều vào màu tuyệt đối. Bài học cho thiết bị thật: camera Pi sẽ có màu khác điện thoại lúc quay dữ liệu.
- Thí nghiệm nhanh (`M8_32c`, 15 epoch, cùng dữ liệu):

| Cách | Đúng val | Đúng test khác nguồn |
|---|---|---|
| Cũ: lệch màu ±3% | 76,1% | 41,9% |
| **Lệch cân bằng trắng từng kênh e^u, u ∈ [−0,25; 0,25] + độ bão hòa 0,6–1,3** | 61,5% | **51,1%** |
| Như trên + cân bằng trắng tự động (gray-world) trên Pi trước khi vào mạng | 67,5% | 45,0% |

- Chốt: bật tăng cường lệch cân bằng trắng làm mặc định (`config.WB_JITTER = 0.25`, `SAT_JITTER = (0.6, 1.3)`; tắt bằng
  `train.py --wb 0`); không dùng gray-world (xóa luôn màu của tờ tiền). Val giảm vì bài khó hơn, nhưng test khác nguồn mới là
  thước đo "đem ra ngoài đời".
- Bỏ kết quả vòng sàng lọc cũ (2 mạng đầu, tăng cường cũ). Chạy lại: `sang_loc_a` (8 mạng nhỏ, máy Claude) và `sang_loc_b`
  (4 mạng lớn: B3c_32c, E8_64c, M12_64c, M16_64c, laptop nhóm), 20 epoch, cùng nguồn, cùng tăng cường.
- Roboflow BlindTrix "Money_VN_Regconization 2": 4.030 ảnh gốc, 9 lớp, Object Detection, **CC BY 4.0** (ảnh chụp trang của nhóm).

### 20:50 12/12

- 1.3 (nhóm): tải Roboflow BlindTrix "Money_VN_Regconization 2" **version 2** (YOLOv8): train 9.129 / valid 563 / test 424 ảnh
  (10.116, đã gồm bản tăng cường của Roboflow), 440 MB, CC BY 4.0; giải nén vào `raw_public/blindtrix/`. Bộ này chỉ có trên laptop
  (không chép sang máy Claude); dùng ở vòng chung kết chạy trên laptop. `prepare_public.py` đọc tên lớp từ `data.yaml` của từng bộ.
- Patch 03, 04 đã lên GitHub (`a0e9efd`).
- Tăng cường ảnh chạy song song (`config.NUM_WORKERS`, `train.py --workers`; mỗi worker, mỗi epoch một seed riêng, lặp lại được).
  Máy Claude 2 nhân gần như không nhanh hơn (38 → 35 giây/epoch `M8_64c`); laptop 8 nhân dùng `--workers 3`.
- Chạy lại `sang_loc_a` (8 mạng nhỏ, 20 epoch, tăng cường mới) trên máy Claude.
- Tài liệu: chương 12 (so sánh kiến trúc), 13 (chế độ 2), 14 (lộ trình phần cứng); cập nhật README, 01, 08 (Phần P, Phần D), 11,
  `docs/thiet_ke/DU_LIEU.md` (dữ liệu công khai, quay bằng nhiều camera và camera Pi), `docs/thiet_ke/CAU_TRUC_CODE.md`, `TONG_QUAN.md` mục 10.

### 21:00–21:40 12/12 – Laptop chạy vòng so sánh; Claude: bộ tìm tờ, RTL khối số học

- **Laptop nhanh hơn máy Claude khoảng 10 lần** (`B3c_32c` 8 giây/epoch so với 1–2 phút) → chuyển cả `sang_loc_a` sang laptop
  (tự chạy sau `sang_loc_b`). Kết quả đầu: `B3c_32c` đúng val 83,1%, **test khác nguồn 57,4%**, rủi ro một lần nhìn 22,5%.
- Rò rỉ giữa các bộ: so mã băm ảnh gốc với bộ test hoang1910: monhauvd có 2 ảnh trùng gần hẳn (≤ 4/64 bit), anh10010 và trongdat102
  không có. `prepare_public.py`, `prepare_multi.py` thêm bước bỏ ảnh train/val trùng ảnh test (`TEST_DUP = 4`); áp dụng khi chạy lại
  sau vòng so sánh (để vòng so sánh dùng cùng một dữ liệu từ đầu đến cuối). BlindTrix (Roboflow, dễ chép ảnh của nhau) sẽ được lọc.
- **Bộ tìm tờ `L8_96g`** (máy Claude, 30 epoch): lần 1 F1 val 0,851; nhìn ảnh kết quả thấy **tờ lớn cầm sát camera bị tách thành 2 tâm**
  (đếm thành 2 tờ – nguy hiểm khi tính tổng). Sửa: (1) `finder.detect` gộp hai tâm cách nhau < 0,5 × cạnh tờ; (2) `make_composite.py`
  thêm tờ lớn (cạnh 55–94/96 điểm ảnh) cho ảnh 1–2 tờ; (3) chấm tâm đúng theo ngưỡng max(1,5 ô; 30% cạnh tờ). Kết quả bản cuối:

| Tập | Tâm tờ F1 | Đếm đúng số tờ | Ghi chú |
|---|---|---|---|
| val (monhauvd, nhiều tờ trên bàn) | 0,865 | 62,3% (ảnh 1 tờ 66,7%, 3 tờ 77,8%, 5 tờ 11,1%) | số nguyên int8 F1 0,833 (float 0,838 trước khi đổi cách chấm); golden khớp từng bit |
| test (hoang1910, một tờ cầm tay) | 0,591 | 48,9% | khác nguồn; dữ liệu train chưa có tờ cầm tay thật → chờ BlindTrix trên laptop |

  Đánh giá: chế độ 2 hiện mới đủ cho tờ trải trên bàn ít tờ; ảnh 5 tờ đếm đúng rất thấp. Cần BlindTrix + ảnh tự chụp (mục 4.1–4.2).
- **RTL giai đoạn H1 xong sớm** (máy Claude cài được iverilog 12, verilator 5.020, yosys 0.33): `rtl/requant.v`, `rtl/mac9.v`
  (tham số `WBITS` 8/4), `rtl/argmax_margin.v`, testbench tự kiểm tra, vector do `tb/gen_vectors.py` sinh bằng chính hàm của
  `golden_int.py`. Kết quả: lint sạch cả 3; requant 100.000/100.000 mẫu; mac9 3.000/3.000 điểm ảnh (≈ 50.000 cửa sổ) cả int8 và int4;
  argmax_margin 20.000/20.000 nhóm (kể cả bằng điểm). Lỗi lần đầu ở testbench requant (so lệch một chu kỳ), đã sửa bằng cách so theo
  số thứ tự mẫu.
- Ước lượng diện tích một làn `mac9` (yosys, 7-series): int8 dùng DSP 9 DSP + 34 LUT; int8 chỉ LUT 1.311 LUT; **int4 chỉ LUT 733 LUT
  (ít hơn 44%)** → 8 làn int4 không cần DSP ≈ 5.900 LUT (40% chip). Số chính thức chờ Vivado (mục 5.2).
- `chung_ket.py`: vòng chung kết một lệnh (2 seed → PTQ int8, QAT int8, QAT int4 → chọn ngưỡng → chấm golden) cho laptop.

## 13/12/2026

### Kết quả vòng sàng lọc (laptop, tối 12/12) và chọn mạng

- 1.4 (nhóm): `sang_loc_b` xong tối 12/12. Lệnh tự chờ để chạy `sang_loc_a` bị **kẹt** do lỗi của Claude: `pgrep -f "round sang_loc_b"`
  khớp với chính dòng lệnh chờ (có chữ đó) nên chờ mãi; nhóm chạy tay `sang_loc_a`, xong 8 mạng trước khi laptop tắt đêm 12/12.
  Bài học: chờ tiến trình bằng PID (`wait`/`tail --pid`), không bằng `pgrep -f` với chuỗi có trong chính lệnh chờ.
- Gộp 2 vòng: `thi_nghiem.py` thêm `save_rows` (lưu `model/ket_qua/so_sanh_<vòng>.json`) và `--gop`; 2 bảng của laptop được chuyển sang
  `so_sanh_sang_loc_a.json`, `so_sanh_sang_loc_b.json` (đọc lại từ `docs/ket_qua/so_sanh_kien_truc.md` của laptop), gộp thành vòng `sang_loc`
  và hình chung `figures/so_do/so_sanh_kien_truc.png`.

| Mạng | Đúng val | Đúng test khác nguồn | Rủi ro 1 lần nhìn | Triệu MAC |
|---|---|---|---|---|
| **E8_64c** | 83,5% | **69,5%** | **12,1%** | 5,02 |
| M16_64c | 88,3% | 67,1% | 17,9% | 13,58 |
| P5_64c | 79,2% | 65,4% | 18,9% | 4,13 |
| M12_64c | 85,0% | 65,2% | 20,1% | 7,97 |
| D8_64c | 79,9% | 62,4% | 26,8% | 4,14 |
| M8_64c | 77,0% | 61,1% | 17,8% | 3,84 |
| D8_48c | 73,6% | 58,3% | 23,4% | 2,33 |
| B3c_32c | 83,1% | 57,4% | 22,5% | 4,00 |
| M8_48c | 72,7% | 55,0% | 37,4% | 2,16 |
| T4_64c | 60,2% | 52,8% | 22,7% | 1,18 |
| M8_32c | 68,0% | 52,3% | 30,6% | 0,96 |
| M8_64g | 52,3% | 43,2% | 7,9% | 3,25 |

- Nhận xét (chi tiết `documentation/12` mục 4): E8 (cặp conv ở 8×8) tốt nhất cả độ đúng lẫn rủi ro, rẻ hơn M16 gần 3 lần; ảnh 64 > 48 > 32;
  ảnh xám kém hẳn; rộng hơn (M12, M16) đúng val cao nhưng test không hơn; B3c nguyên bản của Class 1 không đủ (57,4%). Lớp khó nhất:
  5.000 và 10.000 (E8: 42,6%, 48,7%). Ngưỡng chung T = 2,0 quá cao (độ phủ 20–34%, đọc được sau bỏ phiếu ~5%) → chọn T riêng ở vòng chung kết.
- **Chọn vào vòng chung kết: `E8_64c` (ứng viên chính), `P5_64c` (rẻ), `M16_64c` (mốc trên).**
- `chung_ket.py` chạy thử trên máy Claude (T4_64c, 1 epoch, 1 seed, QAT 1 epoch): chạy trọn không lỗi (train → PTQ int8 → QAT int8 → QAT int4
  → chọn ngưỡng → chấm golden; golden khớp PyTorch từng bit). Đã xóa kết quả chạy thử.

### 07:40 13/12 – Phiên bản dữ liệu D1/D2, vòng chung kết bắt đầu

- 1.5a–b (nhóm): patch 06–07 lên GitHub (`b7afc89`); `prepare_public.py` chạy lại có BlindTrix: blindtrix 10.116 ảnh gốc → 2.867 nhóm →
  17.179 khung (train 13.374 / val 3.805), **không ảnh nào trùng tập test**; monhauvd bỏ 2 ảnh trùng test. Tổng 36.012 khung (gấp đôi),
  không rò rỉ. Bộ nhiều tờ: blindtrix train 7.979 / val 2.137 ảnh (có 81 + 22 ảnh ≥ 6 tờ).
- 1.5c (nhóm): `chung_ket.py --only E8_64c,P5_64c,M16_64c` bắt đầu 07:44 trên laptop.
- Ngọc Thắng yêu cầu: khi dữ liệu thay đổi phải ghi rõ và so sánh công bằng (cùng dữ liệu). Đặt tên phiên bản dữ liệu trong
  `config.DATA_VERSIONS`: **D1** = 4 bộ GitHub (vòng sàng lọc 12/12); **D2** = D1 + BlindTrix, lọc ảnh trùng test (từ 13/12). Mọi bảng
  (`thi_nghiem.py`, `chung_ket.py`) có cột "Dữ liệu". Thêm vòng `sang_loc_d2` (12 biến thể, tên `<biến thể>_d2`) và
  `thi_nghiem.py --doi-chieu sang_loc,sang_loc_d2` (bảng từng biến thể: test D1, test D2, thay đổi, hạng D1 → D2; tập test giống hệt
  nên so trực tiếp được). Vòng `sang_loc_d2` chạy tự động trên laptop sau vòng chung kết.

### 08:00–12:00 13/12 – Nhóm quay video; Claude: quy trình xử lý video tự quay, biểu đồ

- Vòng chung kết trên laptop (golden số nguyên, dữ liệu D2, 40 epoch, 2 seed): E8_64c xong khoảng 10:00, P5_64c sau đó.

| Mạng | Bản | Đúng val | Đúng test khác nguồn | Rủi ro (ngưỡng chọn trên val) | Đọc sai sau bỏ phiếu (val) |
|---|---|---|---|---|---|
| E8_64c | PTQ int8 | 85,5% | 72,6% | 18,0% | 0,7% |
| E8_64c | **QAT int8** | **86,7%** | **76,2%** | **15,9%** | 0,7% |
| E8_64c | QAT int4 (conv1, fc int8) | 85,4% | 74,0% | 18,7% | 0,8% |
| P5_64c | PTQ int8 | 84,0% | 76,3% | 17,1% | 1,0% |
| P5_64c | QAT int8 | 85,4% | 75,7% | 20,9% | 0,8% |
| P5_64c | QAT int4 | 83,6% | 72,7% | 24,4% | 0,9% |

  Hai seed của E8 gần như trùng (đúng val float 86,3% và 86,3%) → ổn định. INT4 của E8 giảm 1,3 điểm val và 2,2 điểm test so với QAT
  int8, **chưa đạt luật** (≤ 1 điểm, không tăng đọc sai) → bản đi thi tạm chốt **QAT int8**, INT4 để làm thí nghiệm diện tích.
  Lưu ý: vòng chung kết khác vòng sàng lọc ở **cả dữ liệu (D1 → D2) lẫn số epoch (20 → 40)**; phần do dữ liệu sẽ tách được khi có
  vòng `sang_loc_d2` (cùng 20 epoch, chỉ khác dữ liệu). Rủi ro ở bảng này tính ở ngưỡng chọn riêng, không so với rủi ro ở T = 2,0.
- Quay video (nhóm): chốt quay **một lần** ở nhà, 6 tờ/mệnh giá (`t01`–`t03` train, `t04` val, `t05`–`t06` test), camera **cố định**
  ngang ngực quay ra trước (không đeo được trên ngực; không để thấy mặt). Khu `b01` (tường hơi tối, ghế; vài video đầu có bàn, tối) cho
  train/val; khu `b02` (bếp, ban công) chỉ cho tờ test. Video 30–40 giây, lật nhanh; có video quên tắt vài giây sau khi cất tiền.
- Code mới cho mục 2.6:
  - `xu_ly_video.py`: kiểm tra tên mọi video trước, trích 1 khung mỗi 3 khung (song song), cắt ô vuông giữa 256×256, bỏ khung mờ
    nhòe hẳn (phương sai Laplacian < max(8; 25% trung vị của video)), ghi `frames/thong_ke_khung.csv`.
  - `danh_dau_nen.py`: mạng E8_64c_ck chấm từng khung; đoạn liên tiếp đoán "nền" ở **đầu và cuối** video (≥ 3 khung) → `khong_co_to.txt`
    (đổi thành nhãn nền); ảnh kiểm tra `model/out/danh_dau_nen_*.jpg`. Khung nền ở giữa video không tự đánh dấu.
  - `prepare_single.py`: dòng `<buổi>_<vị trí>` trong `danh_sach_buoi.csv` (ví dụ `b01_ghe,val`) ưu tiên hơn dòng `<buổi>` → video nền
    ghế vào val dù chỉ quay một buổi.
  - Thử cả chuỗi bằng 2 video giả (tờ 20.000 + 60 khung nền ở cuối; video nền ghế): tên file kiểm tra đúng (bắt được 1 tên sai còn sót),
    đánh dấu đúng 60/60 khung nền ở cuối, video nền ghế vào val, 120 khung 20.000 ở train. Đã xóa dữ liệu thử.
  - `config.DATA_VERSIONS` thêm **D3** = D2 + tự quay (`single.npz`) và **TQ** = chỉ tự quay.
- `ve_bieu_do.py` + `docs/ket_qua/BIEU_DO.md` (tự sinh): độ đúng 12 kiến trúc (D1, thêm D2 khi có), bản đồ nhiệt từng mệnh giá × kiến trúc,
  vòng chung kết (độ đúng và rủi ro, hai hình riêng), số khung theo lớp/tập, ma trận nhầm lẫn + ảnh ví dụ (`--run`), diện tích mac9.
  Bảng màu kiểm bằng công cụ kiểm tra người mù màu (đạt; độ tương phản thấp nên mọi cột đều ghi số).

### 12:00–13:00 13/12 – RTL H2a: `conv_engine` chạy một tầng conv, khớp golden

- `rtl/conv_engine.v`: PAR = 8 làn `mac9` (mỗi làn một kênh ra) + `requant`; nạp trọng số của nhóm 8 kênh ra vào RAM nhỏ từng làn (mỗi chu kỳ
  có đủ 9 trọng số), đọc cửa sổ 3×3 **tuần tự** (bản H2a, ưu tiên đúng), MaxPool 2×2 lấy max ngay trong thanh ghi (duyệt 4 điểm của ô 2×2).
  Tham số tầng (C_in, C_out, S, pool, shift, địa chỉ trọng số/bias) đọc từ `layers.mem` của `export.py`.
- Testbench `tb/tb_conv_engine.v`: đọc `layers.mem`, `all_w.mem`, `all_b.mem`, `testvec/img<i>_input|_conv<n>.mem` của một mạng thật
  (`E8_64c_rtl`: E8 train 2 epoch chỉ để có trọng số thật; PTQ int8; export 8 ảnh), chạy từng tầng, so từng byte.
- Lần đầu sai toàn bộ: bộ nhớ trễ **2 chu kỳ** kể từ lúc FSM chọn địa chỉ (thanh ghi địa chỉ + RAM đọc đồng bộ) mà code chỉ chờ 1 → byte vào sai ô
  cửa sổ. Sửa: cờ hợp lệ đi qua 2 tầng trễ, thêm một nhịp chờ cuối khi đọc cửa sổ. Lần hai: **40/40 PASS** (8 ảnh × 5 tầng conv, có tầng conv
  không pool của E8). Lint verilator sạch (sau khi đổi tên `inside` – từ khóa SystemVerilog – và ghi rõ độ rộng bit).
- Tốc độ bản H2a: khoảng 0,97 triệu chu kỳ cho 5 tầng conv (≈ 48 ms @20 MHz, chưa tính fc). Mục tiêu sau H2b (9 ngân hàng nhớ, 1 cửa sổ/chu kỳ):
  nhanh hơn khoảng 9 lần (≈ 5 ms).

### 14:00 13/12 – Kiểm kê video tự quay trên Google Drive, chuẩn bị tải về

- Lần kiểm 1 (121 video, khoảng 29 GB) thấy 3 lỗi: (1) `train3` có 2 file cùng tên `50000_t03_b01_thang_ghe`, một file trùng từng byte
  với `100000_t03_b01_thang_ghe` (tải lên hai lần dưới hai tên); (2) `20000_t05_b02_thang_bep` chỉ khoảng 1 MB (hỏng); (3) chưa có video nền.
- Nhóm sửa; lần kiểm 2: **120 video tiền + 5 video nền = 125 video, khoảng 30 GB**, mỗi thư mục đủ mệnh giá × vị trí, không trùng tên
  (bảng ở `DU_LIEU.md` mục 8).
- Phần lớn file trên Drive mất đuôi `.MOV`. `xu_ly_video.py` nay nhận cả file không đuôi nếu 4 byte thứ 5–8 của file là `ftyp`
  (đầu khối của MOV/MP4); file có đuôi khác (`.zip`, `.csv`) bị bỏ qua.
- `model/du_lieu/tao_danh_sach.py` (mới): tạo `danh_sach_to.csv` (54 dòng: 9 mệnh giá × `t01`–`t06`) và `danh_sach_buoi.csv`
  (`b01,train` · `b02,test` · `b01_ghe,val`), không ghi đè file đã có. Thử với danh sách 125 tên: 56 video train, 19 val, 38 test (gồm nền).
- `prepare_single.py`: bỏ cảnh báo "tờ val nhưng buổi b01 ghi train" (đúng kế hoạch quay một buổi, tờ khác nhau nên không rò rỉ); chỉ còn
  cảnh báo khi lẫn test với train/val.

### 14:10 13/12 – Kết quả vòng chung kết và vòng sàng lọc D2; chọn ứng viên tạm

- Laptop chạy xong `chung_ket.py --only E8_64c,P5_64c,M16_64c` (D2, 40 epoch × 2 seed, PTQ/QAT8/QAT4, golden số nguyên) rồi
  `thi_nghiem.py --round sang_loc_d2` (12 mạng, 20 epoch, D2) và `--doi-chieu sang_loc,sang_loc_d2`. Nhóm commit kết quả + log (`8715d28`).
- **Chung kết** (test = hoang1910): M16_64c đúng test 82,7 / 82,3 / 82,5% (PTQ8 / QAT8 / QAT4), rủi ro 14,4 / 15,8 / 11,8%;
  E8_64c 72,6 / 76,2 / 74,0%; P5_64c (seed 2) 76,3 / 75,7 / 72,7%. Hai seed lệch ≤ 0,4 điểm val.
- **Quy tắc INT4**: M16 đạt (−0,2 điểm test, đọc sai 0,6% thấp nhất, 71,3 → 41,4 KB); E8 (−2,2) và P5 (−3,6) không đạt.
- **Sàng lọc D2 so với D1** (cùng mọi thứ, chỉ khác dữ liệu): M16 +10,2 điểm (67,1 → 77,3%), M12 +8,3; E8 −1,4, P5 +1,1. Hạng 1 đổi từ E8
  sang M16. Kết luận "rộng hơn không giúp" của vòng D1 không còn đúng khi có thêm dữ liệu → mọi bảng giữ cột Dữ liệu, chốt lại khi có D3.
- Lớp khó nhất vẫn là 10.000 (M16 sàng lọc D2: 32%); 20.000 và 200.000 phụ thuộc màu (ảnh xám: 12%).
- "Đọc được sau bỏ phiếu" chỉ 25–40% chuỗi val ở mức đọc sai ≤ 1%: thiết bị an toàn nhưng hay im lặng. Kỳ vọng dữ liệu tự quay nâng con số này
  (cần đo, chưa có số).
- **Quyết định tạm:** ứng viên chính `M16_64c_ck_w4f8` (QAT INT4), dự phòng `E8_64c_ck_q8`. Chốt sau khi huấn luyện lại trên D3.
  Ước lượng phần cứng (chưa tổng hợp): M16 khoảng 9,4 ms conv @20 MHz với H2b 8 làn; INT4 trên LUT khoảng 5,9 nghìn LUT, INT8 trên DSP 72/80 DSP.
- Biểu đồ: `ve_bieu_do.py` vẽ lại `bd_kien_truc` (D1 cạnh D2), `bd_tung_lop` (D2), thêm `bd_chung_ket` (đưa chú thích lên trên, không đè cột).
  `documentation/12` mục 5 viết lại đầy đủ (5.1 kết quả, 5.2 D1 → D2, 5.3 quyết định).

### 16:00 13/12 – Video đã về laptop; chuẩn bị huấn luyện D3

- Mục 2.5 xong: 15 file zip (28 GiB) giải nén ra 125 video (28 GB) trong `data/class2_money/videos/LSI_tien/`; `tao_danh_sach.py` tạo
  `danh_sach_to.csv` (54 dòng) và `danh_sach_buoi.csv` (3 dòng); `xu_ly_video.py --kiem-tra`: 125 tên đúng quy ước.
- Mục 2.6a bắt đầu 15:57 trên laptop: `xu_ly_video.py --jobs 6`, log `~/xu_ly_video.log`.
- `chung_ket.py` thêm `--name` và `--tag` để lượt D3 **không ghi đè** lượt D2 (`--name d3 --tag ck3` → `docs/ket_qua/chung_ket_d3.md`,
  `model/ket_qua/chung_ket_d3.json`, mục "Chung kết D3" trong `results.md`, lượt chạy `<biến thể>_ck3`). Khi tập test có từ 2 nguồn, bảng có thêm
  phần **theo từng nguồn test** (đúng, rủi ro, độ phủ ở cùng ngưỡng T) – D3 sẽ tách hoang1910 (khác người, khác camera) với tự quay.
  Thử trên máy Claude với một nguồn test giả (T4, 1 epoch): chạy trọn, bảng từng nguồn đúng định dạng; kiểm tra rò rỉ của `data.py` bắt được
  lần thử đầu (nguồn giả dùng chung mã tờ với monhauvd). Đã xóa dữ liệu thử.
- `danh_dau_nen.py` mặc định dùng `M16_64c_ck` (tốt nhất vòng chung kết D2) thay cho `E8_64c_ck`.
- Sửa lỗi `documentation/12`: patch 12 vô tình chép đôi nội dung chương (mục 1–5 xuất hiện hai lần); nay còn một bản.
- Checklist: Phần 2 chia 2.6a/b/c; Phần 3 viết lại theo kế hoạch D3 (chung kết M16 + E8 trên D3, chốt mô hình, xuất `.mem`).

### 16:10–17:30 13/12 – RTL H3: cả mạng chạy trên `money_core`, khớp golden từng bit

- `rtl/fc_engine.v` (mới): tầng Linear, **một bộ nhân**, mỗi chu kỳ một tích x[i]·W[k][i]; địa chỉ trọng số chỉ cần tăng dần vì các hàng nằm
  liền nhau. Khoảng 10,3 nghìn chu kỳ cho fc 1024 → 10 (khoảng 1% thời gian cả mạng).
- `rtl/money_core.v` (mới): đọc `layers.mem` từng tầng, chạy `conv_engine` (type 0) hoặc `fc_engine` (type 1), hai bộ đệm feature map ping-pong
  (tầng chẵn đọc A ghi B, tầng lẻ ngược lại), `argmax_margin` cho (lớp, margin). `w_base/9` tính bằng trừ dần (không cần bộ chia).
- `model/luong_tu/export.py`: hàng trọng số fc trong `all_w.mem` được đệm 0 cho đủ bội số của 9 (1024 → 1026) để mỗi từ ROM 9 trọng số thuộc trọn một hàng.
- `tb/tb_money_core.v` (mới): nạp ảnh, chạy cả mạng, so 10 logit + (lớp, margin). Kết quả với `E8_64c_rtl` (6 tầng): **8/8 ảnh PASS**,
  10/10 logit khớp, 985.027 chu kỳ/ảnh (≈ 49 ms @20 MHz). `chay_tb.sh` thêm lint + mô phỏng cả mạng.
- **Lỗi tài nguyên tìm thấy bằng yosys và đã sửa:** bản đầu cần **90 DSP48 (chip có 80)**: 7 DSP cho phép nhân tính địa chỉ trong `conv_engine`
  và 9 DSP cho làn `mac9` riêng của fc. Sửa: `conv_engine` tính địa chỉ bằng bộ đếm + phép cộng (vẫn khớp golden cả 5 tầng), fc dùng 1 bộ nhân.
  Sau sửa: 73 DSP, khoảng 2.900 LUT (20%), 2.130 FF, 24 RAMB36 (53%, chưa gồm ROM trọng số).
- Rủi ro mới ghi nhận: **BRAM**. ROM trọng số M16 int8 thêm khoảng 16 RAMB36 → khoảng 40/45. Cách giảm: bộ đệm 16 KB (`ABITS = 14`), hoặc INT4.

### 17:30 13/12 – Trích khung xong (mục 2.6a)

- `xu_ly_video.py --jobs 6` trên laptop (15:57 → khoảng 17:30): **125/125 video, 54.168 khung** giữ trên 54.210 khung lấy (1 khung mỗi 3 khung gốc);
  chỉ 0,1% bị bỏ vì mờ nhòe hẳn. Mỗi video 335–694 khung (một số video quay 60 khung/giây). Video nền: 362–387 khung mỗi video.
- `danh_dau_nen.py` thêm báo cáo `model/out/danh_dau_nen.csv` và tóm tắt theo nhóm tờ (t01–t03, t04, t05–t06) và theo mệnh giá: trên các khung còn
  nhãn tiền, mạng M16_64c_ck (chỉ học dữ liệu công khai D2) đọc đúng bao nhiêu, đọc ra mệnh giá khác bao nhiêu. Đây là số đo khoảng cách miền dữ liệu
  (camera, cách giơ tờ của nhóm so với dữ liệu công khai) **trước** khi học video tự quay; so với kết quả sau khi học D3 để thấy dữ liệu tự quay giúp bao nhiêu.

### 17:40 13/12 – Mạng chỉ học dữ liệu công khai đọc video của nhóm rất kém; đổi cách đánh dấu nền

- `danh_dau_nen.py --run M16_64c_ck` trên 120 video có tiền (52.349 khung), mỗi khung một lần nhìn, chưa ngưỡng, chưa bỏ phiếu, trung bình theo video:
  | Nhóm tờ | Đúng % | Đọc ra mệnh giá khác % | Số video |
  |---|---|---|---|
  | t01–t03 (train) | 41,3 | 44,5 | 65 |
  | t04 (val) | 42,9 | 38,2 | 19 |
  | t05–t06 (test, khu b02) | 34,2 | 47,1 | 36 |
  Theo mệnh giá: 1.000 33%, 2.000 19%, 5.000 29%, 10.000 52%, 20.000 55%, 50.000 37%, 100.000 42%, 200.000 43%, 500.000 44%.
- So với 82,7% trên bộ hoang1910 (cùng mạng): **khoảng cách miền dữ liệu rất lớn**. Camera của nhóm cố định, quay cả bàn tay và cảnh
  (tờ chiếm phần nhỏ ô vuông giữa), tờ lật nhanh; dữ liệu công khai phần lớn chụp tờ to, rõ. Đây là lý do chính phải học video tự quay (D3),
  và là số đo "trước" để so với kết quả "sau" khi học D3.
- Đánh dấu nền tự động (chỉ 390 khung, 0,7%) **không đáng tin**: xem ảnh kiểm tra thấy khung trống (tường, ghế, đã cất tiền) ở cuối nhiều video
  vẫn còn nhãn tiền, và một số khung có tờ rõ (ví dụ `2000_t04_b01_thang_ghe`, `50000_t04_b01_thang_tuong`) bị đánh dấu nhầm thành nền.
  Mạng chưa từng thấy camera này nên không dùng để dán nhãn được.
- Đổi cách: `model/du_lieu/soat_dau_cuoi.py` (mới) vẽ dải 12 ô đầu + 12 ô cuối của từng video (mỗi ô cách 5 khung, có số vị trí). Claude xem ảnh,
  ghi bảng `cat_dau_cuoi.csv` (vị trí ô đầu tiên và ô cuối cùng còn thấy tờ). `--ghi` đổi đoạn trống thành **nền**, khung chuyển tiếp giữa ô trống
  và ô có tờ thì **bỏ** (`bo_khung.txt`, không dùng để học); bản đánh dấu tự động được đổi tên `khong_co_to_tu_dong.txt` (giữ lại, không xóa).
  `prepare_single.py` đọc thêm `bo_khung.txt`.
- Giới hạn còn lại (ghi vào báo cáo): khung giữa video lúc tờ lật ra ngoài khung hình vẫn mang nhãn tiền (không soát từng khung).

### 18:10–19:00 13/12 – Soát tay đầu/cuối 120 video; phát hiện một video trùng

- Claude xem 12 ảnh soát (`soat_dau_cuoi.py --ve`; mỗi video 12 ô đầu + 12 ô cuối, cách 5 khung), phóng to phần đuôi từng ảnh để xem kỹ.
  Kết quả ghi ở `model/ket_qua/cat_dau_cuoi.csv` (có cột ghi chú lý do):
  - **Đầu video:** gần như mọi video bắt đầu khi tờ đã trong khung; chỉ 4 video có đoạn đầu trống
    (`10000_t05_bancong`, `2000_t01_tuong`, `500000_t03_tuong`, `50000_t01_tuong`).
  - **Cuối video:** 41 video có đoạn cuối trống (ghế, tường trống, chỉ còn cánh tay, đi lại tắt máy) – đúng như nhóm báo khi quay.
  - Tổng: **43/120 video** có sửa; **320 khung đổi thành nền**, **180 khung chuyển tiếp bỏ** (không chắc).
  - Nguyên tắc: chỉ cắt khi chắc chắn không thấy tờ; khung có một mẩu tờ ở mép khung được giữ nhãn tiền (vẫn là tờ thật). Khi đoạn cuối có mẩu tờ ở mép
    mà phần lớn là cảnh trống (ví dụ `500000_t06_b02_thang_bep` khung 397), chấp nhận đổi thành nền: im lặng khi tờ gần như ra khỏi khung là hành vi an toàn.
- **Video trùng:** `20000_t05_b02_thang_bep` và `20000_t06_b02_thang_bep` **giống hệt nhau** (cùng 222.857.064 byte trên Drive, cùng 370 khung, ảnh soát
  trùng từng ô). Khi sửa video 1 MB bị hỏng lúc chiều, video tờ t06 đã được tải lên lại dưới tên t05. So kích thước cả 125 video trên Drive: chỉ có cặp này trùng.
  Xử lý: tạm cất thư mục khung của `20000_t05_b02_thang_bep` ra ngoài `frames/` (không dùng); tập test thiếu một video tờ 20.000 t05 ở bếp cho tới khi quay lại.
- Giới hạn còn lại: khung giữa video lúc tờ lật ra khỏi khung hình vẫn mang nhãn tiền (không soát từng khung; ước lượng từ ảnh soát: ít).

### 18:45 13/12 – Dữ liệu D3 xong; bắt đầu vòng chung kết D3

- Video trùng `20000_t05_b02_thang_bep`: nhóm quyết định **bỏ**, không quay lại (tập test tự quay còn 35 video tiền + 2 video nền).
- `prepare_single.py`: `split.csv` cho 124 video; `single.npz` **53.618 khung** (320 khung nền từ bảng cắt, 180 khung bỏ).
- `data.py` với 6 nguồn (D3): **89.630 khung**; train 51.758 / val 13.793 / test 24.079. Mỗi mệnh giá có 4.672–5.899 khung train, nền 4.115.
  Test gồm khu `b02` của nhóm (bếp 6.733 + ban công 13.407 khung, kể cả nền) và hoang1910. **Kiểm tra rò rỉ: không có.**
- 18:43: `chung_ket.py --only M16_64c,E8_64c --name d3 --tag ck3` chạy trên laptop (2 seed × 40 epoch + QAT INT8 + QAT INT4 mỗi mạng).
  Ước lượng từ vòng sàng lọc D2 (M16: 0,8 phút/epoch với khoảng 36 nghìn khung): khoảng 6–8 tiếng.

### 21:30 13/12 – Chung kết D3 lỗi lúc bắt đầu; sửa `train.py`

- `~/chung_ket_d3.log` dừng ở lỗi `_pickle.UnpicklingError: pickle data was truncated` trong `multiprocessing/forkserver.py` (worker của DataLoader).
- Nguyên nhân: laptop dùng **Python 3.14**, bản này đổi cách tạo tiến trình con mặc định trên Linux từ `fork` sang `forkserver`. Với `forkserver`,
  mỗi worker nhận bản sao của cả tập ảnh qua pickle; D3 (khoảng 52 nghìn ảnh train 96×96×3 ≈ 1,4 GB) nhân với số worker vượt RAM của WSL
  (khoảng 7,3 GB) nên dữ liệu gửi sang bị cắt. Với D2 (ít hơn 2,5 lần) chưa lộ lỗi.
- Sửa: `DataLoader(..., multiprocessing_context="fork")` trên Linux – worker dùng chung bộ nhớ với tiến trình chính (copy-on-write), không chép dữ liệu.
  Thử trên máy Claude (Python 3.13, 2 worker): chạy bình thường. Chạy lại vòng chung kết D3 từ đầu.

### 06:10 14/12 – Kết quả chung kết D3: hoang1910 tăng, video tự quay ở khu mới vẫn rất thấp

- `chung_ket.py --only M16_64c,E8_64c --name d3 --tag ck3` chạy xong (khoảng 21:35 → 03:00). Kết quả đã commit (`dc4ac17`), bảng tự sinh `docs/ket_qua/chung_ket_d3.md`.
- Đúng val (float) theo seed: M16 76,7 / 77,7% (chọn seed 2); E8 70,2 / 69,4%. Val nay gồm cả video tự quay (tờ t04, khu b01) nên thấp hơn D2.
- **Test theo từng nguồn** (golden số nguyên, mỗi khung một lần nhìn):
  | Mạng | Bản | hoang1910: đúng % (rủi ro %) | Tự quay khu b02: đúng % (rủi ro %) |
  |---|---|---|---|
  | M16 | PTQ int8 | **86,5** (6,1) | **38,9** (41,0) |
  | M16 | QAT int8 | 85,6 (6,5) | 38,6 (46,9) |
  | M16 | QAT int4 | 85,3 (5,7) | 38,3 (44,4) |
  | E8 | PTQ int8 | 81,4 (9,9) | 32,4 (33,2) |
  | E8 | QAT int8 | 81,3 (8,7) | 31,4 (30,9) |
  | E8 | QAT int4 | 75,5 (14,2) | 27,6 (28,0) |
- Đọc kết quả:
  1. Thêm video tự quay **không làm hại** bộ hoang1910, còn tăng (M16 PTQ 82,7 → 86,5%).
  2. Video tự quay ở **khu mới** (bếp, ban công; tờ t05–t06) chỉ 38,9%, nhích rất ít so với 34,2% khi chưa học (mục 17:40 13/12), dù train có 3 tờ
     mỗi mệnh giá × 3 vị trí ở khu b01. **Rủi ro 41%** ở ngưỡng chọn trên val: ngưỡng không chuyển được sang khu mới. Đây là vấn đề chính hiện nay.
  3. M16 vẫn hơn E8 ở mọi cột; INT4 của M16 vẫn đạt quy tắc so với int8 (hoang −0,3 điểm, tự quay −0,3 điểm).
- Giả thuyết cần kiểm (chưa kết luận): (a) ánh sáng/màu ở bếp, ban công (ngoài trời, ngược sáng) khác khu b01 trong nhà; (b) mạng học thuộc cảnh nền
  của khu b01 thay vì tờ tiền (tờ chiếm phần nhỏ ô vuông giữa); (c) khung val tự quay lấy từ chính khu b01 nên chọn ngưỡng quá lạc quan.
- Bước tiếp: `model/danh_gia/phan_tich.py` (mới) – bảng đúng % theo (tập, nguồn, điều kiện), theo mệnh giá trên tự quay, màu/độ sáng trung bình từng điều kiện,
  ma trận nhầm lẫn tự quay val/test, và ảnh 48 khung đọc sai (không commit) để xem bằng mắt.

### 06:40 14/12 – Phân tích lỗi M16_64c_ck3_s2: mạng dựa vào CẢNH NỀN, không chỉ tờ tiền

`docs/ket_qua/phan_tich_M16_64c_ck3_s2.md` (float, mỗi khung một lần nhìn), ma trận nhầm lẫn `figures/nham_lan/nham_M16_64c_ck3_s2_single_{val,test}.png`,
và 48 khung đọc sai (ảnh của nhóm, không commit). Kết quả chính:

| Tập (tự quay) | Điều kiện | Đúng % | Đọc ra mệnh giá khác % (khung có tiền) | Khung nền đoán đúng % |
|---|---|---|---|---|
| val (tờ t04, khu b01) | ghế | 70,5 | 29,3 | 100 |
| val | tối | 86,6 | 12,4 | 100 |
| val | tường | 61,2 | 38,7 | 100 |
| test (tờ t05–t06, khu b02) | bếp | 48,5 | 45,0 | 59,0 |
| test | **ban công** | **32,9** | 53,5 | **2,7** |

1. **Màu/độ sáng trung bình không lệch nhiều** giữa các khu (R−B từ +25 đến +47 ở train, +29 và +34 ở test; độ sáng 100–178) → giả thuyết
   "lệch ánh sáng" không phải nguyên nhân chính.
2. **Cảnh nền mới làm hỏng**: ở ban công, khung KHÔNG có tiền chỉ được đoán đúng là nền 2,7% (cây xanh, đồ phơi màu). Ma trận nhầm lẫn test: cột
   **100.000 (tờ màu xanh lá)** hút khung của mọi lớp (547–838 khung mỗi lớp), nền bị đoán thành 1.000 (390 khung). Ảnh lỗi: hầu hết là ban công
   nhiều cây xanh, tờ nhỏ, nghiêng, mờ do lật nhanh. Tờ chỉ chiếm phần nhỏ ô vuông giữa nên màu cảnh nền lấn át màu tờ (học "lối tắt").
3. **Ngay cùng khu b01, tờ mới (t04) chỉ đúng 61–87%**: nhầm giữa các tờ giống màu (1.000 ↔ 2.000, 20.000 → 5.000, 50.000 → 2.000/1.000/10.000).
   Train chỉ có 3 tờ thật mỗi mệnh giá → mạng nhớ từng tờ cụ thể.
4. Hệ quả: chọn ngưỡng trên val (khu cũ) không giữ được rủi ro ở khu mới (rủi ro 41%). Ngày thi là khu hoàn toàn mới → phải giải quyết trước khi chốt mạng.

Hướng xử lý (để nhóm chọn, xem trao đổi 14/12):
- **A. Cố định cảnh đọc ("hộp đọc tiền")**: camera nhìn vào một khay/hộp có nền trơn và đèn LED cố định, người dùng đặt hoặc đưa tờ vào đúng chỗ. Cảnh nền và ánh
  sáng luôn như nhau ở mọi nơi → bỏ được nguyên nhân 2; tờ chiếm gần hết khung. Nhiều thiết bị đọc tiền cho người khiếm thị cũng dùng khe/khay.
  Cần quay lại dữ liệu trong hộp (nhanh vì cảnh cố định).
- **B. Giữ cách cầm tay, tăng đa dạng dữ liệu**: quay thêm nhiều khu (ngoài trời, cây xanh, nền màu) và nhiều tờ hơn mỗi mệnh giá; tăng cường dữ liệu dán
  nền ngẫu nhiên. Tốn công quay, kết quả ở khu lạ khó bảo đảm.
- **C. Cắt sát tờ trước khi phân loại** (dùng bộ tìm tờ L8 của chế độ 2): giảm phần cảnh nền trong ảnh vào; phải chạy thêm một mạng trên FPGA, và bộ tìm tờ
  cũng chưa học camera này.

### 06:50 14/12 – Nhóm chọn hướng C: tìm tờ → cắt sát → phân loại

- Quyết định của nhóm: **hướng C**. Chế độ 1 cũng đi qua bộ tìm tờ L8 (đã có cho chế độ 2): L8 tìm tâm và cỡ tờ trên ảnh 96×96 xám, Pi cắt ô vuông
  sát tờ từ khung gốc, bộ phân loại chỉ thấy tờ (ít cảnh nền). Trên FPGA, cùng một lõi `money_core` chạy hai mạng nối tiếp (hai bảng `layers.mem`).
- Vướng mắc: khung tự quay chưa có HỘP quanh tờ (53 nghìn khung, không gắn tay được). Cách làm: **giáo viên YOLOv8n một lớp "tờ"** học trên bộ
  công khai có hộp (monhauvd, blindtrix; không dùng hoang1910 vì là test), khởi tạo từ bản học sẵn COCO. Giáo viên chỉ dùng để gắn nhãn, không chạy trên
  thiết bị. Sau đó người soát ảnh hộp, rồi L8 và bộ phân loại học trên hộp đó.
- `model/du_lieu/tim_to_yolo.py` (mới): `--tao` (bộ YOLO một lớp, 10% ảnh gốc làm val, theo khóa ảnh gốc để bản tăng cường không lọt sang val), `--hoc`
  (YOLOv8n, CPU, imgsz 320, 30 epoch), `--gan-nhan` (hộp tin cậy cao nhất mỗi khung → `frames/hop_giao_vien.csv`; in tỉ lệ khung có tiền tìm được hộp và
  khung nền bị báo có hộp), `--xem` (ảnh soát khung val/test tự quay kèm hộp). Thử trọn trên máy Claude với monhauvd, 1 epoch: chạy đúng (số liệu thử không có ý nghĩa).

### 14:00–15:30 14/12 – Giáo viên YOLO đang học; viết sẵn bước 3.2c, 3.2d

- Laptop: `tim_to_yolo.py --tao` → bộ YOLO một lớp 11.095 ảnh train / 1.215 ảnh val (monhauvd + blindtrix); `--hoc` đang chạy (30 epoch).
- `model/du_lieu/prepare_hop.py` (mới): từ khung tự quay + hộp giáo viên (conf ≥ 0,4) tạo
  - `multi/single.npz` cho L8: cả khung 96×96 + hộp, 1 khung mỗi 2 khung; khung có tiền mà giáo viên không thấy hộp thì bỏ; khung nền giữ, không hộp.
    `prepare_multi.load()` tự gộp nguồn này (nên `finder.py train` học luôn khung tự quay).
  - `cat/single.npz` cho bộ phân loại: ô cắt sát tờ (cạnh = 1,15 × cạnh dài hộp, như ảnh cắt của các bộ công khai); khung nền → một ô ngẫu nhiên
    30–80% khung. Đặt trong thư mục con `cat/` để không tự lẫn vào "mọi nguồn" cùng `single.npz`.
- `config.DATA_VERSIONS`: thêm **D4** = D3 nhưng khung tự quay ở dạng cắt sát tờ (`cat/single`).
- `model/che_do_2/doc_mot_to.py` (mới): chấm chế độ 1 trọn chuỗi trên video tự quay theo 3 cách cùng một bộ khung: `thang` (phân loại ô vuông giữa – cách cũ),
  `chuoi` (L8 → tờ lớn nhất → cắt từ khung 256×256 → phân loại; L8 không thấy tờ → im lặng), `hop_gv` (cắt theo hộp giáo viên: trần trên khi tìm tờ
  hoàn hảo). Bảng theo điều kiện quay: đúng %, đọc ra mệnh giá khác %, khung nền đúng %, độ phủ và rủi ro ở ngưỡng T, tỉ lệ thấy tờ.
- Thử trọn chuỗi trên máy Claude bằng dữ liệu giả (ảnh monhauvd đặt tên như video tự quay, hộp giả): `prepare_hop` → `finder.py train --tag tq` (1 epoch)
  → `train.py --sources pub_monhauvd,cat/single` (1 epoch) → `doc_mot_to.py`: chạy đúng (số liệu thử không có ý nghĩa).

### 19:00 14/12 – Giáo viên YOLO xong; soát hộp; lọc hộp nhỏ

- `tim_to_yolo.py --hoc --epochs 12 --imgsz 256` (lần đầu 30 epoch ở 320 quá chậm, khoảng 13 phút/epoch, dừng và chạy lại): val của bộ công khai
  **P 0,974, R 0,974, mAP50 0,987, mAP50-95 0,837** (1.215 ảnh, 1.873 tờ).
- `--gan-nhan` (conf ≥ 0,25) trên khung tự quay: khung có tiền tìm được hộp **40.157/51.659 (77,7%)**; khung nền bị báo có hộp **1.689/2.139 (79,0%)**.
- Soát 120 khung val/test kèm hộp (`giao_vien_01–02.jpg`):
  - Tờ to, phẳng, rõ: hộp sát và đúng (phần lớn khung ở khu b01).
  - Lỗi hay gặp: (1) hộp nhỏ trên **nhãn dán tủ lạnh** ở bếp và vật nhỏ ở mép khung (giải thích tỉ lệ báo nhầm cao ở khung nền); (2) tờ mờ, gập, nghiêng mạnh
    → không có hộp; (3) vài hộp to ôm cả tay lẫn tờ khi tờ sát camera.
- `prepare_hop.py`: thêm `--canh-min 0.25` – bỏ hộp có cạnh dài < 1/4 cạnh khung (tờ thật trong khung tự quay không nhỏ như vậy) cùng với conf ≥ 0,4.
  Hộp giáo viên trên khung NỀN không dùng (khung nền luôn là "không có tờ").
- Lưu ý khi đọc kết quả D4: phần test tự quay của `cat/single` cắt theo hộp giáo viên (gần "tìm tờ hoàn hảo"); con số thật của thiết bị là cột `chuoi`
  của `doc_mot_to.py` (cắt theo L8).

### 08:50 15/12 – Quyết định: cách dùng chuẩn là tường + đèn cố định, giữ tờ yên (buổi b03)

- Trao đổi với nhóm sau kết quả hướng C: BTC có thể không chụp tại chỗ (Class 2 chấm qua báo cáo + thuyết trình hybrid; demo có thể là video quay sẵn –
  cần hỏi BTC). Nhóm chọn **cố định một bức tường và đèn** thay vì làm hộp. Claude đồng ý với điều kiện: cố định cả **khoảng cách và cách đưa tờ**
  (giữ yên 1–2 giây, xoay chậm), vì ngay ở khu b01 với tờ mới t04, cách cầm tay lật nhanh chỉ đúng 61–88% mỗi khung.
- Phạm vi được nói rõ trong báo cáo: thiết bị đọc tốt trong **điều kiện dùng chuẩn** (nền trơn, đèn riêng, tờ giữ yên); nơi lạ, cầm tay tự do là giới hạn,
  có số đo từ b01/b02 làm minh chứng.
- Chuẩn bị: `docs/huong_dan/QUAY_B03.md` (hướng dẫn quay 57 video: 9 mệnh giá × 6 tờ t01–t06 + 3 video nền); `tao_danh_sach.py` thêm 3 dòng nền b03;
  `prepare_single.py --split-file` (buổi mới dùng `split_b03.csv`, không lẫn bảng cũ). Thử `build_split` với 57 tên b03: 28 train / 10 val / 19 test.

### 20:30 19/12 – Video buổi b04 (bạn của nhóm quay) đã lên Drive

- 17/12: nhóm không tự quay buổi b03; một bạn của nhóm quay thay theo `HUONG_DAN_QUAY_TIEN_cho_ban.txt` (Claude soạn: tường + đèn cố định,
  1080p 30 khung/giây, tờ cách camera 25–30 cm, giữ yên 3 giây mỗi mặt; 9 mệnh giá × 2 tờ t07, t08 + 2 video nền; tải lên Drive của bạn, chia sẻ cho nhóm).
- 19/12: thư mục `LSI_tien_b04` có **19/20 video** (video tiền 23–32 MB, video nền 11–14 MB). **Thiếu `5000_t08_b04_ban_codinh`.**
  Nhiều tên có dấu cách thừa (`100000 _t08_...`, ` 1000_t07_...`, `2000_t08_..._codinh `) hoặc `nen_x__b04_...`.
- `xu_ly_video.py`: thêm `clean_stem` – bỏ khoảng trắng, gộp `__` thành `_` trước khi kiểm tra tên và đặt tên thư mục khung (file gốc giữ nguyên).
  Thử với 4 tên lỗi: đều về đúng quy ước.
- Chia tập buổi b04 (`tao_danh_sach.py`): t07 → train, t08 → test; `nen_x_b04_ban_trong` → train, `nen_x_b04_ban_trongtay` → test
  (thử: 10 train / 10 test). Không có val riêng của b04 (chỉ 2 tờ mỗi mệnh giá) – ngưỡng chọn trên val cũ; ghi rõ là giới hạn.

### 20:40 19/12 – Buổi b04 chỉ có một tờ 5.000

- Bạn quay không có tờ 5.000 thứ hai, nên buổi b04 chốt **19 video**.
- `tao_danh_sach.py`: thêm `NOTE_OVERRIDE` và `NOTE_MISSING`. Tờ `5000 t07` → **test**, bỏ dòng `5000 t08`.
  Lý do: giữ tập test b04 đủ 9 mệnh giá để tính được độ chính xác theo từng mệnh giá. Tờ 5.000 trong train vẫn có từ t01–t03 và dữ liệu công khai.
- Hệ quả, ghi vào phần hạn chế: phần train của b04 không có 5.000. Mô hình chỉ gặp 5.000 trong cảnh tường cố định ở tập test.
  Vì vậy kết quả 5.000 trên b04 là phép thử khó hơn 8 mệnh giá còn lại; khi so sánh phải ghi chú điều này.
- Thử chia tập: 9 train / 10 test, tập test có đủ 9 mệnh giá và nền.

### 20:50 19/12 – Trích khung và soát đầu/cuối buổi b04

- Zip tải từ Drive đổi dấu cách cuối tên thành `_` (`..._codinh_.mov`). `clean_stem` bỏ thêm `_` ở đầu và cuối tên (patch 30).
- `xu_ly_video.py --out frames_b04`: 19/19 video, **4.425 khung giữ / 4.686 khung lấy** (bỏ 5,6% vì mờ).
  Riêng `nen_x_b04_ban_trongtay` bỏ 73/199 khung vì bàn tay cử động.
- Soát đầu/cuối (2 ảnh soát, 17 video có tiền): mọi khung đầu và cuối đều có tờ, **không cần bảng cắt**.
  Một ngoại lệ: khung cuối của `10000_t07` chỉ còn mép tờ (1 khung, giữ nguyên).
- Nhận xét chất lượng (nhìn bằng mắt, chưa đo):
  - Ảnh **sáng quá**: nền trắng bị cháy sáng, màu tờ nhạt, rõ nhất ở 1.000, 2.000, 20.000.
  - Nền là mặt trắng sáng, phía dưới có mép bàn gỗ.
  - Tờ được giữ yên khoảng 1 giây đầu, sau đó xoay khá nhiều.
  - Vì sáng hơn hẳn b01/b02, nếu dùng làm cảnh chuẩn khi thi thì nên giảm phơi sáng.
  - Cần đo tỉ lệ điểm ảnh bão hòa để kiểm chứng.

### 21:00 19/12 – Đóng gói b04, đo cháy sáng, chuẩn bị D5

- `prepare_single.py ... --name single_b04 --split-file split_b04.csv`: 4.425 khung, 19 video, không có khung đổi thành nền và không bỏ khung nào.
- Đo trên 1/10 số khung (ảnh lưu 96×96):

  | Nguồn | Số khung | Độ sáng trung bình (0–255) | Điểm ảnh ≥ 250 |
  |---|---|---|---|
  | `single_b04` (bạn quay) | 4.425 | 219 | **46,7%** |
  | `single` (nhóm tự quay b01, b02) | 53.618 | 161 | 15,6% |

  Số đo khẳng định nhận xét bằng mắt: gần một nửa điểm ảnh của b04 bão hòa. Thông tin màu ở vùng sáng bị mất.
- **Lưu ý về nguồn mặc định:** `data.available_sources()` lấy mọi file `.npz` trong `data/class2_money/`, nên từ nay lượt chạy không ghi `--sources` sẽ tự gồm `single_b04`.
  Các lượt D1–D4 đã chạy không đổi, vì checkpoint và `qparams` ghi lại đúng danh sách nguồn lúc học.
  Mọi lượt mới phải ghi `--sources` rõ ràng.
- `config.DATA_VERSIONS["D5"]` = D3 + `single_b04`.
- `phan_tich.py` thêm `--nguon` và `--hau-to`, để phân tích riêng một nguồn tự quay mà không ghi đè `phan_tich_<run>.md` cũ.
  Đã thử với checkpoint nhỏ và dữ liệu giả trong máy ảo: chạy ra đủ bảng, ma trận nhầm lẫn và ảnh lỗi.

### 21:15 19/12 – Mô hình D3 chấm trên cảnh b04 (chưa học b04)

`phan_tich.py --run M16_64c_ck3_s2 --nguon single_b04 --hau-to b04` → `docs/ket_qua/phan_tich_M16_64c_ck3_s2_b04.md`.
Đo bằng mô hình float, mỗi khung một lần nhìn, chưa áp ngưỡng margin.

| Tập test | Cảnh | Số khung | Đúng % | Đọc ra mệnh giá khác % | Nền đúng % |
|---|---|---|---|---|---|
| tự quay b02 | ban công | 13.407 | 32,9 | 53,5 | 2,7 |
| tự quay b02 | bếp | 6.733 | 48,5 | 45,0 | 59,0 |
| **b04** (tờ t08 + tờ 5.000 t07) | tường cố định | 2.119 | **78,1** | 20,6 | – |
| **b04** | nền có bàn tay | 126 | **98,4** | – | 98,4 |

Theo mệnh giá trên b04, đúng %:

| 1k | 2k | 5k | 10k | 20k | 50k | 100k | 200k | 500k |
|---|---|---|---|---|---|---|---|---|
| 77,1 | 67,8 | 92,5 | 85,4 | 83,5 | 76,0 | 80,1 | 92,7 | **47,0** |

Nhận xét:
- Mô hình chưa học cảnh b04 nhưng đọc tốt hơn hẳn cảnh bếp và ban công.
  Kết quả này ủng hộ quyết định dùng **cảnh chuẩn (tường trơn + đèn cố định)**: nền trơn bớt nhiễu, mạng không bị kéo theo đồ vật phía sau.
- Ảnh cháy sáng (46,7% điểm ảnh ≥ 250) chưa làm hỏng việc đọc ở mức đo được.
- Mệnh giá 500.000 yếu nhất (47%). Cần xem ma trận nhầm lẫn để biết bị đọc nhầm thành mệnh giá nào.
- Hạn chế:
  - b04 chỉ có 1 người quay, 1 cảnh, mỗi mệnh giá 1 tờ test.
  - Chưa tính bỏ phiếu K/N và chưa dùng mô hình số nguyên. Hai việc này làm ở lượt D5 (`chung_ket.py`).

### 07:00 20/12 – Kết quả chung kết D5 (D3 + b04)

`chung_ket.py --only M16_64c,E8_64c --name d5 --tag ck5 --sources <7 nguồn D5>` chạy từ 21:16 19/12 tới khoảng 07:00 20/12.
Công thức giống hệt D3: 40 epoch, 2 seed, PTQ / QAT8 / QAT4, golden số nguyên. Bảng tự sinh: `docs/ket_qua/chung_ket_d5.md`.

So sánh trên **cùng nguồn test**, golden số nguyên. Mỗi ô ghi % khung đúng, trong ngoặc là % rủi ro ở ngưỡng T.

| Biến thể | Dữ liệu | hoang1910 | tự quay b02 | b04 (tường cố định) |
|---|---|---|---|---|
| M16 PTQ | D3 | 86,5 (6,1) | 38,9 (41,0) | 79,2* |
| M16 PTQ | D5 | 85,9 (6,7) | 36,9 (51,3) | **83,3 (4,2)** |
| M16 QAT4 | D3 | 85,3 (5,7) | 38,3 (44,4) | – |
| M16 QAT4 | D5 | 86,7 (5,4) | 36,8 (50,6) | **83,3 (3,4)** |
| E8 PTQ | D3 | 81,4 (9,9) | 32,4 (33,2) | – |
| E8 PTQ | D5 | 80,4 (9,6) | 31,9 (39,0) | 79,3 (5,3) |

\* Ô có dấu sao là mô hình **float**, chưa áp ngưỡng (`phan_tich_M16_64c_ck3_s2_b04.md`: 78,1% khung tiền, 98,4% khung nền, gộp theo số khung).
Số này không cùng cách đo với các ô khác, nên chỉ dùng làm mốc tham khảo.

Nhận xét:
- **Cột "Đúng test %" chung của hai bảng không so được với nhau**, vì D5 có thêm 2.245 khung test b04 dễ đọc. Phải so theo từng nguồn như bảng trên.
- Thêm b04 (4.425 khung, khoảng 5% dữ liệu) giúp chính cảnh b04: rủi ro một lần nhìn chỉ 3,4–4,3%, độ phủ 61–67%.
  Đây là cảnh duy nhất của dữ liệu tự quay mà rủi ro một lần nhìn xuống dưới 10%.
- hoang1910 gần như không đổi (±1 điểm).
- Tự quay b02 (bếp, ban công) giảm 2 điểm và rủi ro tăng (41 → 51%). Ngưỡng T chọn trên val mới (1,23 → 1,50) nên số này phản ánh cả việc đổi ngưỡng, không chỉ đổi mô hình.
  Dù sao b02 vẫn là cảnh không dùng khi thi (đã chốt dùng cảnh chuẩn).
- Quy tắc INT4: M16 QAT4 trên D5 đạt test 48,3% so với PTQ 48,2%, đọc sai sau bỏ phiếu 0,7% so với 0,9%. **Đạt** (giảm ≤ 1 điểm, đọc sai không tăng).
- Hạn chế: b04 chỉ có 1 người quay, 1 cảnh, mỗi mệnh giá 1 tờ test. Ngưỡng T và K/N chọn trên val cũ (b01), không có val của cảnh b04.

### 07:55 20/12 – Bỏ hẳn hướng đếm xe

- Nhóm quyết định **bỏ hẳn hướng đếm xe** (`class2_vehicle/`). Trước đây hướng này được giữ làm dự phòng (TONG_QUAN mục 8, câu 1).
  Class 1 B3c vẫn là dự phòng cuối.
- Code `class2_vehicle/` **giữ nguyên** trong repo để tham khảo, vì `class2_money/` dùng lại quy trình của nó.
- Dữ liệu xe trong WSL (`data/class2/`, khoảng 27 GB: UVH-26 17 GB, VisDrone, COCO, video) xóa khỏi máy để lấy chỗ (ổ D còn 8,6 GB, ổ C còn 17,8 GB).
- Cập nhật `README.md` gốc, `class2_vehicle/README.md`, `TONG_QUAN.md` mục 8.

### 08:50 20/12 – M16 D5 trên cảnh b04: đúng theo mệnh giá và ma trận nhầm lẫn

`phan_tich.py --run M16_64c_ck5_s2 --nguon single_b04 --hau-to b04` → `docs/ket_qua/phan_tich_M16_64c_ck5_s2_b04.md`,
`figures/nham_lan/nham_M16_64c_ck5_s2_single_b04_test.png`. Mô hình float, mỗi khung một lần nhìn, cùng cách đo với D3 (mục 21:15 19/12).

| Mệnh giá | D3 (chưa học b04) | D5 | Thay đổi |
|---|---|---|---|
| Nền | 98,4 | 97,6 | −0,8 |
| 1.000 | 77,1 | 89,9 | +12,8 |
| 2.000 | 67,8 | 70,7 | +2,9 |
| 5.000 (không có trong train b04) | 92,5 | 93,9 | +1,4 |
| 10.000 | 85,4 | 90,8 | +5,4 |
| 20.000 | 83,5 | 84,3 | +0,8 |
| 50.000 | 76,0 | 70,3 | −5,7 |
| 100.000 | 80,1 | 93,6 | +13,5 |
| 200.000 | 92,7 | 97,1 | +4,4 |
| 500.000 | 47,0 | 64,2 | +17,2 |
| Mọi khung có tiền | 78,1 | **84,0** | +5,9 |

Nhầm lẫn chính (D5, số khung test):

| Thật | Đoán nhầm thành | Số khung | Tỉ lệ trong mệnh giá |
|---|---|---|---|
| 500.000 | 20.000 | 65 / 215 | 30% |
| 2.000 | 1.000 | 64 / 239 | 27% |
| 50.000 | 10.000 | 49 / 229 | 21% |
| 20.000 | 5.000 | 31 / 249 | 12% |
| 500.000 | 5.000 | 12 / 215 | 6% |

Nhận xét:
- Lỗi dồn vào **từng cặp mệnh giá có màu gần nhau**: 500.000 với 20.000 (cùng tông xanh), 2.000 với 1.000, 50.000 với 10.000.
  Ảnh b04 cháy sáng (46,7% điểm ảnh ≥ 250) làm nhạt màu nên các cặp này càng khó tách. Đây là **giả thuyết**, chưa kiểm chứng
  (muốn kiểm chứng: quay lại vài tờ ở phơi sáng thấp hơn rồi so).
- Nguy hiểm nhất là nhầm **500.000 thành 20.000**: người dùng mất 480.000 đồng. Phải kiểm tra ngưỡng margin và bỏ phiếu có chặn được cặp này không (mục chốt mô hình).
- Khi demo, camera Pi nên **khóa phơi sáng ở mức không cháy sáng**. Trong D5 có cả ảnh đủ sáng (tự quay b01, b02, ảnh công khai), nên điều này không làm lệch dữ liệu học.
- `CLAUDE.md` gốc cập nhật: `class2_money/` là hướng chính, `class2_vehicle/` đã dừng.

### 08:55 20/12 – Chốt mô hình chế độ 1: `M16_64c_ck5_s2_w4f8`

- Nhóm chọn **M16 QAT INT4 hỗn hợp**: trọng số INT4 (−7..7) ở các tầng giữa, conv1 và fc giữ INT8; activation uint8, bộ cộng dồn int32. Dữ liệu D5.
- Lý do:
  - Đạt quy tắc INT4: test 48,3% so với PTQ 48,2%, đọc sai sau bỏ phiếu (val) 0,7% so với 0,9%.
    Mức chênh đọc sai 0,2 điểm chỉ khoảng 3 trên 1.565 video val, nằm trong dao động; nên ghi là "không kém hơn", không ghi là "an toàn hơn".
  - Trọng số 41,4 KB thay vì 71,3 KB, nên giảm rủi ro thiếu BRAM (XC7S25 có khoảng 202 KB).
- Hai phương án khác đã cân nhắc:
  - M16 INT8: đúng b04 cao hơn một chút (85,4%), nhưng ROM trọng số sát giới hạn BRAM.
  - E8 INT8: RTL đã chạy bit-exact sẵn, 49 ms/khung, nhưng đúng thấp hơn (b04 81,1%).
  E8 INT4 bị loại vì đọc sai tăng (0,7 → 0,8%).
- Việc phần cứng phát sinh:
  - Đọc trọng số 4 bit: 2 trọng số mỗi byte, tách và mở rộng dấu.
  - Hai độ rộng 8 bit và 4 bit trên cùng một lõi.
  - M16 tốn khoảng 13,6 triệu MAC so với 5,0 triệu của E8, nên ước khoảng 130 ms/khung ở 20 MHz. Cần đo lại bằng mô phỏng.
- Cách gọi khi trình bày: "lượng tử hóa hỗn hợp INT4/INT8 có quy tắc chấp nhận". Không gọi là kỹ thuật mới (đã có nhiều công trình công bố).
  Chưa kiểm chứng các đội thi trước có làm INT4 hay không.
- Thêm `model/danh_gia/kiem_tra_an_toan.py`:
  - Chấm golden số nguyên và bỏ phiếu trên tập test tự quay; mỗi video cắt thành các đoạn 5 giây, mỗi đoạn tính là một lần giơ tờ.
  - Ra tỉ lệ đọc sai kèm cận trên 95% (Wilson), theo mệnh giá, và bảng các cặp đọc sai kèm chênh lệch tiền.
  - Đã thử trên máy ảo với dữ liệu giả.

### 09:20 20/12 – Sửa lỗi cắt đoạn trong `kiem_tra_an_toan.py`

- Lần chạy đầu cho b04 chỉ 18 lần giơ tờ (2 đoạn mỗi video), trong khi mỗi video dài khoảng 20–26 giây.
- Nguyên nhân: cột `frame` là **thứ tự khung đã trích**, không phải số khung gốc của video. Mỗi khung trích cách nhau 3 khung gốc, nên một đoạn 5 giây là 50 khung, không phải 150.
  Lần chạy đầu thực chất cắt đoạn 15 giây. Đã sửa.
- Kết quả lần chạy lỗi (đoạn 15 giây) chỉ dùng tham khảo: b04 đọc sai 2/18 lần giơ tờ (11,1%, cận trên 95% là 32,8%),
  gồm 500.000 → 20.000 và 20.000 → 5.000; tự quay b02 đọc sai 62,2%. Kết luận chung vẫn giữ: **ngưỡng hiện tại (T = 1,49, K/N = 3/5) chưa đủ an toàn**,
  cần làm mục 3.3b.

### 10:10 20/12 – Kiểm tra an toàn `M16_64c_ck5_s2_w4f8` (đoạn 5 giây, đã sửa)

`kiem_tra_an_toan.py` → `docs/ket_qua/an_toan_M16_64c_ck5_s2_w4f8.md`. Chạy golden số nguyên với ngưỡng cũ T = 1,49, K/N = 3/5 (`nguong.json`). Chỉ tính tập test.

| Nguồn | Lần giơ tờ | Đọc sai % | Cận trên 95% | Đọc được % | Chưa rõ % | Đọc nhầm trên nền |
|---|---|---|---|---|---|---|
| b04 (cảnh chuẩn) | 48 | **6,2** (3 lần) | 16,8 | 89,6 | 2,1 | 0 / 3 đoạn nền |
| tự quay b02 (bếp, ban công) | 402 | 54,0 | 58,8 | 32,3 | 10,0 | 11 / 18 đoạn nền |

- Đọc sai trên b04 gồm: 500.000 → 20.000 (hai lần đọc trong cùng lần giơ tờ), 500.000 → 5.000, 20.000 → 5.000. Đúng là các cặp ma trận nhầm lẫn đã chỉ ra.
- b02: hầu hết bị đọc thành 100.000 (nền cây xanh ở ban công, xem mục 14/12).
- **Chưa đạt mục tiêu đọc sai ≤ 1%**, kể cả ở cảnh chuẩn.
- Nguyên nhân về cách chọn ngưỡng: `chon_nguong.py` chọn trên val gồm **mọi nguồn**, mà phần lớn là ảnh công khai. Ảnh công khai là ảnh rời, không thành chuỗi khung, nên ít khi đủ K phiếu và gần như không bao giờ "đọc sai".
  Kết quả là tỉ lệ đọc sai 0,7% trên val đó lạc quan hơn nhiều so với lúc chạy trên video.
- Hướng sửa (mục 3.3b): thêm `--quet` vào `kiem_tra_an_toan.py`.
  - Quét T ∈ {1,5 … 6} × K/N ∈ {3/5, 4/5, 5/5, 4/7, 5/7, 6/7, 7/7, 7/9} trên **val tự quay** (tờ t04, buổi b01, đoạn 5 giây).
  - Giữ các bộ có đọc sai ≤ 1% và không đọc nhầm trên nền; lấy bộ có đọc được cao nhất. Ghi `export_<run>/nguong_an_toan.json` (không ghi đè `nguong.json`).
  - `--nguong an_toan` chấm test bằng bộ đó.
  - Hạn chế: val tự quay là cảnh b01 (ghế, tường, tối), không phải cảnh b04, vì b04 không có val.

### 10:55 20/12 – Quét ngưỡng an toàn trên val tự quay, chấm lại test

`kiem_tra_an_toan.py --quet` → `docs/ket_qua/quet_nguong_M16_64c_ck5_s2_w4f8.md`, `export_M16_64c_ck5_s2_w4f8/nguong_an_toan.json`.
- Val tự quay: 153 lần giơ tờ (tờ t04, buổi b01). Chọn **T = 2, K/N = 4/7**: đọc sai 0,7% (1 lần), đọc được 64,7%, chưa rõ 34,0%, không đọc nhầm trên nền.
- Đánh đổi thấy rõ trên val: muốn đọc sai bằng 0 cần T ≥ 2,5 (5/5) hoặc T ≥ 3, khi đó đọc được giảm xuống 54% (T = 3, 3/5) rồi 10% (T = 6, 7/7).

Chấm test bằng ngưỡng mới (`--nguong an_toan` → `docs/ket_qua/an_toan_M16_64c_ck5_s2_w4f8_an_toan.md`):

| Nguồn | Ngưỡng | Lần giơ tờ | Đọc sai % | Cận trên 95% | Đọc được % | Chưa rõ % |
|---|---|---|---|---|---|---|
| b04 | cũ T = 1,49, 3/5 | 48 | 6,2 | 16,8 | 89,6 | 2,1 |
| b04 | **mới T = 2, 4/7** | 48 | **4,2** (2 lần) | 14,0 | 89,6 | 4,2 |
| tự quay b02 | cũ | 402 | 54,0 | 58,8 | 32,3 | 10,0 |
| tự quay b02 | mới | 402 | 43,0 | 47,9 | 32,6 | 19,2 |

Phân tích:
- Hai lần đọc sai còn lại trên b04 (500.000 → 20.000, 20.000 → 5.000) có margin cao, nên mạng **tin chắc mà vẫn sai**.
  Siết thêm ngưỡng chỉ làm giảm đọc được, không sửa được nguồn gốc là các cặp màu gần nhau trên ảnh cháy sáng.
- **Ngưỡng chọn trên cảnh b01 không chuyển sang cảnh b04 được.** b04 không có tập val riêng (mỗi mệnh giá chỉ 2 tờ). Không được chọn ngưỡng trên test b04, vì làm vậy kết quả sẽ lạc quan giả.
- **Cỡ mẫu chưa đủ để kiểm chứng mục tiêu 1%.** Dù 0 lần đọc sai, cận trên 95% (Wilson) vẫn là 7,4% với 48 lần giơ tờ, 1,9% với 200 lần, 1,3% với 300 lần. Cần khoảng **370 lần giơ tờ** mới đưa được cận trên xuống 1%.
  Ở đoạn 5 giây, con số đó tương đương khoảng 31 phút video test trong cảnh chuẩn.
- Kết luận: muốn chốt ngưỡng và chứng minh an toàn cho cảnh chuẩn cần **dữ liệu cảnh chuẩn có val riêng và đủ dài**. Hướng đề xuất: nhóm tự quay buổi b05 bằng 6 tờ mỗi mệnh giá của mình (t01–t06), ở tường + đèn cố định, **khóa phơi sáng thấp hơn b04**.

### 11:10 20/12 – Không quay thêm; thêm ngưỡng theo mệnh giá

- Nhóm quyết định **không quay buổi b05**. Hệ quả ghi vào phần hạn chế: cảnh chuẩn không có tập val riêng, và test cảnh chuẩn chỉ có 48 lần giơ tờ.
  Vì vậy báo cáo phải ghi đọc sai kèm cận trên 95%, không được khẳng định "≤ 1%".
- Thêm **ngưỡng riêng cho từng mệnh giá đọc ra**:
  - `bo_phieu.py`: T có thể là dict `{lớp: ngưỡng}`; lớp không có trong dict dùng ngưỡng chung (khóa 0). Pi (`money_reader.py --nguong-file`) đọc được khóa `T_lop`.
  - `kiem_tra_an_toan.py --theo-lop`:
    - Trên **val của mọi nguồn D5**, chấm từng khung (khoảng 13.800 khung, nhiều hơn nhiều so với 153 lần giơ tờ của val tự quay).
    - Với mỗi lớp c, chọn T_c nhỏ nhất (không thấp hơn ngưỡng chung T = 2) sao cho trong các khung "chắc" đoán ra c, tỉ lệ sai ≤ 2%, và còn ít nhất 20 khung.
    - K/N giữ 4/7. Ghi `export_<run>/nguong_theo_lop.json`.
  - Lý do: lỗi còn lại dồn vào vài lớp nhận nhầm (20.000 và 5.000 nhận nhầm 500.000). Một ngưỡng chung muốn chặn được các lỗi này thì phải rất cao, làm mọi mệnh giá khác khó đọc theo.
  - Mục tiêu 2% cho từng khung là **tham số thiết kế, chọn trước** (sau bỏ phiếu 4/7, tỉ lệ đọc sai sẽ thấp hơn nhiều). Không chỉnh tham số này theo kết quả test.
  - Đã thử trên máy ảo với mô hình nhỏ và dữ liệu giả: chạy đúng, ngưỡng dict hoạt động trong `mo_phong`.

### 12:20 20/12 – Ngưỡng theo mệnh giá: kết quả và chốt bộ ngưỡng

`kiem_tra_an_toan.py --theo-lop` → `docs/ket_qua/nguong_theo_lop_M16_64c_ck5_s2_w4f8.md`, `export_M16_64c_ck5_s2_w4f8/nguong_theo_lop.json`.

Ngưỡng chọn trên val (mọi nguồn D5, từng khung, mục tiêu sai ≤ 2% trong số khung chắc). Mệnh giá không ghi trong bảng giữ T = 2:

| Mệnh giá đọc ra | Sai % ở T = 2 | T riêng | Sai % ở T riêng |
|---|---|---|---|
| 1.000 | 3,0 | 2,75 | 1,1 |
| 5.000 | 5,3 | 3,25 | 1,1 |
| 10.000 | 2,7 | 2,5 | 1,7 |

**So sánh ba bộ ngưỡng trên cùng test** (golden số nguyên, đoạn 5 giây, K/N chung):

| Bộ ngưỡng | Chọn trên | b04: lần giơ tờ | b04: đọc sai % (cận trên 95%) | b04: đọc được % | b04: chưa rõ % | b02: đọc sai % | b02: đọc được % |
|---|---|---|---|---|---|---|---|
| Cũ: T = 1,49, 3/5 | val mọi nguồn, theo video | 48 | 6,2 (16,8) | 89,6 | 2,1 | 54,0 | 32,3 |
| An toàn chung: T = 2, 4/7 | val tự quay b01, đoạn 5 s | 48 | 4,2 (14,0) | 89,6 | 4,2 | 43,0 | 32,6 |
| **Theo mệnh giá: T = 2 (1k 2,75; 5k 3,25; 10k 2,5), 4/7** | val mọi nguồn, từng khung | 48 | **2,1 (10,9)** | 87,5 | 8,3 | 41,8 | 30,3 |

- **Chốt bộ "theo mệnh giá".** Đọc sai trên cảnh chuẩn giảm từ 6,2% xuống 2,1% (3 lần còn 1 lần), đọc được chỉ giảm 2 điểm.
  Pi mặc định dùng bộ này: `money_reader.py --run M16_64c_ck5_s2_w4f8 --nguong-file nguong_theo_lop.json`.
- Hai lỗi 20.000 → 5.000 và 500.000 → 5.000 đã bị chặn, nhờ ngưỡng riêng của 5.000 (3,25).
- Lỗi còn lại: **500.000 → 20.000** (−480.000 đồng). Ngưỡng của 20.000 giữ ở 2, vì trên val, các khung "chắc" đọc ra 20.000 chỉ sai 1,7%: tập val không có kiểu nhầm này.
  Kiểu nhầm này có lẽ gắn với ảnh cháy sáng của b04. **Không nâng tay ngưỡng của 20.000 theo kết quả test**, vì làm vậy là chọn ngưỡng trên test và số liệu sẽ lạc quan giả. Ghi vào phần hạn chế.
- Cỡ mẫu: 1/48 lần giơ tờ, cận trên 95% là 10,9%. **Chưa chứng minh được mục tiêu ≤ 1%** (cần khoảng 370 lần thử).
- b02 (bếp, ban công) vẫn đọc sai khoảng 42%, chủ yếu bị đọc thành 100.000. Cảnh này nằm ngoài điều kiện dùng đã chốt.
  Báo cáo phải ghi rõ **điều kiện dùng: tường trơn, đèn cố định, camera cố định**.

### 12:40 20/12 – Export mô hình chốt; RTL chạy M16 INT4 khớp từng bit

- `export.py --run M16_64c_ck5_s2_w4f8 --n 20` → `model/exports/export_M16_64c_ck5_s2_w4f8/` (đã commit `00bbbb5`).
  - Bảng tầng: conv1 INT8 (3→16, 64×64), conv2–conv4 INT4 (16→32→64→64), fc INT8 (1024→10).
  - `all_w.mem` có 70.596 từ 8 bit; trọng số INT4 được **mở rộng dấu thành 8 bit**, nên ROM chưa tiết kiệm được gì.
  - Có thêm 3 file ngưỡng: `nguong.json`, `nguong_an_toan.json`, `nguong_theo_lop.json`.
- **`money_core` hiện tại (WBITS = 8) chạy đúng M16 INT4 mà không cần sửa RTL:** `tb_money_core` cho 2/2 ảnh khớp golden ở cả 5 tầng và 10 logit.
  - **2.584.201 chu kỳ/ảnh = 129 ms ở 20 MHz**, khoảng 7,7 khung/giây (ước lúc trước là 130 ms). E8 là 985.027 chu kỳ.
  - Mô phỏng iverilog mất khoảng 5 phút mỗi ảnh. Muốn chạy đủ 20 ảnh nên dùng Verilator.
- Ước lượng ROM trọng số (từ bảng tầng):

  | Cách lưu | Số bit | RAMB36 (32 Kb dữ liệu) |
  |---|---|---|
  | Hiện tại: mọi trọng số 8 bit | 70.596 × 8 = 564.768 | khoảng 18 |
  | INT4 đóng gói 4 bit (conv1, fc vẫn 8 bit) | 432×8 + 59.904×4 + 10.260×8 = 325.152 | **khoảng 10** |

  Cộng bộ đệm khoảng 24 RAMB36 (ước ở H3 với E8), bản 8 bit chiếm khoảng 42/45 RAMB36, quá sát; bản đóng gói khoảng 34/45.
  Vì vậy **phải đóng gói INT4 trong ROM** (việc H6, kéo lên làm sớm).
  Ý tưởng: RAMB36 có sẵn độ rộng 36 bit = đúng 9 trọng số × 4 bit. Tầng INT4 đọc 1 từ 36 bit mỗi lần; tầng INT8 đọc 2 từ liền nhau (72 bit).

### 13:30 20/12 – ROM trọng số INT4 đóng gói: 20/20 ảnh khớp từng bit, 33/45 RAMB36

**Thiết kế**
- `export.py` xuất thêm `weights/all_w36.mem`. Mỗi dòng 36 bit, đúng độ rộng một cổng RAMB36 của Spartan-7.
  - Tầng int4: 1 dòng = 1 từ 9 trọng số, trọng số j ở bit 4j..4j+3.
  - Tầng int8: 1 từ = 2 dòng liền nhau (dòng chẵn bit 35..0, dòng lẻ bit 71..36).
  - M16 w4f8: 9.032 dòng = 325.152 bit, so với 564.768 bit nếu lưu mọi trọng số 8 bit (giảm 42%).
  - Đã đối chiếu từng trọng số của `all_w36.mem` với `all_w.mem`: khớp hết.
- `money_core.v`: cổng ROM đổi thành 2 cổng × 36 bit (`w_addr_a/b`, `w_q_a/b`).
  - Đổi địa chỉ từ → dòng vật lý: `dòng = pbase + (int8 ? 2·lệch : lệch)`. `pbase` cộng dồn khi chuyển tầng bằng phép trừ và dịch, **không cần bộ nhân** (giữ nguyên 73 DSP).
  - Khối giải nén mở rộng dấu int4 thành 8 bit, nên `conv_engine`, `fc_engine` và `mac9` **không phải sửa**. Độ trễ ROM vẫn 1 chu kỳ.
- `rtl/wrom36.v`: ROM 2 cổng, nạp `all_w36.mem` bằng `$readmemh`.

**Kiểm chứng**
- Verilator lint sạch (`money_core`, `wrom36`).
- `tb_money_core` dùng ROM đóng gói: **20/20 ảnh kiểm thử khớp golden** (5 tầng, 10 logit, lớp, margin); 2.584.200 chu kỳ/ảnh = 129 ms ở 20 MHz.
- Mô phỏng bằng Verilator 5 (`--binary`): 20 ảnh mất khoảng 29 giây (iverilog khoảng 5 phút mỗi ảnh). `tb/chay_tb.sh` tự dùng Verilator 5 nếu có; mặc định chạy mô hình chốt.

**Ước lượng tài nguyên (yosys 0.33, chưa phải Vivado)**

| | money_core | wrom36 | Tổng | XC7S25 |
|---|---|---|---|---|
| DSP48E1 | 73 | 0 | 73 | 80 (91%) |
| LUT | khoảng 3.050 | khoảng 220 | khoảng 3.270 | 14.600 (22%) |
| FF | 2.167 | 8 | khoảng 2.180 | 29.200 (7%) |
| RAMB36E1 | 24 | 9 | **33** | 45 (73%) |

- Nếu không đóng gói, ROM 8 bit tốn khoảng 18 RAMB36, tổng khoảng 42/45. Đóng gói **tiết kiệm khoảng 9 RAMB36**. Đây là lợi ích phần cứng đo được của việc chọn INT4.
- Còn lại cho H4 (khối SPI, ROM bias, ROM bảng tầng, `money_top`, file `.xdc`, tổng hợp Vivado): khoảng 12 RAMB36, khoảng 11.000 LUT, 7 DSP.

### 15:00 20/12 – H4 phần RTL: `spi_slave`, `money_top`, file chân `.xdc`; 20/20 ảnh qua SPI khớp golden

**Khối mới**
- `rtl/spi_slave.v`: SPI chế độ 0 theo đúng giao thức `pi/spi_link.py`.
  - Lệnh RUN 0x10: Pi gửi ảnh theo hàng (R, G, B xen kẽ); khối này đổi sang thứ tự (kênh, hàng, cột) của bộ đệm (địa chỉ = kênh·4096 + điểm), rồi phát `start` sau byte cuối.
  - Các lệnh khác: STATUS 0x02, RESULT 0x03 (lớp, margin, số chu kỳ), LOGITS 0x04.
  - Lấy mẫu SCLK bằng clk 20 MHz qua 2 flip-flop đồng bộ. MISO đổi bit ngay sau khi dò được cạnh lên, nên **SCLK ≤ 4 MHz** (còn khoảng 100 ns dư). `spi_link.py` và `money_reader.py` mặc định đổi sang 4 MHz.
- `rtl/rom_sync.v`: ROM 1 cổng, dùng cho bias và bảng tầng.
- `rtl/money_top.v`: ghép `spi_slave`, `money_core`, `wrom36`, 2 ROM, thanh ghi 10 logit, bộ đếm chu kỳ, reset khi bật nguồn (16 chu kỳ). MISO thả nổi khi CE0 không chọn. LED D5 sáng khi đang tính, D6 sáng khi có kết quả.
- `rtl/rom/`: bản sao `all_w36.mem`, `all_b.mem`, `layers.mem` của mô hình chốt. `export.py --rtl` chép lại khi đổi mô hình.
- `vivado/constraints/money_top.xdc`: B13 (clk 20 MHz), A6/A7/A8/D9 (SPI0), R3/R2 (LED).
  - Cổng SPI để false path, vì đã có mạch đồng bộ.
  - **IOSTANDARD LVCMOS33 và CFGBVS là giả định**, cần đối chiếu với `Zero7.xdc` của BTC trước khi nạp board.
- `vivado/scripts/synth_xc7s25.tcl`: thêm đối số thứ 4 `impl`, để chạy tiếp opt, place, route, báo cáo sau route (utilization, timing, power, DRC) và tạo bitstream.

**Kiểm chứng**
- Lint sạch cả `money_top`.
- `tb/tb_money_top.v` giả lập Pi làm SPI master 4 MHz: gửi RUN với 12.288 byte, hỏi STATUS, đọc RESULT và LOGITS.
  **20/20 ảnh khớp golden** (lớp, margin, 10 logit). FPGA báo 2.584.200 chu kỳ. Mô phỏng Verilator mất khoảng 4 giây cho 3 ảnh.
  `tb/chay_tb.sh` đã gồm bài này.
- Yosys ước lượng cả `money_top`: **73 DSP48, khoảng 3.670 LUT, khoảng 2.890 FF, 33 RAMB36**, vừa XC7S25. Số chính thức phải lấy từ Vivado.
- Thời gian một lần đọc ước tính: gửi ảnh khoảng 25 ms (12.289 byte ở 4 MHz) + tính 129 ms + đọc kết quả dưới 1 ms, tổng **khoảng 155 ms/khung, khoảng 6,5 khung/giây**.

### 17:30 21/12 – Vivado lần 1: tổng hợp xong, place lỗi vượt LUTRAM; sửa bộ đệm và ROM

Lượt chạy tối 20/12 (`D:\LSI2027\money_h4`, Vivado 2025.2): `synth_design` và `opt_design` xong, **`place_design` dừng ở DRC UTLZ-1**.
Thiết kế cần 13.056 ô LUTRAM (RAMD64E), XC7S25 chỉ có 5.000.

Bảng utilization sau tổng hợp (`reports/money_top_utilization_hier.rpt`):

| Khối | LUT tổng | LUTRAM | FF | RAMB36 | DSP |
|---|---|---|---|---|---|
| money_top | 21.309 | 13.056 | 2.666 | 26 | 72 |
| ↳ money_core (riêng phần điều khiển + bộ đệm) | 12.432 | **12.288** | 240 | 8 | 0 |
| ↳ conv_engine | 7.341 | 768 | 1.535 | 0 | 72 |
| ↳ wrom36 | 72 | 0 | 0 | **18** | 0 |

Nguyên nhân và cách sửa:
1. **Bộ đệm `buf_a` thành LUTRAM.** `buf_a` được ghi từ 2 nhánh `if / else if` với 2 địa chỉ khác nhau (ảnh từ SPI và kết quả conv). Vivado coi đó là RAM 2 cổng ghi nên không đặt được vào BRAM.
   Yosys không gặp lỗi này, nên lần ước lượng trước không phát hiện ra.
   Sửa: gộp thành **một cổng ghi** (`wa_en`, `wa_addr`, `wa_data` chọn trước bằng mux). Mỗi bộ đệm một `always` riêng và gắn `(* ram_style = "block" *)`.
2. **ROM trọng số 18 RAMB36 thay vì 9.** Mảng 9.216 dòng được Vivado làm tròn độ sâu lên 16.384 dòng.
   Sửa: `wrom36.v` **chia 9 bank × 1.024 dòng** (mỗi bank đúng 1 RAMB36 ở chế độ 1K×36 hai cổng), mỗi bank nạp từ file riêng `all_w36_b<k>.mem`.
   `export.py` ghi các file này, `--rtl` chép chúng sang `rtl/rom/`. Đổi lại cần thêm bộ chọn 9:1 ở đầu ra (yosys ước khoảng 1.280 LUT).
- `conv_engine` (RAM trọng số của các làn, 768 LUTRAM) giữ nguyên: cần 8 cổng đọc cùng lúc, còn 768 ô LUTRAM thì vừa giới hạn.
- Kiểm chứng lại: lint sạch; `tb_money_core` 20/20 ảnh và `tb_money_top` 20/20 ảnh qua SPI khớp golden; yosys: `wrom36` = 9 RAMB36.
- Bài học: **số ước lượng của yosys không thay được Vivado.** Lần ước trước (33 RAMB36, 0 LUTRAM) sai vì yosys suy luận bộ nhớ khác Vivado.

### 17:30 21/12 – Vivado lần 2: place & route xong, đạt timing, có bitstream (H4 xong)

Chạy lại sau patch 45 (Vivado 2025.2, `D:\LSI2027\money_h4`): tổng hợp, opt, place, phys_opt, route, `write_bitstream` đều xong.
Kết thúc với 0 Critical Warning, 0 Error. Báo cáo chép vào `class2_money/reports/vivado_money_top/`.

| Tài nguyên (sau route) | Dùng | XC7S25 | Tỉ lệ | Ước lượng yosys 20/12 |
|---|---|---|---|---|
| LUT | 3.950 | 14.600 | 27,1% | khoảng 3.670 |
| LUT làm bộ nhớ | **0** | 5.000 | 0% | 0 (lần 1 của Vivado: 13.056) |
| FF | 2.288 | 29.200 | 7,8% | khoảng 2.890 |
| RAMB36 | **33** | 45 | 73,3% | 33 |
| DSP48E1 | 72 | 80 | 90,0% | 73 |
| IOB | 7 | 150 | 4,7% | |

Chia theo khối: `money_core` 3.386 LUT / 24 RAMB36 / 72 DSP, trong đó `conv_engine` 2.735 LUT, 8 RAMB36 và 72 DSP (8 làn × 9); `spi_slave` khoảng 400 LUT; `wrom36` 9 RAMB36.

- **Timing ở 20 MHz đạt:** WNS +28,946 ns, WHS +0,085 ns, 0 điểm cuối vi phạm.
  - Đường dài nhất là **mạng reset** từ bộ reset khi bật nguồn tới chân RSTP của DSP: 20,6 ns, gần như toàn bộ là dây nối (fanout lớn).
  - Theo slack, thiết kế chạy được tới khoảng 47 MHz. Nếu muốn tăng clock, việc đầu tiên là nhân bản hoặc pipeline mạng reset.
- **Công suất (ước lượng, không có file hoạt động chuyển mạch):** 0,108 W, gồm động 0,045 W và tĩnh 0,063 W. Nhiệt độ mối nối 25,4 °C.
- **DRC sau route:** 0 lỗi. Có 72 cảnh báo DPIP-1 "Input pipelining": đầu vào B của DSP chưa có thanh ghi. Đây là gợi ý hiệu năng, không phải lỗi, và không cần sửa ở 20 MHz.
- **Bitstream** `vivado/build/money_top.bit` đã tạo (nén). **Chưa nạp board:** phải đối chiếu IOSTANDARD và CFGBVS với `Zero7.xdc` và kiểm tra jumper JP9/JP11 trước.
- So sánh với tổng ước lượng ban đầu: còn trống 12 RAMB36, khoảng 10.600 LUT, 8 DSP. Phần dư này đủ cho L8 (chế độ 2) dùng chung lõi, hoặc cho bộ đệm ảnh lớn hơn.

### 18:00 21/12 – Chuẩn bị chạy trên board (H5): đối chiếu chân, script kiểm tra trên Pi

Nhóm đã có board ZERO7. Máy chưa có file `Zero7.xdc` mẫu, nên Claude đối chiếu bằng hai tài liệu của BTC có trong `D:\LSI2027\docs\`:
`Initialize_20260618_EN.pdf` và `ZERO7FPGA_Connection-table_261109_001.pdf`.

- Trang 31 của `Initialize` (ảnh xem trước của `Zero7.xdc`) ghi "Clock (20MHz, 3.3V) … PACKAGE_PIN B13". Clock nằm ở bank 15, nên **bank 15 dùng 3,3 V**, và **LVCMOS33 đúng** cho clock, SPI (A6, A7, A8, D9) và các chân GPIO dùng chung với Pi.
- Bảng chân: chân **CFGBVS (H5) nối VCC3V3**, vậy `CFGBVS VCCO` và `CONFIG_VOLTAGE 3.3` là đúng.
- JP9 và JP11 (CUT) chỉ nối A6 và A8 sang chân QSPI flash (H15, F5/K12). Đường từ A6, A7, A8, D9 tới header J6 của Pi vẫn nối thẳng, nên **SPI dùng được mà không phải hàn jumper**.
- **Bank 34** (LED riêng D5/D6 ở R3/R2) không ghi điện áp trong tài liệu. Để tránh đặt sai chuẩn I/O, **LED chuyển sang D3 xanh dương (A10) và D9 xanh lá (B10)** ở bank 15.
  Hai chân này dùng chung với GPIO6 và GPIO13 của Pi; Pi phải để hai chân đó ở chế độ vào (mặc định đã vậy).
  Vì đổi chân nên phải chạy lại Vivado.
- Nạp bitstream: dùng cáp **JTAG-H53** nối chân JTAG của ZERO7 với PC; Hardware Manager đặt JTAG clock 3 MHz (Initialize trang 42–49).
- Thêm `pi/kiem_tra_fpga.py`, chạy trên Pi:
  - Bước 1: đọc STATUS 5 lần (phải ra 0x0 hoặc 0x1).
  - Bước 2 (`--n 20`): gửi 20 ảnh kiểm thử, so lớp, margin và 10 logit với golden, đo thời gian một ảnh.
  - Đã thử phần đọc file trên máy ảo (không có spidev).
- Lưu ý driver: `spidev.writebytes2` cắt dữ liệu theo `bufsiz`, mặc định 4096 byte. Một ảnh 12.289 byte sẽ thành 4 giao dịch, CE0 nhả giữa các giao dịch, và `spi_slave` sẽ bắt đầu lại từ đầu.
  Vì vậy **bắt buộc thêm `spidev.bufsiz=65536`** vào `/boot/firmware/cmdline.txt`.

### 22:00 21/12 – Hướng dẫn toàn bộ dự án trong một file

- Thêm `documentation/00_HUONG_DAN_TOAN_BO.md`: điểm vào duy nhất, cập nhật tới mục 5.4a. Nội dung 21 mục:
  bài toán, hệ thống, dữ liệu, tiền xử lý, sàng lọc kiến trúc, huấn luyện, lượng tử hóa, an toàn, kết quả, các hướng đã bỏ, RTL, kiểm chứng, Vivado, Pi, chạy lại A–Z, cấu trúc repo, hạn chế, việc tiếp theo, câu hỏi giám khảo, thuật ngữ.
  Có 7 sơ đồ mermaid, 10 hình và hơn 60 bảng; mọi số ghi rõ nguồn.
- Thêm `model/ve_hinh/ve_bieu_do_huong_dan.py`, vẽ 5 hình `figures/so_do/hd_*.png`:
  - theo mệnh giá trên b04, D3 so với D5;
  - ba bộ ngưỡng;
  - tài nguyên Vivado;
  - chu kỳ và MAC theo tầng;
  - theo nguồn, D3 so với D5.
  Số trong hình chép từ các bảng tự sinh, mỗi hàm ghi tên file nguồn.
- `README.md` và `documentation/README.md` trỏ tới file mới. Ghi chú: các chương 01–14 viết lúc mạng còn là `M8`, mạng chốt là `M16`.


## 23/12/2026

### 15:30 23/12 – Gộp vào `main`, gỡ `class2_vehicle/`, lộ trình báo cáo thầy 25/12

- Quyết định của nhóm: từ nay làm thẳng trên nhánh `main`; gỡ hẳn thư mục `class2_vehicle/` cho gọn (hướng đếm xe đã dừng 20/12).
- Nhánh `class2-money` được merge vào `main` (giữ nguyên file của Thịnh: `docs/tong-quan-the-le-LSI-2027.md`,
  `money classification/HUONG_DAN_QUAY_TIEN_cho_ban.txt`, sửa ở `class1_level2/documentation/02_DATA_PREPROCESSING.md`).
- Gỡ `class2_vehicle/` bằng một commit thường (không viết lại lịch sử; lịch sử git vẫn còn thư mục này).
  Trước khi gỡ đã kiểm tra: code `class2_money/` không import gì từ `class2_vehicle/`, chỉ có chú thích "dựa trên ...".
- Sửa tham chiếu:
  - Lệnh trích khung cũ `../class2_vehicle/model/extract_frames.py` trong 6 tài liệu đổi thành `model/du_lieu/xu_ly_video.py` (lệnh đang dùng thật).
  - Phần cài Raspberry Pi và mẹo terminal chép sang `docs/huong_dan/HUONG_DAN_MAY_BAN.md` (trước đây trỏ sang tài liệu xe).
  - Script Vivado mặc định `class2_money/rtl`; `.gitignore`, `requirements.txt`, `docs/SETUP.md`, `class1_level2/README.md`,
    README gốc, `CLAUDE.md`, `00_HUONG_DAN_TOAN_BO.md` (mục 10.3, 16, 18).
  - Các tài liệu thiết kế viết trước 23/12 còn nhắc `class2_vehicle/` hay `F8` để ghi nguồn gốc; có ghi chú ở `class2_money/README.md`.
- Thêm `docs/huong_dan/LO_TRINH_BAO_CAO_THAY_2512.md`: lộ trình 23/12 → chiều 25/12 (mục 0–6), danh sách đọc theo mục của file 00 và theo
  từng hàm trong code Python/Verilog, câu tự kiểm tra, dàn ý 12 slide kèm hình, câu hỏi thầy có thể hỏi, những điều không nói quá.

### 16:30 23/12 – Sắp lại cấu trúc repo cho gọn

- Lý do: nhiều thư mục dồn quá nhiều file (`model/` 50 mục lẫn code và kết quả, `model/figures/` 103 hình, `docs/` 29 file, 19 thư mục `export_*` của Class 1). Nhóm đồng ý làm hết (tài liệu, hình, code, Class 1).
- Di chuyển bằng `git mv` (giữ lịch sử từng file), không xóa file nào:

  | Cũ | Mới |
  |---|---|
  | `docs/*.md` (29 file) | `docs/thiet_ke/` (7), `docs/huong_dan/` (3 + hướng dẫn quay của Thịnh), `docs/quan_ly/` (3), `docs/ket_qua/` (16 bảng tự sinh) |
  | `model/figures/` (103 hình) | `figures/so_do/` (12), `figures/huan_luyen/` (60), `figures/rui_ro/` (27), `figures/nham_lan/` (4) |
  | `model/*.py` (35 file) | `model/chung/` (9), `model/du_lieu/` (12), `model/huan_luyen/` (3), `model/luong_tu/` (2), `model/danh_gia/` (4), `model/ve_hinh/` (2), `model/che_do_2/` (3) |
  | `model/export_M16_64c_ck5_s2_w4f8/` | `model/exports/export_M16_64c_ck5_s2_w4f8/` |
  | `model/*.json`, `cat_dau_cuoi.csv`, `model/logs/` | `model/ket_qua/` |
  | `money classification/HUONG_DAN_QUAY_TIEN_cho_ban.txt` (gốc repo) | `class2_money/docs/huong_dan/` |
  | `class1_level2/model/export*/` (19 thư mục) | `class1_level2/model/exports/` |

- Code: thêm `model/duong_dan.py`; mỗi script mở đầu bằng 2 dòng thêm thư mục con vào `sys.path`, nên `import config`, `import data`, … giữ nguyên.
  `config.py` (nay ở `model/chung/`): `CLASS_ROOT = parents[2]`, thêm `MODEL_DIR`, `EXPORT_ROOT`, `KQ_DIR`, `FIG_TRAIN`, `FIG_RISK`, `FIG_CONF`, `DOC_KQ`;
  các script ghi hình/bảng/json lấy đường dẫn từ đây. `pi/`, `tb/gen_vectors.py` trỏ `sys.path` vào `model/chung/`; `pi/kiem_tra_fpga.py` đọc `model/exports/`.
  Class 1: `config.EXPORT_ROOT = model/exports`.
- Sửa toàn bộ đường dẫn trong tài liệu, docstring, testbench (71 link markdown tính lại theo vị trí mới, 120 file thay chuỗi đường dẫn).
  Kiểm tra: 0 link markdown hỏng (trước cũng 0).
- `.gitignore`: chỉ commit `model/exports/export_M16_64c_ck5_s2_w4f8/`, các export thử khác tự bị bỏ qua.
- Thêm `model/README.md` (bảng thư mục con), `figures/README.md`, `docs/README.md`; cập nhật `README.md`, `CLAUDE.md`, file 00 mục 16.
- Sửa lỗi có sẵn trong `pi/money_reader.py`: khi dùng ngưỡng theo mệnh giá (`nguong_theo_lop.json`, mặc định từ 20/12), dòng in ngưỡng lúc khởi động
  định dạng một dict bằng `:.2f` nên chương trình **dừng ngay khi bật**. Đã sửa; chạy thử `--backend golden` trên 496 ảnh giả: chạy hết, không lỗi.
- Kiểm tra sau khi sắp lại:
  - Mọi script `model/*/*.py --help` chạy được.
  - Chuỗi dữ liệu giả: `make_synthetic` → `train` (2 epoch) → `quantize` (golden khớp PyTorch từng bit) → `golden_int` → `export` → `chon_nguong` → `evaluate --int`; hình và file ra đúng thư mục mới. Các file sinh ra khi thử đã dọn, `results.md` giữ nguyên số liệu cũ.
  - `bash tb/chay_tb.sh`: kết quả ở mục kế tiếp.
  - `bash tb/chay_tb.sh` sau khi sắp lại (vector sinh bằng `model/chung/golden_int.py`, ROM đọc từ `model/exports/export_M16_64c_ck5_s2_w4f8/`):
    toàn bộ PASS, `money_core` 20/20 ảnh khớp golden (2.584.200 chu kỳ/ảnh), `money_top` 20/20 ảnh qua SPI khớp golden. Giống hệt kết quả chạy trên `main` trước khi sắp lại.

## 25/12/2026

### 09:45 25/12 – Slide báo cáo tiến độ cho thầy

- Thêm `docs/bao_cao/BaoCao_TienDo_25-12-2026.pptx` (sửa được bằng WPS/PowerPoint) và bản `.pdf`, 30 slide, **nền trắng** để photo đen trắng:
  - **A. Đã làm (lần báo cáo trước):** Class 1 – bảng dữ liệu, bảng tầng của B3c (tham số, MAC), bảng 2 bước huấn luyện + đường học, so sánh 5 mô hình, sơ đồ kiểu số khi lượng tử hóa (PTQ float32 → int8, conv1 int16) + ví dụ requant, bảng lượng tử từng tầng (f_in, fw, f_out, shift) + bảng kiểm tra (87,67 % → 87,60 %, khớp từng bit), ma trận nhầm lẫn, kiểm chứng và file xuất cho RTL.
  - **B. Mới làm (10/12 → 23/12):** dòng thời gian, bài toán, hệ thống, dữ liệu D1–D5, bảng buổi quay b01/b02/b04 (chia theo tờ, tên file), 12 kiến trúc, bảng tầng M16 (tham số, MAC, bit, shift), INT4/INT8 (QAT, quy tắc chấp nhận), kết quả, lớp và margin (bảng logit ví dụ, e^margin), bỏ phiếu 4/7 (cửa sổ trượt), chọn T và K/N (bảng quét, 3 lần chọn ngưỡng), kết quả an toàn, RTL, thời gian từng tầng (5,3 MAC/chu kỳ, vì đọc cửa sổ tuần tự), Vivado, các hướng đã dừng.
  - **C.** Hạn chế và kế hoạch đến 31/01/2027.
- Theo góp ý: bỏ hết dấu chấm phẩy, bỏ chi tiết thừa (ví dụ câu "không kém hơn / an toàn hơn", cột "Đúng test" gộp, lệnh SPI).
- Số liệu lấy từ tài liệu đã có, nguồn ghi ở notes từng slide. Biểu đồ là chart gốc của PowerPoint.
- Giữ các sửa tay của nhóm trên bản pptx (tiêu đề có ngày, tên và MSSV 3 thành viên, "Bài toán có tính thực tế", "Không chắc → nói chưa rõ", dấu chấm phẩy trong bảng huấn luyện).
- Sửa lời giải thích 129 ms: nguyên nhân chính là đọc cửa sổ 3×3 tuần tự (khoảng 10 chu kỳ mỗi cửa sổ, 5,3 MAC/chu kỳ trên 72 bộ nhân, mục 11.4 file 00), không phải do conv1 ít kênh như ghi chú bản trước.

### 14:45 25/12 – Slide bản 36 trang, kịch bản nói, ghi rõ cỡ mẫu 381

- Slide `docs/bao_cao/BaoCao_TienDo_25-12-2026.pptx` + `.pdf` lên **36 slide** sau các vòng góp ý trong ngày:
  - Thêm: video b01/b02/b04 đủ t01–t08, "Mỗi phiên bản dữ liệu dùng để làm gì", "Tăng cường ảnh lúc huấn luyện", "Ngưỡng riêng cho 1k, 5k, 10k",
    "Kết quả chính hiện tại" (Class 1 và Class 2 cùng chỉ số), "Trạng thái từng phần Class 2", phụ lục nguồn dữ liệu công khai.
  - Ghi rõ: biểu đồ theo mệnh giá (slide 22) là **mô hình float**, ba số trên là golden số nguyên; bảng logit (slide 23) và chuỗi bỏ phiếu (slide 24) là **số minh họa**.
  - Slide 26 thêm dòng "Im lặng" để cộng đủ 100 %; ghi rõ bảng trái tính theo khung (val), bảng phải theo lần giơ tờ (test, đoạn 5 giây).
  - Bỏ trùng: bảng "Lần chọn 1, 2, 3" ở slide quét ngưỡng (đã có ở biểu đồ slide an toàn), hai ô hạn chế đã có ở slide trạng thái.
- Thêm `docs/bao_cao/KICH_BAN_THUYET_TRINH_25-12-2026.md`: ý chính nên nói và câu hỏi dễ gặp cho từng slide.
- **Sửa cỡ mẫu cần để chứng minh đọc sai ≤ 1 %:** tính lại Wilson 95 %, 0 lần sai: n = 370 cho cận trên 1,03 % (làm tròn 1,0 %), phải **n = 381** mới ≤ 1,00 %
  (1 lần sai thì cần 563). Ghi rõ ở file 00 (mục 8.3 và bảng câu hỏi) và `LO_TRINH_BAO_CAO_THAY_2512.md`.
  **Slide giữ nguyên "khoảng 370"** (bản nhóm chốt đưa lên GitHub); khi trình bày nói "khoảng 380 lần không sai lần nào".
  Mục nhật ký cũ (20/12) giữ nguyên để ghi lại lịch sử.
- Kiểm lại cận trên Wilson trên slide: 3/48 → 16,8 %, 2/48 → 14,0 %, 1/48 → 10,9 % (khớp). Mức 90 % và 99 % cho 1/48: 8,8 % và 15,6 %.

### 14:52 25/12 – `phan_tich.py --int`: phân tích theo mệnh giá bằng golden số nguyên

- Thêm cờ `--int` cho `model/danh_gia/phan_tich.py`: chấm bằng `export_<run>/qparams.npz` (golden số nguyên = FPGA) thay cho mô hình float,
  file ra thêm hậu tố `_int` nên không ghi đè bản float. Mục đích: thống nhất biểu đồ D3 so với D5 trên b04 (Hình 9.2, slide 22) sang số nguyên.
- Chạy thử trên dữ liệu giả với `M16_64c_ck5_s2_w4f8`: ra đủ bảng và ma trận nhầm lẫn (đã xóa file thử).
- Việc của nhóm (laptop, trong `class2_money/`), cần `export_M16_64c_ck3_s2_w4f8/` của D3 còn trên máy:
  `python model/danh_gia/phan_tich.py --run M16_64c_ck3_s2_w4f8 --int --nguon single_b04 --hau-to b04` và
  `python model/danh_gia/phan_tich.py --run M16_64c_ck5_s2_w4f8 --int --nguon single_b04 --hau-to b04`.

### 10:00 27/12 – Thông tin Slack của BTC, đối chiếu code mẫu camera + SPI, thêm PULLUP cho SPI

- Ghi các trả lời liên quan của BTC vào `docs/quan_ly/THONG_TIN_BTC.md`: Class 2 chỉ có Level 3, điều kiện "ảnh của BTC" và "camera thời gian thực"
  không áp cho Class 2 Level 3; báo cáo nên có tóm tắt kiểu abstract, không quá dài, không quá ngắn; ZERO7 chạm cổng USB của Pi 5 thì chèn
  header cái 2×20 chồng chân dài; chân JTAG của bản board trắng "Q-SPARC ZERO7 / SMART NINJA" (VREF 9, GND 8, TCK 7, TMS 4, TDI 5, TDO 6).
- Đối chiếu `camera-example.zip` của BTC (`top_camera_filter.xdc`, `fpga_filter.py`): cùng chân B13, A6, A7, A8, D9, LVCMOS33, SPI mode 0.
  File mẫu có `PULLUP TRUE` cho MOSI, SCLK, CE0 → **thêm vào `money_top.xdc`** (khi Pi chưa bật SPI, CE0 không nổi lơ lửng). Phải chạy lại Vivado.
- Code mẫu lấy mẫu SCLK bằng 100 MHz và ghi giới hạn SCLK ≤ clk/10; lõi của nhóm lấy mẫu bằng 20 MHz, chạy SPI 4 MHz (clk/5, mô phỏng còn khoảng 100 ns dư)
  → khi lên board thử `--spi-mhz 1` trước rồi mới 4 MHz.
- Sửa `vivado/constraints/README.md` (còn ghi LED R3/R2 và "giả định" từ 20/12).
- Lịch dồn lại: bắt đầu CN 27/12, gặp thầy chiều T3 29/12 (`KE_HOACH_LEN_BOARD_0101.md`).

### 10:15 27/12 – Bitstream có PULLUP, xác định bản board, sửa lịch, thêm `thu_camera.py`

- Vivado chạy lại 09:40 (file chân đã có PULLUP): WNS +32,0 ns, WHS +0,028 ns, 0 Critical Warning; `money_top.bit` tạo 09:43:59. Cả lượt chạy khoảng 3,5 phút.
- Board của nhóm là bản trắng "Q-SPARC ZERO7 / SMART NINJA", S/N 12 → dùng chân JTAG BTC trả lời trên Slack (`figures/so_do/jtag_board_trang.png`).
- Lịch mới (`KE_HOACH_LEN_BOARD_0101.md`): CN học hết lý thuyết rồi tối làm phần cứng, Thắng làm phần cứng một mình, gặp Thịnh sáng T3, gặp thầy chiều T3.
- `pi/money_reader.py`: thêm `--phoi-sang`, `--gain` (khóa phơi sáng camera); Ctrl+C dừng và vẫn in thống kê, đóng file CSV. Thêm `pi/thu_camera.py`
  (chụp một ảnh, in % điểm cháy). Mới thử bằng camera giả lập trên máy ảo, **chưa chạy trên Pi thật**.
- Chế độ một tờ chỉ cần 11 file âm thanh (không phải 28).


### 10:10 29/12 – Slide rút gọn 14 trang cho buổi gặp thầy, ảnh chụp Vivado

- Thêm `docs/bao_cao/BaoCao_TienDo_29-12-2026.pptx`, `.pdf` và kịch bản nói. Bản 36 slide ngày 25/12 giữ nguyên.
- Ảnh chụp Vivado của bản bitstream 27/12 ở `figures/vivado/`: LUT 3.951, FF 2.288, BRAM 33/45, DSP 72/80, WNS +32,012 ns, WHS +0,029 ns, 0,108 W (ước tính).
- `reports/vivado_money_top/` thay bằng báo cáo của lượt chạy 27/12 (trước đó là bản 21/12, WNS +28,9 ns). Mức 47 MHz tính từ bản cũ, theo slack mới là khoảng 55 MHz.
- Kiểm chứng chạy lại: `chay_tb.sh` 20/20 ảnh (`money_core`) và 20/20 ảnh qua SPI (`money_top`); golden so với PyTorch 200/200 logit.
- Phần cứng thật: dùng Raspberry Pi 4; ZERO7 cắm lên Pi 4 bị vướng (phía cổng mạng); không có JTAG-HS3 nên mua module FT232H, nạp bằng openFPGALoader (chưa thử).

### 10:15 29/12 – Slide 29/12 đầy đủ hình, bảng, sơ đồ (29 slide)

- Phần Class 2 thêm: ma trận nhầm lẫn, đúng theo mệnh giá, 5 phiên bản dữ liệu, tăng cường ảnh, sàng lọc 12 mạng, đường học, ví dụ requant, margin, bỏ phiếu, quét ngưỡng, SPI, thời gian từng tầng. Có phần A Class 1 ở đầu.

## 29/12/2026: chạy trên board ZERO7 thật (H5)

**Phần cứng:** Raspberry Pi 4 (Raspberry Pi OS Lite 64 bit), ZERO7 nối bằng 40 dây 1:1, nạp JTAG bằng module FT232H cắm vào USB của Pi với
`openFPGALoader -c ft232 --freq 1000000 -m`. Chip nhận đúng `xc7s25`.

**Kết quả:** `pi/kiem_tra_fpga.py --n 20` khớp golden 20/20 ảnh, đủ 10 logit, 2.584.200 chu kỳ. Thời gian một ảnh (gửi + tính + đọc): 227,8 ms ở
SPI 1 MHz, 154,1 ms ở 4 MHz.

**Sự cố: ROM hỏng lúc khởi động.** Lần nạp đầu đúng lớp 20/20 nhưng margin lệch ở mọi ảnh.
- Chạy lại ở 1 và 0,25 MHz ra số sai giống hệt, nên không phải nhiễu dây. Mô phỏng netlist lấy từ `money_top_route.dcp` khớp golden (1 ảnh).
- Gửi 395 ảnh dựng sẵn, so 10 logit: xác định 3 dòng ROM sai (bank 2 địa chỉ 505; bank 8 địa chỉ 353 và 481). Sửa golden theo đó thì khớp 395/395.
- Nạp lại cùng bitstream: tính cả lần đầu, 3/6 lần khớp hoàn toàn. Lỗi ngẫu nhiên theo lần nạp.
- Nguyên nhân nhiều khả năng nhất (suy từ địa chỉ các dòng hỏng, chưa đo trực tiếp): clock chạy tự do trong khi địa chỉ BRAM còn đang chuyển lúc FPGA
  vừa cấu hình xong. AMD cảnh báo vi phạm setup/hold của địa chỉ có thể làm hỏng nội dung BRAM kể cả khi không ghi (AM007, viết cho Versal).
- Sửa: `money_top` giữ `clk_g` 512 chu kỳ đầu bằng BUFGCE. Mô phỏng 20/20. Bitstream mới (LUT 3.960, WNS +31,780 ns): **10/10 lần nạp khớp 20/20 ảnh**.

**Demo camera:** `pi/xem_truc_tiep.py` chạy với FPGA thật. Quan sát nhanh, chưa đếm: tờ 2.000 khó nhận và hay lẫn với 50.000, tờ 5.000 khó nhận và hay lẫn
với 500.000. Nền phòng đôi khi bị nhận thành một mệnh giá.

**Việc tiếp theo:** quay dữ liệu bằng chính camera Pi (nút "Lưu 40 khung"), huấn luyện lại, xuất ROM và bitstream mới; thử nhiều lần giơ có đếm; ghép âm thanh.

## 01/01/2027: chốt version 1, mở version 2

**Thầy dặn sau buổi gặp:** gọi những gì đã có là version 1 và trình bày thật rõ phần dữ liệu; làm version 2 có lý do và số liệu cải tiến; báo đủ accuracy, precision, recall,
AP, mAP, IoU, hai loại FPS, độ trễ; thử thêm tiền Yên; tìm bài báo để so sánh; xin toàn văn bài ICERA 2024.

**Nhóm chốt cách làm việc:** không push thẳng `main`, mỗi việc một branch và Pull Request (`docs/QUY_TRINH_NHOM.md`), theo dõi bằng Google Sheet.

**Đã làm (Claude):**

- Đếm lại dữ liệu D5 từ file gốc: tải lại 4 bộ GitHub, `blindtrix.zip` và 19 video b04, chạy lại `prepare_public.py` và các bước của `xu_ly_video.py`. Số ảnh từng bộ **khớp** nhật ký cũ
  (D2 36.012; b04 4.425). Cộng 7 nguồn ra đúng 53.938 / 13.793 / 26.324. Chưa đếm lại được b01/b02 vì 29,9 GB video chỉ có trên Drive và laptop.
- Phát hiện cần ghi vào báo cáo: `hoang1910` 3.086 ảnh là bản nhân lên từ 1.348 ảnh chụp; `blindtrix` 10.116 từ 4.030; 12,9 % ảnh train đến từ hai bộ chưa có giấy phép.
- Script mới: `model/du_lieu/thong_ke_du_lieu.py` (bảng dữ liệu), `model/danh_gia/chi_so_day_du.py` (precision, recall, F1, AP, mAP), `model/danh_gia/thu_gop_khung.py`.
- Chỉ số version 1: b04 accuracy 83,3 %, precision 85,0 %, recall 84,0 %, mAP phân loại 93,3 %; `hoang1910` 86,7 / 87,0 / 86,0 / 95,6 %.
- Phép thử đầu tiên cho version 2: cộng logit 7 khung liên tiếp trên test b04 cho 89,2 % so với 83,3 % một khung (chưa có ngưỡng an toàn, N phải chọn lại trên val).
- Tài liệu: `docs/version1/`, `docs/version2/`.

**Chờ duyệt:** nhánh `class2-giong-doc-ai` của Tống Tuấn Thịnh (giọng đọc AI, 10 ca kiểm thử SPI, `benchmark.py`) chưa gộp vào `main`. Nhánh này phát hiện: nếu lệnh RUN bị ngắt giữa chừng,
FPGA vẫn báo kết quả của ảnh trước.

**Đọc bài ICERA 2024 (bản xem trước Google Books, 10/11 trang):** mạng 131.276 tham số trên Raspberry Pi 4, accuracy 0,99 trên test nhưng 91,25 % khi thử webcam thật (1.095/1.200). Mã nguồn công khai có mô hình,
không có ảnh và không có giấy phép. Dữ liệu chia ngẫu nhiên từ các khung liên tiếp nên test có thể bị rò rỉ. Phân tích ở `docs/version2/TAI_LIEU_THAM_KHAO.md` mục 1.1; thư xin phép đã sửa theo.

**Chạy trên laptop (Thắng):** `thong_ke_du_lieu.py` ra đủ 94.055 ảnh, khớp nhật ký cũ. `chi_so_day_du.py` bổ sung b02 (20.140 ảnh): accuracy 36,8 %, precision 50,5 %, recall 37,3 %, F1 37,0 %, mAP phân loại 41,4 %.
Trên nền rối mạng hay đoán thành 100.000 (precision 21,8 %).

**Ma trận nhầm lẫn của mô hình chốt** cho b04 và `hoang1910` (`chi_so_day_du.py` nay tự vẽ). Đối chiếu từng hình, bảng của bài ICERA với kết quả nhóm: `docs/version2/BO_KET_QUA_THEO_BAI_BAO.md`; còn thiếu lớn nhất là thử thật có đếm.

**Thư xin phép:** tối 01/01 Thắng gửi email cho hai tác giả bài ICERA 2024 (bộ ảnh, phép chạy mô hình, thời gian xử lý, PDF). Hai bộ `anh10010`, `trongdat102` vẫn phải xin phép vì repo công khai nhưng không có giấy phép; Thắng đã gửi email cho cả hai tác giả cùng tối, hạn chờ 10/01. Còn bộ tiền Yên JCB chưa gửi.

## 02/01/2027

- Thống nhất cách ghi số video tự quay: **143 video** (124 buổi b01/b02 + 19 buổi b04). File thứ 144 là bản tải lên trùng, không tính. Số ảnh không đổi (94.055).
- Bổ sung `docs/version1/DU_LIEU_V1.md`: cách xử lý đoạn không có tiền trong video, mục 5.6 (train có tăng cường, val/test giữ nguyên), hình minh họa bằng ảnh thật. Sửa hai tài liệu cũ còn ghi "lật" và "lệch màu ±3 %" cho khớp code.
- Phát hiện: ảnh nền của bộ `monhauvd` lẫn tờ tiền nhỏ (75/930 train, 20/174 val). Chưa đổi dữ liệu version 1; cắt lại khi làm D6.
- Thêm ý 10 vào version 2: **cộng dồn từng tờ**, có nút bật/tắt; tắt thì xóa tổng (`docs/version2/KE_HOACH_V2.md` mục 2.1). Chưa viết code; làm sau khi gộp nhánh giọng đọc AI vì cùng sửa `pi/money_reader.py`.
- Thêm `docs/version1/DU_LIEU_V1.md` mục 1.1: sơ đồ dữ liệu đi từ đầu đến cuối, lúc huấn luyện và lúc dùng thật với camera.
- Thắng đã gửi thư xin bộ tiền Yên JCB (ĐH Hosei).
- **Nhóm không có tờ tiền Yên nên bỏ kế hoạch tự quay (V2-10, V2-12).** Phần Yên chỉ dùng ảnh có sẵn; mốc quyết định 12/01 (`docs/version2/TIEN_YEN.md` mục 3).
- **Chốt giữ trọng số 4 và 8 bit** để tiết kiệm ROM (9 thay vì 16 RAMB36), không chờ thầy. Bỏ ý 6. Lý do: `docs/version2/KE_HOACH_V2.md` mục 2.2.
- **Viết lại mục tiêu version 2** theo năm nhóm (chính xác, an toàn, tốc độ, tài nguyên, chức năng), mỗi chỉ số có mức "phải đạt" và "phấn đấu"; bản cuối không được kém version 1 ở chỉ số chính nào.
- Thêm ý 11 (ghép hai phép nhân vào một DSP, 72 → 36 DSP, ước tính) và ý 12 (vừa nhận ảnh vừa tính). Ý 11 mới kiểm tra số học bằng `model/danh_gia/kiem_tra_ghep_dsp.py`, chưa có RTL.
- Tiền Yên: mở rộng thành 3 tờ + 6 xu (19 lớp). Tìm thêm nhiều bộ trên Roboflow. Đã xác nhận `japanese-yen-test-3`: 1.489 ảnh xu, CC BY 4.0. Các bộ có **tờ 5.000 yên** chưa xem được giấy phép, số ảnh, mẫu 2004 hay 2024. Kết luận: chưa đủ.
- Tiền Việt: tìm được bộ CS231 (GitHub, 15.611 ảnh, 4 nguồn CC BY 4.0), 10.683 ảnh nhóm chưa có, chỉ 6 mệnh giá từ 10.000. `docs/version2/DU_LIEU_TIEN_VIET_THEM.md`.
- Thêm 10 bài báo 2025–2026 vào `docs/version2/TAI_LIEU_THAM_KHAO.md` (mục 3.1, 3.2).
- Tìm tờ Yên ngoài Roboflow: bộ DMC-DB1 (ĐH Dongguk, 1.462 ảnh Yên quét bằng máy đếm tiền) có nhắc trong bài Sensors 2017 nhưng trang của lab không còn liệt kê, đã soạn thư xin. SNRdataset chỉ có dòng số sê-ri, không dùng được. Chưa có ảnh tờ 5.000 yên nào tải được ngay.
- Thắng đã gửi thư xin phần tiền Yên của bộ DMC-DB1 (GS. Kang Ryoung Park, ĐH Dongguk) tối 02/01. Chờ trả lời tới 12/01.
