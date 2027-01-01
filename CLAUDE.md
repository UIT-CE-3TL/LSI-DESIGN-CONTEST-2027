# CLAUDE.md

Dự án thi LSI Design Contest in Hokkaido 2027 trên board ZERO7 (FPGA Spartan-7 XC7S25). Repo có hai hướng. **Từ 01/01/2027: không push thẳng `main`; mỗi việc một branch `v2/<việc>`, mở Pull Request, người khác duyệt rồi mới gộp (`docs/QUY_TRINH_NHOM.md`).**

| Thư mục | Hướng | Trạng thái |
|---|---|---|
| `class2_money/` | **Hướng chính (từ 10/12/2026).** Class 2: thiết bị đọc tiền Việt Nam cho người khiếm thị | Mô hình chốt `M16_64c_ck5_s2_w4f8` (dữ liệu D5); RTL `money_top` (lõi + SPI) bit-exact 20/20; Vivado route đạt timing 20 MHz, đã chạy trên board thật 29/12 (20/20 khớp golden). Đây là **version 1** (`docs/version1/`); đang làm **version 2** (`docs/version2/KE_HOACH_V2.md`); nhật ký `class2_money/docs/quan_ly/NHAT_KY.md` |
| `class1_level2/` | **Dự phòng.** Class 1 Level 2: CNN phân loại ảnh 32×32, 4 lớp (B3c) | Xong phần Python và báo cáo giai đoạn 1 |

## Ràng buộc cứng (chung)
- Chip mục tiêu: **AMD Spartan-7 XC7S25CSGA225-1** (part `xc7s25csga225-1`). Mọi thiết kế phải tổng hợp vừa chip này; báo cáo tổng hợp là bắt buộc.
- Công cụ: Vivado ML Standard 2025.2 (chạy trên Windows).
- Board ZERO7 là HAT gắn GPIO 40 chân của Raspberry Pi 5; Pi lo camera và hiển thị.
- Hạn nộp báo cáo cuối và báo cáo tổng hợp: 31/01/2027. Thuyết trình: 05/03/2027.

## Class 2 hướng chính – `class2_money/` (đọc tiền Việt Nam)
- Chế độ 1 (làm trước): giơ một tờ → đọc mệnh giá. Chế độ 2: trải nhiều tờ → đọc từng loại và tổng. Âm thanh tiếng Việt ghi sẵn; không cần điện thoại.
- Mã lớp đề xuất: 0 nền (im lặng), 1 → 9 là 1.000, 2.000, 5.000, 10.000, 20.000, 50.000, 100.000, 200.000, 500.000 đồng.
- Mạng chốt `M16_64c_ck5_s2_w4f8`: ảnh màu 64×64, conv 16-32-64-64 + 4 MaxPool + Linear 1024→10; 70.762 tham số, 13.576.192 MAC; trọng số INT4 (−7..7) ở conv2–4, INT8 ở conv1 và fc. Ngưỡng an toàn `model/exports/export_<run>/nguong_theo_lop.json` (T = 2, riêng 1k 2,75 / 5k 3,25 / 10k 2,5; K/N = 4/7). Mạng `M8` (8-16-32-32, 20.410 tham số) là đề xuất ban đầu, dùng làm mốc so sánh. Mạng `L8` (tìm tờ, chế độ 2): kiểu FOMO, ảnh xám 96×96, lưới 12×12, 3 lớp nền/thân tờ/tâm tờ. Hai mạng dùng chung một lõi trên FPGA.
- An toàn: đọc sai nguy hiểm hơn không đọc; ngưỡng margin (logit nhất − nhì) + bỏ phiếu K/N khung; chế độ 2 chỉ đọc tổng khi mọi tờ đều chắc.
- Lượng tử hóa: INT8 như cả repo; thử INT4 (trọng số −7..7, QAT), chỉ dùng nếu giảm ≤ 1 điểm % và không tăng tỉ lệ đọc sai.
- Dữ liệu tự quay ở `data/class2_money/` (không commit). Chia train/val/test **theo từng tờ và từng buổi quay**; tập test chỉ là ảnh thật.
- Tên lượt chạy `<arch>_<img><g|c>[_tag]`, ví dụ `M8_64c`; QAT: `M8_64c_q8`, `M8_64c_w4`, `M8_64c_w4f8` (conv1, fc int8); PTQ int4 ghi vào `export_M8_64c_ptq4/`; chế độ 2: `L8_96g`. Lệnh chạy trong `class2_money/`.
- Chạy thử nhanh: `python model/du_lieu/make_synthetic.py && python model/huan_luyen/train.py --sources synthetic --epochs 10`. Dữ liệu giả `synthetic.npz` tự bị bỏ qua khi đã có nguồn thật. Ngưỡng bỏ phiếu chọn trên val bằng `model/danh_gia/chon_nguong.py` → `model/exports/export_<run>/nguong.json`.
- Không sửa `class1_level2/` khi làm đề tài này. Hướng đếm xe (`class2_vehicle/`) đã gỡ khỏi `main` ngày 23/12/2026; tài liệu cũ nhắc tới nó chỉ để ghi nguồn gốc.
- Cấu trúc (từ 23/12/2026): `documentation/` (tài liệu học; `00_HUONG_DAN_TOAN_BO.md` đọc đầu tiên), `docs/thiet_ke/` (TONG_QUAN, DU_LIEU, model_spec, PHAN_CUNG, HUAN_LUYEN_DANH_GIA, CAU_TRUC_CODE, DEMO), `docs/huong_dan/` (HUONG_DAN_MAY_BAN, hướng dẫn quay, lộ trình báo cáo), `docs/quan_ly/` (PLAN, NHAT_KY, VIEC_CUA_BAN), `docs/ket_qua/` (bảng tự sinh, không sửa tay), `figures/{so_do,huan_luyen,rui_ro,nham_lan}/`, `model/` chia thư mục con theo việc (`chung/` thư viện dùng chung gồm config, golden_int…; `du_lieu/`, `huan_luyen/`, `luong_tu/`, `danh_gia/`, `ve_hinh/`, `che_do_2/`), `model/exports/export_<run>/`, `model/ket_qua/` (json, log), `pi/`, `rtl/`, `tb/`, `reports/`.
- Script mới trong `model/<thư mục con>/` phải mở đầu bằng `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))` + `import duong_dan  # noqa: E402,F401`; đường dẫn ghi file lấy từ `config` (`FIG_DIR`, `FIG_TRAIN`, `FIG_RISK`, `FIG_CONF`, `DOC_KQ`, `KQ_DIR`, `export_dir_for`).

## Class 1 – `class1_level2/`
- Đầu vào ảnh 32×32 RGB; 4 lớp theo thứ tự chỉ số: 0 cat, 1 dog, 2 deer, 3 horse.
- **Mô hình chọn: `B3c_c4x4_128+cinic_ft`** (`config.CONTEST_ARCH`; conv1 int16). Tham số cho RTL ở `class1_level2/model/exports/export_B3c_c4x4_128+cinic_ft/` (mọi thư mục export của Class 1 gom trong `model/exports/` từ 23/12/2026). `config.CHOSEN_ARCH` (= B) chỉ là mặc định của script khi học theo hướng dẫn.
- Tài liệu: `docs/PLAN.md`, `docs/HuongDan_MoHinh_CNN_Python.docx`, `docs/model_spec.md`, `docs/KIEM_CHUNG.md` + `model/kiem_chung.py` (bảng tự sinh `docs/so_sanh_5_mo_hinh.md`, không sửa tay), `docs/GIAI_THICH_CODE_PYTHON.md`.

## Tài liệu chung (gốc repo)
- `docs/hardware.md`: tài nguyên XC7S25 (14.600 LUT, 80 DSP, 1.620 Kb BRAM), bảng chân ZERO7 (clock 20 MHz ở B13).
- `docs/cnn23_reference.md`: lý thuyết CNN của cuộc thi lần 23 (đề yêu cầu tham khảo).
- `docs/SETUP.md`: vị trí phần mềm, đường dẫn, checklist cài đặt (cập nhật khi môi trường thay đổi).
- `docs/README.md`: link tài liệu cuộc thi.

## Môi trường
- Ubuntu WSL2 (ổ ảo đặt trên ổ D: từ 08/12/2026), user `ngoc_thang`, repo ở `~/projects/lsi-design-contest-2027`, venv `~/eda-venv` (PyTorch bản CPU).
- GitHub: `https://github.com/UIT-CE-3TL/LSI-DESIGN-CONTEST-2027`.
- Dữ liệu ở `data/` của gốc repo, dùng chung (`data/cifar4.npz`, `data/cinic4_extra.npz` cho Class 1; `data/class2_money/` cho Class 2). Không commit.

## Quy ước code
- RTL: Verilog-2001, một module mỗi file, tên file = tên module.
- Reset đồng bộ, tích cực mức thấp `rst_n`; clock tên `clk`.
- Số học fixed-point; ghi rõ định dạng trong comment đầu module.
- Mỗi module RTL có testbench trong `tb/` của class tương ứng, so sánh với mô hình Python tham chiếu trong `model/` của class đó.
- Python: PEP 8, dùng `pathlib`. **Chạy script trong thư mục của class**: `cd class1_level2` rồi `python model/<script>.py`; `cd class2_money` rồi `python model/<thư mục con>/<script>.py`.
- Mô hình chỉ dùng Conv 3×3, ReLU, MaxPool 2×2, Linear (head conv 1×1 của Class 2 tính là một Linear dùng chung cho mọi ô); phần cứng lấy argmax.
- Cố định seed để kết quả lặp lại được; kết quả thử nghiệm ghi vào `model/results.md` của class đó.
- Lượng tử hóa: int8 trọng số (conv1 có thể int16), uint8 activation, int32 bias/accumulator, thang lũy thừa của 2. `golden_int.py` của mỗi class (Class 1: `model/golden_int.py`; Class 2: `model/chung/golden_int.py`) là chuẩn bit-exact cho RTL.

## Lệnh hay dùng
- Lint: `verilator --lint-only -Wall rtl/<file>.v` (trong thư mục class)
- Mô phỏng nhanh: `iverilog -o sim rtl/*.v tb/<tb>.v && vvp sim` (trong thư mục class)
- Tổng hợp nhanh (ước lượng): `yosys -p "read_verilog rtl/*.v; synth_xilinx -family xc7 -top <top>; stat"`
- Tổng hợp chính thức (Windows, tại gốc repo): `vivado -mode batch -source vivado/scripts/synth_xc7s25.tcl -tclargs money_top class2_money/rtl vivado/constraints/money_top.xdc impl`
- Class 2, chạy thử nhanh: `python model/du_lieu/make_synthetic.py && python model/huan_luyen/train.py --sources synthetic --epochs 10`
- Class 2, kiểm tra RTL đầy đủ: `bash tb/chay_tb.sh` (trong `class2_money/`)
- Class 1, chuẩn bị dữ liệu: `python model/prepare_cifar4.py`

## Cách làm việc
- Trả lời bằng tiếng Việt.
- Trước khi sửa nhiều file, nêu kế hoạch ngắn.
- Người dùng đang học: giải thích ngắn gọn code mới viết (mỗi khối làm gì), không chỉ đưa code.
- Mỗi phiên làm đúng một việc trong `PLAN.md` của class đang làm (Class 2: `docs/quan_ly/PLAN.md`); xong thì cập nhật checklist.
- Chạy lint + mô phỏng sau khi sửa RTL; chỉ commit khi pass.
- Không commit dataset, checkpoint, file `.vcd`, thư mục build của Vivado.
