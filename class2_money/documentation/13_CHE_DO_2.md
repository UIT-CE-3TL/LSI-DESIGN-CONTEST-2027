# 13 – Chế độ 2: nhiều tờ, tính tổng

← [12_SO_SANH_KIEN_TRUC.md](12_SO_SANH_KIEN_TRUC.md) · [Mục lục](README.md) · [14_LO_TRINH_PHAN_CUNG.md](14_LO_TRINH_PHAN_CUNG.md) →

Người dùng trải vài tờ trước camera; thiết bị đọc "hai tờ năm mươi nghìn, một tờ mười nghìn, tổng một trăm mười nghìn đồng".
Thiết kế chọn phương án **C** ở [`../docs/thiet_ke/model_spec.md`](../docs/thiet_ke/model_spec.md) mục 4: **bộ tìm tờ `L8`** chỉ ra tâm và cỡ từng tờ,
Pi cắt từng tờ, **bộ phân loại** của chế độ 1 đọc từng tờ. Hai mạng chạy trên cùng một lõi FPGA (chỉ khác bảng trọng số).

```
khung camera ──cắt vuông, thu 96×96──► L8 (FPGA) ──lưới 12×12: nền/thân/tâm──► Pi: gộp ô tâm → danh sách tờ (tâm, cạnh)
     │                                                                                  │
     └──────────── cắt từng tờ ở độ phân giải gốc, thu 96 → 64 (preprocess) ◄───────────┘
                                 │
                                 ▼ bộ phân loại (FPGA), mỗi tờ một lần ──► (lớp, margin) từng tờ ──► luật an toàn ──► tổng
```

## 1. File và lệnh

| File | Làm gì | Lệnh (trong `class2_money/`) |
|---|---|---|
| `model/du_lieu/prepare_multi.py` | Ảnh có khung bao của 2 bộ Roboflow → `data/class2_money/multi/<bộ>.npz` (ảnh 96×96, khung bao, đường dẫn ảnh gốc). **Cùng cách chia nhóm, chia tập với `prepare_public.py`**: ảnh nằm ở val/test của bộ tìm tờ thì các tờ cắt từ nó cũng nằm ở val/test của bộ phân loại | `python model/du_lieu/prepare_multi.py` |
| `model/du_lieu/make_composite.py` | 3.000 ảnh ghép: dán 1–5 tờ (cắt từ ảnh train) lên ảnh nền thật (train). **Chỉ để huấn luyện** | `python model/du_lieu/make_composite.py` |
| `model/che_do_2/finder.py` | Bộ tìm tờ `L8`: `train`, `eval`, `quantize` (int8, khớp từng bit), `show` (vẽ kết quả) | `python model/che_do_2/finder.py train` |
| `model/che_do_2/doc_tong.py` | Trọn chuỗi chế độ 2 trên ảnh thật, ra tỉ lệ đọc đúng / **sai** tổng / từ chối | `python model/che_do_2/doc_tong.py --finder L8_96g --clf <mạng chốt>` |

## 2. Bộ tìm tờ `L8`

**[Lý thuyết]** Giống FOMO của `class2_vehicle/` (F8): không vẽ khung bao như YOLO, chỉ chia ảnh thành lưới và hỏi "ô này có phải tâm
một tờ không". Rẻ hơn nhiều, hợp FPGA nhỏ.

**[Dự án]**
- Mạng: conv 3×3 8P-16P-32P-32 (giống thân F8) + conv 1×1 (`head`) 32 → 3 kênh cho từng ô. Ảnh 96×96 qua 3 lần pool còn 12×12.
  Mặc định ảnh **xám** (`L8_96g`, 9.216 byte qua SPI); thử ảnh màu bằng `--color`.
- Nhãn mỗi ô (tạo lúc huấn luyện từ khung bao, `finder.grid_label`): **0 nền**; **1 thân tờ** khi tâm ô nằm trong khung bao đã thu còn
  80% (tránh lấn sang tờ bên cạnh); **2 tâm tờ** là ô chứa tâm khung bao.
- Loss: cross-entropy có trọng số (nền 1, thân 1,5, tâm 6) vì ô tâm rất hiếm (mỗi tờ đúng 1 ô).
- Tăng cường: xoay 0/90/180/270 độ (tiền nằm hướng nào cũng được), sáng/tối, tương phản, mờ, nhiễu. **Không lật gương.**
- Hậu xử lý (`finder.detect`, chỉ cần NumPy để Pi dùng): các ô tâm kề nhau (8 hướng) là một tờ; mỗi ô thân/tâm được gán cho tâm
  gần nhất; cạnh tờ ≈ √(số ô) × 8 / 0,8. Hệ số đổi sang ô cắt cho bộ phân loại được **hiệu chuẩn trên val** (`doc_tong.calibrate`).
- Chấm (`finder.py eval`): ghép tâm dự đoán với tâm thật cách nhau ≤ max(1,5 ô; 30% cạnh dài tờ) → P, R, F1; và tỉ lệ ảnh **đếm đúng
  số tờ** (chỉ số quan trọng hơn cho việc tính tổng).
- Số nguyên: `finder.py quantize` gộp BN, chọn thang lũy thừa 2, int8, kiểm tra `golden_int.py` khớp từng bit với PyTorch, ghi
  `export_L8_96g/qparams.npz`. `golden_int.py` có thêm loại tầng `head` (conv 1×1 từng ô); `export.py` ghi `type = 2` trong bảng mô tả tầng.

## 3. Luật an toàn khi đọc tổng

Đọc sai tổng nguy hiểm hơn không đọc (ông A có thể bị thối thiếu mà không biết). `doc_tong.py` (và sau này Pi) chỉ đọc tổng khi **mọi**
tờ tìm được đều "chắc" (lớp ≠ nền, margin ≥ T của bộ phân loại). Có một tờ không chắc → "có tờ chưa rõ, tách ra đưa lại" (**từ chối**).
Không thấy tờ nào → im lặng. Trên Pi, tổng còn phải giống nhau ở K/N khung gần nhất (bỏ phiếu như chế độ 1) mới được đọc.

Chỉ số báo cáo: **đọc đúng tổng**, **đọc sai tổng** (phải gần 0), **từ chối**, **đếm đúng số tờ**, chia theo số tờ trong ảnh.
`--oracle` thay bộ tìm tờ bằng khung bao thật: so hai lần chạy để biết lỗi do tìm tờ hay do phân loại.

## 4. Dữ liệu và giới hạn hiện tại

| Nguồn | Ảnh | Ghi chú |
|---|---|---|
| `multi/monhauvd` (Roboflow, CC BY 4.0) | train 1.870 / val 324 | Phần lớn là 3–5 tờ xếp **thẳng hàng trên bàn**, tờ nhỏ trong khung |
| `multi/hoang1910` (Roboflow, CC BY 4.0) | test 3.086 | Gần như toàn **một tờ cầm tay** (6 ảnh có 2 tờ) → chỉ thử được trường hợp 1 tờ |
| `multi/composite` | train 3.000 | Ảnh ghép, chỉ train |

Chưa có ảnh thật nhiều tờ **cầm tay / trải trên tay** như cảnh dùng thật, và chưa có tập test nhiều tờ khác nguồn. Việc của nhóm:
`../docs/quan_ly/VIEC_CUA_BAN.md` mục 4.1–4.3 (chụp từng tờ trên nền trơn để ghép, chụp ảnh nhiều tờ thật làm test).
Kết quả chạy được ghi ở `../model/results.md` (mục "Bộ tìm tờ …", "Chế độ 2 – …") và [`../docs/quan_ly/NHAT_KY.md`](../docs/quan_ly/NHAT_KY.md).

← [12_SO_SANH_KIEN_TRUC.md](12_SO_SANH_KIEN_TRUC.md) · [Mục lục](README.md) · [14_LO_TRINH_PHAN_CUNG.md](14_LO_TRINH_PHAN_CUNG.md) →
