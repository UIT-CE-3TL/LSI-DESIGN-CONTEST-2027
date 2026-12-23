# 11 – Giải thích code từng file

← [10_GIOI_HAN_VA_VIEC_TIEP.md](10_GIOI_HAN_VA_VIEC_TIEP.md) · [Mục lục](README.md) · [12_SO_SANH_KIEN_TRUC.md](12_SO_SANH_KIEN_TRUC.md) →

Mỗi file: **làm gì**, rồi **từng khối** bên trong. Đọc kèm code mở bên cạnh. Thứ tự theo đường đi của dữ liệu.

---

## `model/chung/config.py` – mọi hằng số ở một chỗ

| Khối | Nội dung |
|---|---|
| Đường dẫn | `CLASS_ROOT` (= `class2_money/`), `DATA_DIR` (= `data/class2_money/` ở gốc repo), `CKPT_DIR`, `FIG_DIR`, `OUT_DIR`, `RESULTS_FILE`; `export_dir_for(run)` trả `model/exports/export_<run>/` |
| Lớp | `DENOMS = [0, 1000, …, 500000]`, `CLASSES` (tên dùng trong tên file: `"nen"`, `"1000"`…), `CLASS_VI` (tên in ra: `"nền"`, `"1.000"`…), `NUM_CLASSES = 10`, `BG = 0`; `class_of("20000")` → 5 |
| Ảnh | `STORE_SIZE = 96` (ảnh lưu), `IMG_SIZE = 64` (ảnh vào mạng), `GRAYSCALE = False`, `FRAME_FPS = 4` |
| Kiến trúc | `ARCHS = {"M8": (8,16,32,32), "M16": (16,32,64,64)}`, `N_POOL = 4`; `run_name("M8", 64, False)` → `"M8_64c"` |
| Huấn luyện | seed, batch, epoch, lr, weight decay, `BG_SHARE`, số epoch và lr của QAT |
| Lượng tử hóa | `PERCENTILE = 99.99`, `CALIB_IMAGES = 1000` |
| Bỏ phiếu | `MARGIN_T`, `VOTE_N`, `VOTE_K`, `LEAVE_FRAMES`, `UNSURE_FRAMES`, `TARGET_WRONG` |

Muốn đổi một siêu tham số cho mọi script: sửa ở đây, không sửa trong từng file.

## `model/chung/preprocess.py` – khung hình → ảnh vào mạng

- `to_gray(rgb)`: Y = (77R + 150G + 29B) >> 8, chỉ dùng số nguyên (FPGA/Pi tính được y hệt).
- `resize(img, size)`: Pillow bilinear; đã đúng cỡ thì trả nguyên.
- `crop_center_square(frame, roi)`: cắt ô vuông giữa (hoặc vùng `roi = (x0, y0, cạnh)`), trả cả `roi` để vẽ ngược lên khung.
- `to_store(frame)`: cắt vuông + thu về 96 (dạng lưu trong `.npz`).
- `to_net(store, img, gray)`: 96 → `img`, đổi xám nếu cần.
- `prepare_input(frame, img, gray)`: cả hai bước. **Pi gọi đúng hàm này.**

## `model/du_lieu/make_synthetic.py` – dữ liệu giả

- Hằng số đầu file: `BASE` (màu từng lớp; 20.000 và 500.000 cố ý gần nhau), `LENGTH_MM` (tỉ lệ dài/rộng tờ), `SESSIONS` (buổi → tập,
  độ sáng, kiểu nền), `NOTE_SPLIT` (tờ → tập), `CONDS` (điều kiện).
- `draw_note(cls, side, note_rng)`: vẽ một mặt tờ: nền màu, sọc riêng từng lớp, mặt trước có "chân dung" giống nhau và con số, mặt sau có
  đa giác riêng; rồi làm cũ (nhạt màu, vết bẩn) theo `note_rng`. `note_rng` cố định theo (lớp, mã tờ), nên cùng một tờ luôn giống nhau ở
  mọi video.
- `background(style, …)`, `distractor(rng)`: nền (4 kiểu theo buổi) và vật gây nhiễu (giấy, thẻ) cho video nền.
- `render_frame(…)`: dán tờ đã co giãn và xoay lên nền, vẽ ngón tay cầm tờ, rồi áp điều kiện: `gap` cắt nửa tờ, `che` thêm ngón tay,
  `toi` giảm sáng, `choi` thêm đốm sáng, `mo` làm mờ; thêm nhiễu; thu về 96×96.
- `make_video(…)`: 16 khung; góc, tỉ lệ, tâm đổi tuyến tính từ đầu đến cuối video (như tay đang di chuyển).
- `main()`: lặp qua buổi × lớp × tờ × số video, ghi `.npz` và ảnh PNG của tập test.

## `model/du_lieu/xem_khung.py` – đánh dấu khung trống

Vòng lặp OpenCV: hiển thị khung (phóng `--zoom` lần), viền đỏ nếu đã đánh dấu, đọc phím (`n`, `p`, `x`, `v`, `q`). Khi thoát ghi tên các
khung đã đánh dấu vào `khong_co_to.txt`.

## `model/du_lieu/prepare_single.py` – khung thật → `.npz`

- `NAME_RE`, `FRAME_RE`: biểu thức chính quy cho tên video và tên khung.
- `parse_video(stem)`: tên video → (lớp, mã tờ, buổi, điều kiện). Sai quy ước thì báo lỗi rõ ràng.
- `build_split(videos, data_dir)`: tạo `split.csv` từ `danh_sach_to.csv` và `danh_sach_buoi.csv`; in vấn đề (tờ chưa có trong danh sách…).
- `main()`: gom khung theo video → đọc `khong_co_to.txt` → lấy tập từ `split.csv` → `to_store` từng khung → ghi `.npz` có đủ 8 trường.

## `model/chung/data.py` – nạp, chia, tăng cường

- `available_sources()`, `load_sources(names)`: nạp và nối các `.npz`; mặc định bỏ `synthetic` nếu có nguồn khác.
- `split(ds)`: chỉ số khung của train/val/test theo trường `split`.
- `check_leak(ds)`: một tờ (trừ nền) hoặc một video ở hai tập → lỗi.
- `augment(img, rng, out)`: 5 bước ở chương 02 mục 5. Biến đổi ở cỡ 2×`out` rồi mới thu về, cho ít răng cưa.
- `to_tensor(img, gray)`: uint8 → tensor, chia 256.
- `plain_batch(ds, idx, img, gray)`: ảnh **không** tăng cường, đúng như Pi gửi sang FPGA.
- `FrameDataset`: `__getitem__` trả (tensor, nhãn); tăng cường nếu `train=True`.
- `balanced_sampler(labels, seed)`: trọng số bốc = tỉ lệ mong muốn của lớp ÷ số khung của lớp.
- `main()`: in thống kê, cảnh báo lớp thiếu ở một tập; `--save-aug` vẽ 8 hàng × 6 cột (cột đầu là ảnh gốc, 5 cột sau là ảnh tăng cường).
- PyTorch import trong `try`: không có PyTorch vẫn chạy được phần thống kê.

## `model/chung/net.py` – mạng

- `MoneyNet`: 4 khối Conv-BN-ReLU-MaxPool + Linear. `forward` = `fc(flatten(features(x)))`.
- `build(arch, img, gray)`: tạo mạng đúng số kênh vào (1 hoặc 3).
- `layer_table`: tính tham số và MAC từng tầng **bằng công thức**, không cần PyTorch. `deploy_params`, `total_macs`: cộng lại.
- `main()`: in bảng, thời gian cận dưới với 16/32/64 làn MAC ở 20 MHz, thời gian SPI.

## `model/chung/qat.py` – gộp BN và làm tròn giả

- `fold_bn(model)`: duyệt `features` theo nhóm (conv, bn, relu, [pool]), tính W', b'; thêm tầng fc. Trả list dict float64.
- `round_ste`, `floor_half_ste`: làm tròn ở lượt xuôi, đạo hàm bằng 1 ở lượt ngược (mẹo `x + (round(x) − x).detach()`).
- `fq_weight`, `fq_act`: làm tròn giả trọng số và activation, khớp golden.
- `FoldedNet`: mạng không BN, trọng số là `nn.Parameter` (học tiếp được). `forward(x, quant)`: `quant=True` thì làm tròn giả theo
  `self.qcfg`. `to_layers()`: xuất lại list dict. `calib_amax(x)`: phân vị activation từng tầng.
- `frac_bits_for(max_abs, q_max)`: f lớn nhất để max_abs·2^f ≤ q_max.
- `choose_fw(w, bits)`: chọn f0 hoặc f0+1 theo sai số bình phương.
- `choose_qcfg(layers, a_maxes, wbits, first_last_bits)`: (wbits, fw, f_out) cho từng tầng.
- `quantize_layers(layers, qcfg)`: làm tròn thật ra số nguyên; kiểm tra bias không tràn int32; tính `shift`.

## `model/huan_luyen/train.py` – huấn luyện

- `run_epochs(…)`: vòng lặp chung (chương 04 mục 2); lưu checkpoint khi val tốt nhất.
- `plot(history, run)`: đồ thị loss và độ chính xác.
- `main()`:
  1. Đọc tham số dòng lệnh, đặt seed.
  2. Nếu `--qat`: nạp mạng float, đặt tên lượt `<src>_q8 / _w4 / _w4f8`; nếu không: tên theo `run_name`.
  3. Nạp dữ liệu, kiểm tra rò rỉ, tạo `FrameDataset` + `balanced_sampler`.
  4. QAT: gộp BN → hiệu chuẩn → chọn thang → đo val trước QAT. Float: `net.build`.
  5. `run_epochs`, vẽ đồ thị, ghi mục vào `results.md`.

## `model/chung/bo_phieu.py` – bỏ phiếu

`BoPhieu.__init__` kiểm tra 1 ≤ K ≤ N; `reset()` xóa trạng thái; `cap_nhat(lop, margin)` như chương 05 mục 3; `mo_phong(chuoi)` chạy trên
cả chuỗi và trả danh sách sự kiện. Chỉ dùng thư viện chuẩn (`collections.deque`).

## `model/chung/evaluate.py` – chấm

- `load_model(run)`: nạp checkpoint float (`MoneyNet`) hoặc QAT (`FoldedNet` + `qcfg`).
- `float_predictor`, `int_predictor`: tạo hàm `(ds, idx) → logit số thực`. Bản số nguyên chia logit cho 2^f_logit để cùng đơn vị với float.
- `load_thresholds(run)`: đọc `nguong.json` nếu có.
- `evaluate_frames`: lớp, margin, ma trận nhầm lẫn, độ chính xác từng lớp, số tiền sai.
- `simulate_videos`: nhóm khung theo video, sắp theo `frame`, chạy `bo_phieu.mo_phong`, tính các chỉ số ở chương 07 mục 3.
- `frame_table`, `vote_table`, `plot_confusion`: in bảng và vẽ hình.
- `main()`: chọn float hay `--int`, chấm, in, `--write` thì ghi.

## `model/danh_gia/chon_nguong.py`, `model/huan_luyen/thi_nghiem.py`

Xem chương 07 mục 5 và 7. `KN` là danh sách cặp K/N được thử.

## `model/luong_tu/quantize.py` – ra số nguyên

- `save_qparams(q_layers, meta, out_dir)`: ghi `qparams.npz` (mảng `w0, b0, w1, …` + `meta` dạng JSON) và `qparams.json` (để đọc bằng mắt).
- `torch_int_forward(q_layers, x)`: cách tính **thứ hai** bằng PyTorch float64 (conv2d trên số nguyên, rồi cộng nửa, chia, floor, clamp).
  Dùng để so từng bit với `golden_int.py`.
- `main()`: các bước ở chương 06 mục 4.

## `model/chung/golden_int.py` – đáp án chuẩn cho RTL

- `load_qparams`, `load_meta`: đọc `qparams.npz`.
- `requant_relu(acc, shift)`: dịch phải có làm tròn (hoặc dịch trái nếu shift < 0), kẹp 0..255.
- `conv3x3_int(x, w, b)`: đệm 0 một viền, cộng 9 lần `einsum` (mỗi vị trí trong kernel 3×3 một lần), cộng bias.
- `maxpool2(x)`: `reshape` thành khối 2×2 rồi lấy max.
- `to_nchw(images, gray)`: (N, S, S, 3) → (N, 3, S, S) int64.
- `infer(images, layers, keep)`: chạy từng tầng; `keep=True` giữ đầu ra từng tầng để làm vector kiểm thử.
- `top2(logits)`: (lớp, margin). `predict`: chạy theo lô 512 ảnh. `logit_scale`: 2^f_logit.

## `model/luong_tu/export.py` – file cho Verilog

- `to_hex(arr, bits)`, `write_mem(path, arr, bits)`: số bù 2 → hex, mỗi dòng một số.
- `layer_descriptors(layers, img, in_ch)`: tính bảng mô tả tầng (kích thước vào, địa chỉ trọng số…).
- `main()`: ghi trọng số từng tầng và ROM chung, bảng mô tả tầng, chọn đều ảnh mỗi lớp từ val làm vector kiểm thử, ghi `README.md`.

## `model/danh_gia/predict_image.py`

Nhận ảnh hoặc thư mục; với mỗi ảnh: `prepare_input` → float hoặc golden (`--int`) → in mệnh giá, margin, "chắc/không chắc" theo T trong
`nguong.json`; vẽ kết quả lên ảnh lưu vào `model/out/`.

## `model/chung/report.py`

`update_section(title, body)`: tìm mục `## title` trong `results.md`, thay nội dung; chưa có thì thêm vào cuối. Chạy lại một lệnh sẽ thay
mục cũ chứ không nhân đôi.

## `pi/` – xem chương 09

| File | Khối chính |
|---|---|
| `money_reader.py` | `frames(source)` (camera / thư mục / video), `make_backend` (fake / golden / spi), `load_thresholds`, `main` (máy trạng thái, đo thời gian, log) |
| `chuyen_dong.py` | `PhatHienChuyenDong.cap_nhat(frame)` → (có chuyển động?, tỉ lệ) |
| `doc_so.py` | `doc_ba_so` (0..999), `doc_so` (ghép theo nhóm nghìn/triệu/tỷ), `cau_mot_to`, `cau_nhieu_to`, `thanh_chu`, bộ tự kiểm tra trong `main` |
| `am_thanh.py` | `TEN_FILE` (từ → tên file), `Loa.thieu`, `Loa.noi` (ghép wav, `aplay`) |
| `spi_link.py` | `pack_frame`, `parse_result`, `SpiLink.infer` (gửi ảnh, chờ STATUS, đọc RESULT) |

---

## `model/du_lieu/prepare_public.py` – ảnh tiền Việt công khai → `.npz` (12/12)

- `SOURCES`: tên bộ → (kiểu `folder`/`yolo`, thư mục con, tập mặc định, điều kiện). `hoang1910` là `test` (khác nguồn); bộ khác `trainval`.
- Bộ `folder` (webcam): `load_folder` xếp file theo số thứ tự (= thứ tự khung video). Mỗi lớp cắt thành khối `BLOCK` = 60 khung (một
  "đoạn video"); khối thứ 3 trong mỗi 5 khối vào val; khung cách ranh giới hai tập < `BUFFER` = 8 bị bỏ (khung kề nhau gần giống hệt).
  Ảnh = ô vuông giữa khung (`preprocess.crop_center_square`), đúng như Pi làm.
- Bộ `yolo` (Roboflow): `read_yolo_boxes` đọc khung bao (hoặc đa giác → khung bao); mỗi tờ cắt ô vuông cạnh 1,15 × cạnh dài (`crop_square`,
  phần ra ngoài ảnh lấp bằng phản chiếu). Ảnh nền: `bg_square` tìm ô vuông không đè lên tờ nào. Nhóm: cùng tên ảnh gốc (trước `.rf.`,
  các bản tăng cường của Roboflow) + ảnh trùng gần tuyệt đối (`dhash` lệch ≤ 4 bit, gom bằng union-find `DSU`). Tên lớp đọc từ
  `data.yaml` (`rf_names`), đổi sang chỉ số của mình bằng `denom_class` ("010000", "10k" → lớp 10.000).
- Cột `video` = nhóm + nhãn, để mỗi chuỗi bỏ phiếu chỉ có một nhãn; cột `split` tính theo nhóm nên không rò rỉ.

## `model/huan_luyen/thi_nghiem.py` – so sánh nhiều kiến trúc (viết lại 12/12)

- `VARIANTS`: tên lượt → tham số `train.py`; `ROUNDS`: các vòng (`sang_loc_a` máy Claude, `sang_loc_b` laptop); `ROUND_SOURCES` cố định nguồn.
- `score_run`: chấm mô hình float trên val (từng khung + `evaluate.simulate_videos`) và test (từng khung + `single_frame_safety`: rủi ro,
  độ phủ ở ngưỡng `T_REF`). `write_doc` ghi mục trong `results.md`, file tự sinh `docs/ket_qua/so_sanh_kien_truc.md` và hình
  `figures/so_sanh_kien_truc.png` (MAC – độ chính xác test). Ghi lại sau mỗi biến thể nên dừng giữa chừng vẫn có bảng.

## `model/du_lieu/prepare_multi.py`, `model/du_lieu/make_composite.py`, `model/che_do_2/finder.py`, `model/che_do_2/doc_tong.py` – chế độ 2 (12/12)

Xem chương [13_CHE_DO_2.md](13_CHE_DO_2.md). Điểm cần nhớ khi đọc code:
- `prepare_multi.convert` lặp ảnh **đúng thứ tự, đúng điều kiện** như `prepare_public.convert` nên mã nhóm và tập trùng nhau.
- `finder.grid_label`: thân trước, tâm sau (tâm ghi đè). `finder.augment` xoay 90° bằng `np.rot90` và đổi tọa độ khung bao
  `(cx, cy, w, h) → (cy, 96 − cx, h, w)`.
- `finder.detect` chỉ dùng NumPy (Pi dùng được). `finder.quantize` dùng lại `qat.fold_bn` (nhận ra `model.head`), `qat.quantize_layers`,
  `quantize.save_qparams`, `quantize.torch_int_forward`; `golden_int.infer` có nhánh `type == "head"` (einsum conv 1×1).
- `doc_tong.run_pipeline`: đổi tâm/cạnh từ ảnh 96 sang ảnh gốc bằng `roi`, cắt bằng `prepare_public.crop_square` với cùng hệ số 1,15 như lúc
  tạo dữ liệu bộ phân loại, rồi `preprocess.to_net` → bộ phân loại. Luật: mọi tờ "chắc" mới đọc tổng.

← [10_GIOI_HAN_VA_VIEC_TIEP.md](10_GIOI_HAN_VA_VIEC_TIEP.md) · [Mục lục](README.md) · [12_SO_SANH_KIEN_TRUC.md](12_SO_SANH_KIEN_TRUC.md) →
