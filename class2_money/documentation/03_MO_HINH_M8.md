# 03 – Mạng `M8`: từng tầng tính gì

← [02_DU_LIEU.md](02_DU_LIEU.md) · [Mục lục](README.md) · [04_HUAN_LUYEN.md](04_HUAN_LUYEN.md) →

Code: `model/chung/net.py`. Lý do chọn kích thước: `../docs/thiet_ke/model_spec.md`.

---

## 1. Hình dạng mạng

```text
ảnh 64×64×3 (uint8, x = pixel/256)
  │ conv1 3×3, 3→8 kênh   + BN + ReLU + MaxPool 2×2   → 32×32×8
  │ conv2 3×3, 8→16       + BN + ReLU + MaxPool       → 16×16×16
  │ conv3 3×3, 16→32      + BN + ReLU + MaxPool       → 8×8×32
  │ conv4 3×3, 32→32      + BN + ReLU + MaxPool       → 4×4×32
  │ trải phẳng theo thứ tự (kênh, hàng, cột)          → 512 số
  │ Linear 512→10                                     → 10 logit
  ▼
lớp = argmax(logit);   margin = logit lớn nhất − logit lớn nhì
```

Chỉ dùng 4 loại phép tính mà cả repo cho phép: Conv 3×3, ReLU, MaxPool 2×2, Linear. Không có softmax trên phần cứng: argmax của logit
cũng là argmax của xác suất, và margin đo trực tiếp trên logit.

**[Dự án]** `MoneyNet` trong `net.py` tạo 4 khối `Conv2d(bias=False) → BatchNorm2d → ReLU → MaxPool2d(2)` rồi `Linear`. Conv không có bias
vì BN đã có; lúc lượng tử hóa, BN được gộp vào conv và sinh ra bias (xem chương 06).

## 2. Bảng tham số và MAC

In bằng `python model/chung/net.py` (chạy được cả khi chưa cài PyTorch):

```text
M8, ảnh 64x64 màu -> 10 logit
  tầng     vào   ra  cạnh   tham số          MAC
  conv1      3    8    64       224      884,736
  conv2      8   16    32     1,168    1,179,648
  conv3     16   32    16     4,640    1,179,648
  conv4     32   32     8     9,248      589,824
  fc       512   10     4     5,130        5,120
  tổng                       20,410    3,838,976
  thời gian tính cận dưới @20 MHz, 32 làn MAC: 6.0 ms
  ảnh vào 12,288 byte -> SPI 5 MHz khoảng 19.7 ms
```

### Tính tay hai dòng

**conv1** (ảnh vào 64×64, 3 kênh, ra 8 kênh, kernel 3×3, padding 1 nên ảnh ra vẫn 64×64 trước pool):

- Tham số (sau gộp BN, có bias): 3 × 8 × 9 + 8 = 216 + 8 = **224**.
- MAC: mỗi điểm ảnh ra cần 3 × 9 = 27 phép nhân-cộng, có 64 × 64 × 8 = 32.768 điểm ra → 32.768 × 27 = **884.736**.

**fc**: sau 4 lần MaxPool, cạnh ảnh 64 / 2⁴ = 4, nên có 32 × 4 × 4 = 512 số vào.

- Tham số: 512 × 10 + 10 = **5.130**.
- MAC: 512 × 10 = **5.120**.

### Thời gian và SPI

- "Cận dưới" = MAC ÷ số làn MAC ÷ 20 MHz = 3.838.976 ÷ 32 ÷ 20.000.000 ≈ 6,0 ms. Thời gian thật sẽ lâu hơn (nạp dữ liệu, chờ đường
  ống); con số thật phải đo bằng bộ đếm chu kỳ trên FPGA.
- Ảnh vào 64 × 64 × 3 = 12.288 byte. Ở SPI 5 MHz: 12.288 × 8 ÷ 5.000.000 ≈ 19,7 ms. **Truyền ảnh lâu hơn tính.** Đây là lý do có lệnh
  ảnh xám và thử ảnh 48×48 trong thí nghiệm.

## 3. Các biến thể trong `thi_nghiem.py`

Số lấy từ `python model/chung/net.py --arch … --img … [--gray]`:

| Lượt | Ảnh vào | Tham số | MAC | Cận dưới @32 làn | SPI 5 MHz |
|---|---|---|---|---|---|
| `M8_64c` (mặc định) | 64×64 màu | 20.410 | 3.838.976 | 6,0 ms | 19,7 ms |
| `M8_64g` | 64×64 xám | 20.266 | 3.249.152 | 5,1 ms | 6,6 ms |
| `M8_48c` | 48×48 màu | 18.170 | 2.159.424 | 3,4 ms | 11,1 ms |
| `M8_96c` | 96×96 màu | 26.810 | 8.637.696 | 13,5 ms | 44,2 ms |
| `M16_64c` | 64×64 màu | 70.762 | 13.576.192 | 21,2 ms | 19,7 ms |

Cách chọn (`../docs/thiet_ke/model_spec.md` mục 2): ít đọc sai nhất trước, rồi độ chính xác, rồi ít MAC. Ảnh xám rẻ hơn nhiều về SPI nhưng có
thể mất phân biệt 20.000 / 500.000 (hai tờ phân biệt chủ yếu bằng màu): chỉ thí nghiệm mới trả lời được.

## 4. Bộ nhớ trên FPGA (ước lượng)

| Thứ | Kích thước |
|---|---|
| Trọng số int8 | 20.312 byte (int4: khoảng một nửa) |
| Bias int32 | 98 số × 4 byte = 392 byte |
| Ảnh vào | 12.288 byte |
| Đầu ra conv1 sau pool | 32 × 32 × 8 = 8.192 byte |

Đều nhỏ so với khoảng 202 KB BRAM của XC7S25 (`docs/hardware.md`). Cách sắp xếp bộ nhớ cụ thể do phần RTL quyết định.

## 5. So với mạng xe `F8` (`class2_vehicle/`)

| | `F8` (đếm xe) | `M8` (đọc tiền) |
|---|---|---|
| Ảnh vào | 96×96 xám | 64×64 màu |
| Kênh conv | 8-16-32-32 | 8-16-32-32 |
| MaxPool | 3 | 4 |
| Đầu ra | lưới 12×12 × 5 lớp (conv 1×1) | 10 logit (Linear) |
| Tham số / MAC | 15.301 / 7.322.112 | 20.410 / 3.838.976 |

Cùng bộ kênh, nên **một lõi conv** trên FPGA có thể chạy cả hai mạng nếu đọc bảng mô tả tầng (chương 06). Chế độ 2 dự định dùng
điều này: mạng `L8` (giống `F8`) tìm tờ, `M8` đọc từng tờ.

---

← [02_DU_LIEU.md](02_DU_LIEU.md) · [Mục lục](README.md) · [04_HUAN_LUYEN.md](04_HUAN_LUYEN.md) →
