# LSI Design Contest in Hokkaido 2027 — ZERO7 (Spartan-7 XC7S25)

Hardware CNN designs for the 30th LSI Design Contest in Hokkaido, targeting **AMD Spartan-7 XC7S25CSGA225-1** on the Gigafirm **ZERO7** board (Raspberry Pi 5 HAT).

> Thiết kế phần cứng CNN cho LSI Design Contest 2027 trên board ZERO7. Hướng chính là **Class 2: thiết bị đọc tiền Việt Nam cho người khiếm thị** (`class2_money/`). Hướng dự phòng là **Class 1 Level 2: phân loại ảnh 32×32, 4 lớp động vật** (`class1_level2/`). Từ 23/12/2026 nhóm làm việc trực tiếp trên nhánh `main`.

## Các hướng

| | [Class 2 – đọc tiền Việt Nam](class2_money/README.md) (**hướng chính**) | [Class 1 Level 2 – phân loại ảnh](class1_level2/README.md) (dự phòng) |
|---|---|---|
| Bài toán | Ảnh màu 64×64 cắt giữa khung camera → nền + 9 mệnh giá (1.000 → 500.000 đồng); Pi bỏ phiếu nhiều khung và đọc to bằng tiếng Việt | Ảnh 32×32 RGB → 4 lớp cat, dog, deer, horse |
| Mạng | `M16_64c_ck5_s2_w4f8`: 4 conv 3×3 (16-32-64-64) + Linear 1024→10, 70.762 tham số, 13,6 triệu MAC; trọng số INT4 (conv2–4), INT8 (conv1, fc) | `B3c_c4x4_128+cinic_ft`: 4 conv + FC, 105.636 tham số, 4,0 triệu MAC |
| Trạng thái | Python + an toàn xong; RTL khớp golden từng bit (20/20 ảnh, cả qua SPI); Vivado route đạt timing 20 MHz; có bitstream, **chưa nạp board** | Xong phần Python (số nguyên 87,60%) và báo cáo giai đoạn 1 |
| Bắt đầu | [`class2_money/documentation/00_HUONG_DAN_TOAN_BO.md`](class2_money/documentation/00_HUONG_DAN_TOAN_BO.md) | [`class1_level2/docs/GIAI_THICH_CODE_PYTHON.md`](class1_level2/docs/GIAI_THICH_CODE_PYTHON.md) |

Báo cáo thầy ngày 25/12/2026: lộ trình chuẩn bị ở [`class2_money/docs/huong_dan/LO_TRINH_BAO_CAO_THAY_2512.md`](class2_money/docs/huong_dan/LO_TRINH_BAO_CAO_THAY_2512.md).

## Mốc thời gian

| Việc | Hạn |
|---|---|
| Nộp báo cáo cuối + báo cáo tổng hợp (synthesis report) XC7S25CSGA225-1 | **CN 31/01/2027** |
| Thuyết trình (hybrid, 10 phút / tối đa 10 slide + 5 phút Q&A) | **T6 05/03/2027** |

## Cấu trúc thư mục

| Thư mục | Nội dung |
|---|---|
| `class1_level2/` | Class 1: `model/`, `documentation/`, `docs/`, `rtl/`, `tb/`, `pi/` |
| `class2_money/` | **Hướng chính**: đọc tiền Việt Nam cho người khiếm thị; `model/` (Python), `rtl/` + `tb/` (Verilog), `pi/`, `reports/`, `docs/` (thiết kế, nhật ký), `documentation/` (tài liệu học) |
| `docs/` | Tài liệu chung: chip và board, CNN lần 23, môi trường cài đặt, link tài liệu cuộc thi |
| `vivado/` | Script tổng hợp cho XC7S25, file ràng buộc (`.xdc`) |
| `reports/` | Báo cáo tổng hợp xuất từ Vivado (dùng để nộp) |
| `data/` | Dữ liệu dùng chung cho hai hướng (không commit) |

## Môi trường

- Vivado ML Standard **2025.2** (Windows), part `xc7s25csga225-1`
- WSL2 Ubuntu: Icarus Verilog, Verilator, Yosys, GTKWave, cocotb
- Python: xem `requirements.txt`

```bash
# Trong Ubuntu (WSL2)
source ~/eda-venv/bin/activate
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
cd class2_money && python model/make_synthetic.py && python model/train.py --sources synthetic --epochs 10
```

## Tạo báo cáo tổng hợp bắt buộc

```bat
:: Tại thư mục gốc repo, trên Windows (Vivado 2025.2)
vivado -mode batch -source vivado/scripts/synth_xc7s25.tcl -tclargs money_top class2_money/rtl vivado/constraints/money_top.xdc impl
```

Kết quả nằm trong `reports/` (utilization, timing summary).

## Tài liệu chung

- Chip XC7S25 và board ZERO7: [`docs/hardware.md`](docs/hardware.md)
- Tham khảo CNN lần 23: [`docs/cnn23_reference.md`](docs/cnn23_reference.md)
- Tài liệu cuộc thi: [`docs/README.md`](docs/README.md)
- Môi trường, đường dẫn trên máy, checklist cài đặt: [`docs/SETUP.md`](docs/SETUP.md)
