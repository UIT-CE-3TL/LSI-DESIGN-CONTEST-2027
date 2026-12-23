# LSI Design Contest in Hokkaido 2027 — ZERO7 (Spartan-7 XC7S25)

Hardware CNN designs for the 30th LSI Design Contest in Hokkaido, targeting **AMD Spartan-7 XC7S25CSGA225-1** on the Gigafirm **ZERO7** board (Raspberry Pi 5 HAT).

> Thiết kế phần cứng CNN cho LSI Design Contest 2027 trên board ZERO7. Hướng chính là **Class 2: thiết bị đọc tiền Việt Nam cho người khiếm thị** (`class2_money/`). Hướng dự phòng là **Class 1 Level 2: phân loại ảnh 32×32**. Hướng **đếm xe** (`class2_vehicle/`) **đã dừng hẳn từ 20/12/2026**; code giữ lại để tham khảo, dữ liệu xe đã xóa khỏi máy.

## Các hướng

Hướng chính là [Class 2 – đọc tiền Việt Nam](class2_money/README.md) (mục bên dưới). Bảng này giữ lại để so sánh hai hướng cũ.

| | [Class 2 – đếm và định vị xe](class2_vehicle/README.md) (**đã dừng 20/12/2026**) | [Class 1 Level 2 – phân loại ảnh](class1_level2/README.md) (dự phòng) |
|---|---|---|
| Bài toán | Ảnh xám 96×96 → lưới 12×12 ô, mỗi ô: nền / ô tô / xe máy / xe buýt / xe tải; Pi đổi ô ra xe và đếm | Ảnh 32×32 RGB → 4 lớp cat, dog, deer, horse |
| Mạng | F8: 4 conv 3×3 + head conv 1×1, 15.301 tham số, 7,3 triệu MAC | B3c: 4 conv + FC, 105.636 tham số, 4,0 triệu MAC |
| Trạng thái | Dừng 20/12/2026. Code Python Giai đoạn 1–2 và phần mềm Pi giữ lại; quy trình lượng tử hóa, golden, SPI đã dùng lại cho `class2_money/` | Xong phần Python (số nguyên 87,60%) và báo cáo giai đoạn 1 |
| Bắt đầu | [`class2_vehicle/docs/HUONG_DAN_MAY_BAN.md`](class2_vehicle/docs/HUONG_DAN_MAY_BAN.md) | [`class1_level2/docs/GIAI_THICH_CODE_PYTHON.md`](class1_level2/docs/GIAI_THICH_CODE_PYTHON.md) |

## Hướng chính: đọc tiền Việt Nam cho người khiếm thị (`class2_money/`)

Từ 10/12/2026, nhóm đang cân nhắc một đề tài Class 2 mới: [**thiết bị đọc tiền Việt Nam cho người khiếm thị**](class2_money/README.md). Camera gắn trên áo; giơ một tờ thì thiết bị đọc to mệnh giá, trải nhiều tờ thì đọc từng loại và tổng. CNN nhỏ (`M8`: ảnh màu 64×64 → nền + 9 mệnh giá, 20.410 tham số, 3,8 triệu MAC) chạy trên XC7S25; thử lượng tử hóa INT4 bằng QAT; Pi lo camera, bỏ phiếu nhiều khung và phát âm thanh. Nhóm đồng ý đề tài ngày 10/12; đã có **code Python chế độ 1, phần mềm Pi** và tài liệu học [`class2_money/documentation/`](class2_money/documentation/README.md) (chưa huấn luyện trên dữ liệu thật). Bắt đầu đọc ở [`class2_money/docs/TONG_QUAN.md`](class2_money/docs/TONG_QUAN.md); chạy theo [`class2_money/documentation/08_CHAY_TU_A_DEN_Z.md`](class2_money/documentation/08_CHAY_TU_A_DEN_Z.md).

## Mốc thời gian

| Việc | Hạn |
|---|---|
| Cổng quyết định Class 2 (đi tiếp hay quay về Class 1) | 21/12/2026 |
| Nộp báo cáo cuối + báo cáo tổng hợp (synthesis report) XC7S25CSGA225-1 | **CN 31/01/2027** |
| Thuyết trình (hybrid, 10 phút / tối đa 10 slide + 5 phút Q&A) | **T6 05/03/2027** |

## Cấu trúc thư mục

| Thư mục | Nội dung |
|---|---|
| `class2_vehicle/` | Class 2 đếm xe (**đã dừng 20/12/2026**, chỉ để tham khảo): `model/`, `pi/`, `rtl/`, `tb/`, `docs/` |
| `class1_level2/` | Class 1: `model/`, `documentation/`, `docs/`, `rtl/`, `tb/`, `pi/` |
| `class2_money/` | **Hướng chính**: đọc tiền Việt Nam cho người khiếm thị; `docs/` (thiết kế), `documentation/` (tài liệu học), `model/` và `pi/` (code chế độ 1) |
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
cd class2_vehicle && python model/make_synthetic.py && python model/train.py --sources synthetic --epochs 10
```

## Tạo báo cáo tổng hợp bắt buộc

```bat
:: Tại thư mục gốc repo, trên Windows (Vivado 2025.2)
vivado -mode batch -source vivado/scripts/synth_xc7s25.tcl -tclargs <ten_module_top> <class>/rtl
```

Kết quả nằm trong `reports/` (utilization, timing summary).

## Tài liệu chung

- Chip XC7S25 và board ZERO7: [`docs/hardware.md`](docs/hardware.md)
- Tham khảo CNN lần 23: [`docs/cnn23_reference.md`](docs/cnn23_reference.md)
- Tài liệu cuộc thi: [`docs/README.md`](docs/README.md)
- Môi trường, đường dẫn trên máy, checklist cài đặt: [`docs/SETUP.md`](docs/SETUP.md)
