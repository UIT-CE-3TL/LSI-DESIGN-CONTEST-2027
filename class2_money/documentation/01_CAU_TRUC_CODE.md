# 01 – Cấu trúc source code

← [README.md](README.md) · [Mục lục](README.md) · [02_DU_LIEU.md](02_DU_LIEU.md) →

Dựa trên nhánh `class2-money`, cập nhật 12/12/2026. Chế độ 1 (giơ một tờ) và chế độ 2 (nhiều tờ, tính tổng: các file đánh dấu ◆).

---

## 1. Cây thư mục

```text
class2_money/
├── README.md                 giới thiệu ngắn, link tài liệu
├── docs/                     tài liệu THIẾT KẾ (vì sao chọn như vậy): TONG_QUAN, DU_LIEU, model_spec, PHAN_CUNG, PLAN, NHAT_KY…
├── documentation/            tài liệu HỌC (code làm gì, chạy thế nào) – thư mục này
├── model/                    ★ Python trên laptop
│   ├── config.py             hằng số: đường dẫn, 10 lớp, kích thước ảnh, siêu tham số, ngưỡng mặc định
│   ├── preprocess.py         cắt ô vuông giữa khung, thu nhỏ, đổi xám. Pi dùng CHUNG file này
│   ├── make_synthetic.py     sinh dữ liệu GIẢ (tờ tiền vẽ bằng hình khối) để chạy thử cả quy trình
│   ├── xem_khung.py          xem khung đã trích, đánh dấu khung "không thấy tờ"
│   ├── prepare_single.py     khung ảnh từ video thật -> data/class2_money/single.npz
│   ├── prepare_public.py     4–5 bộ ảnh tiền Việt CÔNG KHAI -> pub_<bộ>.npz (test = bộ hoang1910, khác nguồn)
│   ├── prepare_multi.py    ◆ ảnh nhiều tờ có khung bao -> data/class2_money/multi/<bộ>.npz
│   ├── make_composite.py   ◆ ảnh GHÉP nhiều tờ (chỉ để train bộ tìm tờ)
│   ├── data.py               nạp .npz, chia tập, kiểm tra rò rỉ, tăng cường, bốc mẫu cân bằng
│   ├── net.py                8 họ kiến trúc (config.ARCHS), đếm tham số, MAC, ước lượng thời gian
│   ├── qat.py                gộp BN, làm tròn giả (QAT), chọn thang lũy thừa 2, lượng tử hóa
│   ├── train.py              huấn luyện float, hoặc tinh chỉnh QAT int8/int4
│   ├── bo_phieu.py           thuật toán bỏ phiếu K/N khung. Pi dùng CHUNG file này
│   ├── evaluate.py           chấm theo khung và mô phỏng bỏ phiếu theo video
│   ├── chon_nguong.py        chọn ngưỡng T và K/N trên tập val, vẽ risk–coverage
│   ├── thi_nghiem.py         so sánh 12 biến thể (vòng sang_loc_a / sang_loc_b) -> docs/ket_qua/so_sanh_kien_truc.md
│   ├── finder.py           ◆ bộ tìm tờ L8 (lưới 12×12): train / eval / quantize / show
│   ├── doc_tong.py         ◆ trọn chuỗi chế độ 2: tìm tờ -> cắt -> phân loại -> luật an toàn -> tổng tiền
│   ├── quantize.py           mạng float/QAT -> số nguyên, kiểm tra khớp từng bit
│   ├── golden_int.py         suy luận CHỈ bằng số nguyên (chuẩn cho RTL), chỉ cần NumPy
│   ├── export.py             xuất trọng số .mem, bảng mô tả tầng, vector kiểm thử cho Verilog
│   ├── predict_image.py      thử trên ảnh chụp bất kỳ
│   ├── report.py             ghi/thay một mục trong results.md
│   ├── figures/              hình cho báo cáo (commit)
│   ├── results.md            kết quả, do script tự ghi (commit)
│   ├── checkpoints/          [KHÔNG commit] trọng số float .pt
│   ├── export_<run>/         tham số số nguyên của một lượt chạy (commit bản được chọn)
│   └── out/                  [KHÔNG commit] ảnh đã vẽ kết quả
├── pi/                       ★ Python trên Raspberry Pi 5
│   ├── money_reader.py       chương trình chính: camera -> CNN -> bỏ phiếu -> loa
│   ├── chuyen_dong.py        phát hiện chuyển động (trạng thái CHỜ)
│   ├── doc_so.py             số tiền -> từ tiếng Việt ("một trăm mười nghìn đồng")
│   ├── am_thanh.py           ghép file .wav từng từ và phát bằng aplay
│   └── spi_link.py           giao thức SPI với FPGA
├── rtl/, tb/                 Verilog và testbench (chưa có, xem ../docs/thiet_ke/PHAN_CUNG.md)
data/class2_money/            [KHÔNG commit, ở gốc repo] video, khung, .npz, âm thanh
```

## 2. Đường đi của dữ liệu

```text
 video .mp4 ──extract_frames──> khung .jpg ──xem_khung──> khong_co_to.txt
                                     │
                                     └──prepare_single──> single.npz ─┐
 (hoặc) make_synthetic ─────────────────────────────> synthetic.npz ─┤
                                                                      ▼
                       data.py (chia tập, tăng cường) ──> train.py (float) ──> checkpoints/M8_64c.pt
                                                                      │
                                       train.py --qat (tùy chọn) ─────┤
                                                                      ▼
                                quantize.py ──> export_<run>/qparams.npz ──> golden_int.py (kiểm tra)
                                                                      │
                     chon_nguong.py ──> export_<run>/nguong.json      ├──> export.py ──> weights/*.mem, testvec/ (RTL)
                                                                      ▼
                                            pi/money_reader.py (golden hoặc spi) ──> loa
```

## 3. Bảng liên kết: công đoạn → file Python

| Công đoạn | File | Làm gì | Ra |
|---|---|---|---|
| Dữ liệu giả để chạy thử | `make_synthetic.py` | vẽ "tờ tiền" hình khối, 16 khung mỗi video, 4 buổi | `data/class2_money/synthetic.npz`, `synthetic_png/` |
| Trích khung video thật | `xu_ly_video.py` | cắt vuông giữa, bỏ khung mờ | `frames/<buổi>/*.jpg` |
| Đánh dấu khung trống | `xem_khung.py` | phím `x` | `khong_co_to.txt` |
| Gom thành .npz | `prepare_single.py` | đọc nhãn từ tên video, chia tập theo tờ và buổi | `single.npz`, `split.csv` |
| Xem dữ liệu | `data.py` | thống kê, kiểm tra rò rỉ, ảnh tăng cường mẫu | (màn hình), `figures/tang_cuong_mau.png` |
| Xem mạng | `net.py` | bảng tầng, tham số, MAC, thời gian | (màn hình) |
| Huấn luyện | `train.py` | float hoặc QAT | `checkpoints/<run>.pt`, `figures/train_<run>.png`, mục trong `results.md` |
| So biến thể | `thi_nghiem.py` | gọi `train.py` nhiều lần, chấm val | bảng trong `results.md` |
| Chấm | `evaluate.py` | theo khung + mô phỏng bỏ phiếu theo video | bảng, ma trận nhầm lẫn |
| Chọn ngưỡng | `chon_nguong.py` | dò (T, K, N) trên val | `export_<run>/nguong.json`, `figures/risk_coverage_<run>.png` |
| Lượng tử hóa | `quantize.py` | float/QAT -> int8/int4, so khớp bit | `export_<run>/qparams.npz`, `qparams.json` |
| Golden | `golden_int.py` | suy luận số nguyên, in khoảng giá trị từng tầng | (màn hình) |
| Xuất cho RTL | `export.py` | `.mem`, bảng mô tả tầng, vector kiểm thử | `export_<run>/weights/`, `testvec/`, `README.md` |
| Thử ảnh bất kỳ | `predict_image.py` | in mệnh giá + margin, vẽ lên ảnh | `model/out/` |
| Chạy trên Pi | `pi/money_reader.py` | camera/video/thư mục ảnh -> loa | (âm thanh), log CSV |

## 4. Ai import ai

```text
config ◄── mọi file
preprocess ◄── data, prepare_single, predict_image, money_reader, golden_int (chỉ khi ảnh xám)
data ◄── train, evaluate, quantize, chon_nguong, export, thi_nghiem, predict_image
net ◄── train, evaluate, thi_nghiem
qat ◄── train, quantize, evaluate (nạp checkpoint QAT)
golden_int ◄── evaluate, quantize, chon_nguong, export, predict_image, money_reader
bo_phieu ◄── evaluate, money_reader
report ◄── train, evaluate, quantize, chon_nguong, thi_nghiem
```

Hai điểm quan trọng:

- **Pi không cần PyTorch.** `golden_int.py`, `preprocess.py`, `bo_phieu.py` chỉ dùng NumPy/Pillow/thư viện chuẩn. `evaluate.py` và
  `data.py` chỉ import PyTorch khi cần (bên trong hàm), nên `money_reader.py --backend golden` chạy được trên Pi.
- **Pi và laptop dùng chung code.** Pi gọi đúng `preprocess.prepare_input` và `bo_phieu.BoPhieu` mà lúc chấm điểm đã dùng. Vì vậy
  con số đo trên laptop phản ánh đúng hành vi của thiết bị.

## 5. Tên lượt chạy

`<kiến trúc>_<cạnh ảnh><g|c>[_hậu tố]`, giống `class2_vehicle/`:

| Lệnh | Tên lượt |
|---|---|
| `python model/huan_luyen/train.py` | `M8_64c` (M8, 64×64, **c**olor) |
| `python model/huan_luyen/train.py --gray` | `M8_64g` (**g**ray) |
| `python model/huan_luyen/train.py --arch M16 --img 64` | `M16_64c` |
| `python model/huan_luyen/train.py --qat --wbits 8 --from M8_64c` | `M8_64c_q8` |
| `python model/huan_luyen/train.py --qat --wbits 4 --from M8_64c` | `M8_64c_w4` |
| `python model/huan_luyen/train.py --qat --wbits 4 --first-last 8 --from M8_64c` | `M8_64c_w4f8` (conv1 và fc giữ int8) |
| `python model/luong_tu/quantize.py --run M8_64c --wbits 4` (lượng tử hóa thẳng) | ghi vào `export_M8_64c_ptq4/` |

## 6. Commit gì, không commit gì

| Commit | Không commit |
|---|---|
| Code, tài liệu, `model/results.md`, `figures/so_do/*.png` | `data/` (video, khung, `.npz`, âm thanh) |
| `model/exports/export_<run>/` của mô hình được chọn (vài chục KB) | `model/checkpoints/`, `model/out/`, `pi/captures/`, `pi/log*.csv` |

Các thư mục bên phải đã có trong `.gitignore`.

---

← [README.md](README.md) · [Mục lục](README.md) · [02_DU_LIEU.md](02_DU_LIEU.md) →
