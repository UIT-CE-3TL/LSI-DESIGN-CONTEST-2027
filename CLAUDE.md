# CLAUDE.md

Dự án thi LSI Design Contest in Hokkaido 2027 trên board ZERO7 (FPGA Spartan-7 XC7S25). Repo có hai hướng:

| Thư mục | Hướng | Trạng thái |
|---|---|---|
| `class2_money/` | **Hướng chính (từ 10/12/2026).** Class 2: thiết bị đọc tiền Việt Nam cho người khiếm thị | Đã huấn luyện trên dữ liệu thật (D1–D5, chung kết `docs/chung_ket_d5.md`); RTL `money_core` chạy E8 bit-exact; nhật ký `class2_money/docs/NHAT_KY.md` |
| `class1_level2/` | **Dự phòng.** Class 1 Level 2: CNN phân loại ảnh 32×32, 4 lớp (B3c) | Xong phần Python và báo cáo giai đoạn 1 |
| `class2_vehicle/` | **Đã dừng 20/12/2026.** Class 2: đếm và định vị xe kiểu FOMO | Giữ code để tham khảo (`class2_money/` dùng lại quy trình); dữ liệu xe đã xóa khỏi máy |

## Ràng buộc cứng (chung)
- Chip mục tiêu: **AMD Spartan-7 XC7S25CSGA225-1** (part `xc7s25csga225-1`). Mọi thiết kế phải tổng hợp vừa chip này; báo cáo tổng hợp là bắt buộc.
- Công cụ: Vivado ML Standard 2025.2 (chạy trên Windows).
- Board ZERO7 là HAT gắn GPIO 40 chân của Raspberry Pi 5; Pi lo camera và hiển thị.
- Hạn nộp báo cáo cuối và báo cáo tổng hợp: 31/01/2027. Thuyết trình: 05/03/2027.

## Class 2 – `class2_vehicle/` (đã dừng 20/12/2026, chỉ để tham khảo)
- Ảnh xám 96×96 (thử 128 và RGB ở Giai đoạn 1) đi vào mạng, ra lưới 12×12 ô. Mã lớp: 0 nền, 1 ô tô, 2 xe máy, 3 xe buýt, 4 xe tải.
- Mạng F8: 4 conv 3×3 (8-16-32-32 kênh, 3 MaxPool) + head conv 1×1 → 5 kênh; 15.301 tham số, 7.322.112 MAC. Pi đổi ô sáng thành xe (mặc định mỗi ô một xe, `--merge` để gộp ô kề nhau).
- Tên lượt chạy `<arch>_<img><g|c>`, ví dụ `F8_96g`. Tham số cho RTL ở `class2_vehicle/model/export_<run>/`.
- Cổng quyết định 21/12/2026: F1 float ô tô + xe máy, góc trên cao ≥ 0,7 thì đi tiếp (xem `class2_vehicle/docs/LO_TRINH.md`).
- Tài liệu: `docs/LO_TRINH.md`, `docs/PLAN.md` (đánh dấu `[x]`), `docs/NHAT_KY.md` (ghi quyết định/kết quả theo ngày), `docs/model_spec.md`, `docs/DU_LIEU.md`, `docs/VIDEO_VA_GAN_NHAN.md`, `docs/DEMO.md`, `docs/EMAIL_MAU.md`, `docs/HUONG_DAN_MAY_BAN.md`, `docs/GIAI_THICH_CODE.md` (tự sinh), giao thức SPI ở `pi/spi_link.py`.
- Dữ liệu: nguồn chính là video Việt Nam nhìn từ trên cao giống cảnh demo; nguồn tên `test_...` chỉ dùng để chấm (tập test cho cổng 21/12).

## Class 2 hướng chính – `class2_money/` (đọc tiền Việt Nam)
- Chế độ 1 (làm trước): giơ một tờ → đọc mệnh giá. Chế độ 2: trải nhiều tờ → đọc từng loại và tổng. Âm thanh tiếng Việt ghi sẵn; không cần điện thoại.
- Mã lớp đề xuất: 0 nền (im lặng), 1 → 9 là 1.000, 2.000, 5.000, 10.000, 20.000, 50.000, 100.000, 200.000, 500.000 đồng.
- Mạng `M8` (phân loại): ảnh màu 64×64, conv 8-16-32-32 + 4 MaxPool + Linear 512→10; 20.410 tham số, 3.838.976 MAC. Mạng `L8` (tìm tờ, chế độ 2): FOMO như F8, ảnh xám 96×96, lưới 12×12, 3 lớp nền/thân tờ/tâm tờ. Hai mạng dùng chung một lõi trên FPGA.
- An toàn: đọc sai nguy hiểm hơn không đọc; ngưỡng margin (logit nhất − nhì) + bỏ phiếu K/N khung; chế độ 2 chỉ đọc tổng khi mọi tờ đều chắc.
- Lượng tử hóa: INT8 như cả repo; thử INT4 (trọng số −7..7, QAT), chỉ dùng nếu giảm ≤ 1 điểm % và không tăng tỉ lệ đọc sai.
- Dữ liệu tự quay ở `data/class2_money/` (không commit). Chia train/val/test **theo từng tờ và từng buổi quay**; tập test chỉ là ảnh thật.
- Tên lượt chạy `<arch>_<img><g|c>[_tag]`, ví dụ `M8_64c`; QAT: `M8_64c_q8`, `M8_64c_w4`, `M8_64c_w4f8` (conv1, fc int8); PTQ int4 ghi vào `export_M8_64c_ptq4/`; chế độ 2: `L8_96g`. Lệnh chạy trong `class2_money/`.
- Chạy thử nhanh: `python model/make_synthetic.py && python model/train.py --sources synthetic --epochs 10`. Dữ liệu giả `synthetic.npz` tự bị bỏ qua khi đã có nguồn thật. Ngưỡng bỏ phiếu chọn trên val bằng `model/chon_nguong.py` → `export_<run>/nguong.json`.
- Không sửa `class1_level2/`, `class2_vehicle/` khi làm đề tài này: script cần sửa thì chép sang `class2_money/model/` (ghi "dựa trên ..."); script dùng nguyên được thì gọi thẳng (ví dụ `../class2_vehicle/model/extract_frames.py`).
- Tài liệu học kiểu class1: `documentation/` (README mục lục, 01–11; `08_CHAY_TU_A_DEN_Z.md` là hướng dẫn chạy). Tài liệu thiết kế: `docs/TONG_QUAN.md` (đọc đầu tiên, có điểm cần chốt, câu hỏi giám khảo, mục 10 tiến độ), `docs/DU_LIEU.md`, `docs/model_spec.md`, `docs/PHAN_CUNG.md`, `docs/HUAN_LUYEN_DANH_GIA.md`, `docs/CAU_TRUC_CODE.md`, `docs/HUONG_DAN_MAY_BAN.md`, `docs/DEMO.md`, `docs/PLAN.md`, `docs/NHAT_KY.md`.

## Class 1 – `class1_level2/`
- Đầu vào ảnh 32×32 RGB; 4 lớp theo thứ tự chỉ số: 0 cat, 1 dog, 2 deer, 3 horse.
- **Mô hình chọn: `B3c_c4x4_128+cinic_ft`** (`config.CONTEST_ARCH`; conv1 int16). Tham số cho RTL ở `class1_level2/model/export_B3c_c4x4_128+cinic_ft/`. `config.CHOSEN_ARCH` (= B) chỉ là mặc định của script khi học theo hướng dẫn.
- Tài liệu: `docs/PLAN.md`, `docs/HuongDan_MoHinh_CNN_Python.docx`, `docs/model_spec.md`, `docs/KIEM_CHUNG.md` + `model/kiem_chung.py` (bảng tự sinh `docs/so_sanh_5_mo_hinh.md`, không sửa tay), `docs/GIAI_THICH_CODE_PYTHON.md`.

## Tài liệu chung (gốc repo)
- `docs/hardware.md`: tài nguyên XC7S25 (14.600 LUT, 80 DSP, 1.620 Kb BRAM), bảng chân ZERO7 (clock 20 MHz ở B13).
- `docs/cnn23_reference.md`: lý thuyết CNN của cuộc thi lần 23 (đề yêu cầu tham khảo).
- `docs/SETUP.md`: vị trí phần mềm, đường dẫn, checklist cài đặt (cập nhật khi môi trường thay đổi).
- `docs/README.md`: link tài liệu cuộc thi.

## Môi trường
- Ubuntu WSL2 (ổ ảo đặt trên ổ D: từ 08/12/2026), user `ngoc_thang`, repo ở `~/projects/lsi-design-contest-2027`, venv `~/eda-venv` (PyTorch bản CPU).
- GitHub: `https://github.com/UIT-CE-3TL/LSI-DESIGN-CONTEST-2027`.
- Dữ liệu ở `data/` của gốc repo, dùng chung (`data/cifar4.npz`, `data/cinic4_extra.npz` cho Class 1; `data/class2/*.npz` cho Class 2). Không commit.

## Quy ước code
- RTL: Verilog-2001, một module mỗi file, tên file = tên module.
- Reset đồng bộ, tích cực mức thấp `rst_n`; clock tên `clk`.
- Số học fixed-point; ghi rõ định dạng trong comment đầu module.
- Mỗi module RTL có testbench trong `tb/` của class tương ứng, so sánh với mô hình Python tham chiếu trong `model/` của class đó.
- Python: PEP 8, dùng `pathlib`. **Chạy script trong thư mục của class** (`cd class1_level2` hoặc `cd class2_vehicle`, rồi `python model/<script>.py`).
- Mô hình chỉ dùng Conv 3×3, ReLU, MaxPool 2×2, Linear (head conv 1×1 của Class 2 tính là một Linear dùng chung cho mọi ô); phần cứng lấy argmax.
- Cố định seed để kết quả lặp lại được; kết quả thử nghiệm ghi vào `model/results.md` của class đó.
- Lượng tử hóa: int8 trọng số (conv1 có thể int16), uint8 activation, int32 bias/accumulator, thang lũy thừa của 2. `model/golden_int.py` của mỗi class là chuẩn bit-exact cho RTL.

## Lệnh hay dùng
- Lint: `verilator --lint-only -Wall rtl/<file>.v` (trong thư mục class)
- Mô phỏng nhanh: `iverilog -o sim rtl/*.v tb/<tb>.v && vvp sim` (trong thư mục class)
- Tổng hợp nhanh (ước lượng): `yosys -p "read_verilog rtl/*.v; synth_xilinx -family xc7 -top <top>; stat"`
- Tổng hợp chính thức (Windows, tại gốc repo): `vivado -mode batch -source vivado/scripts/synth_xc7s25.tcl -tclargs <top> <class>/rtl`
- Class 2, chạy thử nhanh: `python model/make_synthetic.py && python model/train.py --sources synthetic --epochs 10`
- Class 1, chuẩn bị dữ liệu: `python model/prepare_cifar4.py`

## Cách làm việc
- Trả lời bằng tiếng Việt.
- Trước khi sửa nhiều file, nêu kế hoạch ngắn.
- Người dùng đang học: giải thích ngắn gọn code mới viết (mỗi khối làm gì), không chỉ đưa code.
- Mỗi phiên làm đúng một việc trong `PLAN.md` của class đang làm; xong thì cập nhật checklist.
- Chạy lint + mô phỏng sau khi sửa RTL; chỉ commit khi pass.
- Không commit dataset, checkpoint, file `.vcd`, thư mục build của Vivado.
