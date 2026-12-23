# 06 – Lượng tử hóa và chuẩn bị cho phần cứng

← [05_BO_PHIEU_AN_TOAN.md](05_BO_PHIEU_AN_TOAN.md) · [Mục lục](README.md) · [07_DANH_GIA.md](07_DANH_GIA.md) →

Code: `model/chung/qat.py`, `model/luong_tu/quantize.py`, `model/chung/golden_int.py`, `model/luong_tu/export.py`. Thiết kế phần cứng: `../docs/thiet_ke/PHAN_CUNG.md`.

---

## 1. Vì sao phải lượng tử hóa

FPGA XC7S25 chỉ có 80 khối DSP và không có bộ tính số thực. Mạng phải chạy bằng **số nguyên nhỏ**: trọng số int8 (hoặc int4),
activation uint8, cộng dồn int32. Mọi phép "chia" đều là **dịch bit** (thang lũy thừa của 2), không cần bộ chia.

## 2. Số fixed-point

Một số thực v được lưu bằng số nguyên q với v ≈ q × 2^(−f), f là số bit phần lẻ.

| Đại lượng | Kiểu | f | Ví dụ |
|---|---|---|---|
| Ảnh vào | uint8 0..255 | 8 | pixel 200 → v = 200/256 = 0,78 |
| Trọng số | int8 −127..127 (int4: −7..7) | `fw`, riêng từng tầng | fw = 7: q = 45 → v = 0,35 |
| Bias | int32 | f_in + fw | cùng thang với tổng tích lũy |
| Activation | uint8 0..255 | `f_out`, riêng từng tầng | f_out = 4: q = 40 → v = 2,5 |
| Logit | int32 | f_logit = f_in + fw của tầng fc | |

## 3. Một tầng conv bằng số nguyên

```text
acc = Σ W[o,c,ky,kx] × x[c, h+ky−1, w+kx−1] + b[o]          (int32; thang f_acc = f_in + fw)
y   = (acc + 2^(s−1)) >> s                                  (s = f_acc − f_out: đổi về thang f_out, làm tròn)
y   = min(max(y, 0), 255)                                   (ReLU và bão hòa 8 bit trong MỘT bước)
y   = max của từng ô 2×2                                    (MaxPool)
```

Tầng fc: `logit[k] = Σ W[k,i] × x[i] + b[k]`, x trải phẳng theo (kênh, hàng, cột). Không dịch, không ReLU.

Kết quả: `lớp = argmax(logit)` (bằng điểm lấy chỉ số nhỏ hơn), `margin = logit lớn nhất − logit lớn nhì` (int32).

**Ví dụ tính tay** (số giả định để minh họa): f_in = 8, fw = 7 → f_acc = 15; f_out = 4 → s = 11. Nếu acc = 23.000 thì
y = (23.000 + 1.024) >> 11 = 24.024 >> 11 = 11 (vì 11 × 2.048 = 22.528 ≤ 24.024 < 24.576). Kiểm tra bằng số thực: 23.000 / 2^15 = 0,702;
0,702 × 2^4 = 11,2 → làm tròn 11. Khớp.

## 4. Các bước trong `quantize.py`

```text
mạng float (M8_64c)                       mạng QAT (M8_64c_w4)
  │ gộp BN: W' = k·W, b' = k·(b − μ) + β       │ (đã gộp BN và có thang cố định từ lúc QAT)
  │ hiệu chuẩn 1.000 ảnh train                 │
  │ chọn fw, f_out (như chương 04 mục 3.1)     │
  └──────────────────────┬────────────────────┘
                         ▼
      làm tròn: wq = clamp(round(w·2^fw)), bq = round(b·2^f_acc)        (qat.quantize_layers)
                         ▼
      lưu export_<run>/qparams.npz + qparams.json
                         ▼
      kiểm tra: (a) độ chính xác float vs số nguyên trên val
                (b) golden_int.py và một cách tính thứ hai bằng PyTorch float64 cho KẾT QUẢ GIỐNG TỪNG BIT trên 64 ảnh
```

Gộp BN: lúc suy luận BN là `y = γ·(z − μ)/√(σ² + ε) + β`. Đặt k = γ/√(σ² + ε) thì `y = k·z + (β − k·μ)`, tức chỉ là nhân trọng số với k và
đổi bias. Sau khi gộp, mạng chỉ còn conv có bias.

Nếu một tầng có `shift ≤ 0`, script in cảnh báo: golden vẫn tính đúng (dịch trái), nhưng RTL phải hỗ trợ trường hợp này.

Lệnh:

```bash
$ python model/luong_tu/quantize.py --run M8_64c              # PTQ int8 -> export_M8_64c/
$ python model/luong_tu/quantize.py --run M8_64c --wbits 4    # PTQ int4 -> export_M8_64c_ptq4/ (để so với QAT)
$ python model/luong_tu/quantize.py --run M8_64c_w4           # QAT int4 -> export_M8_64c_w4/
```

Kết quả phải có dòng `golden_int và PyTorch khớp từng bit trên 64 ảnh: CÓ`. Nếu `KHÔNG`, đừng đi tiếp: có lỗi ở cách làm tròn.

## 5. Golden model (`golden_int.py`)

Đây là **đáp án chuẩn** cho RTL: Verilog phải cho kết quả **giống từng bit**. Chỉ dùng NumPy, nên chạy được trên Pi (backend `golden`).

```bash
$ python model/chung/golden_int.py --run M8_64c            # độ chính xác số nguyên trên val + khoảng giá trị từng tầng
```

Dòng "khoảng giá trị từng tầng" cho biết activation có bị bão hòa (nhiều giá trị 255) hay quá nhỏ (toàn 0, 1, 2) không. Đây là cách phát
hiện thang `f_out` chọn sai.

## 6. Xuất cho Verilog (`export.py`)

```bash
$ python model/luong_tu/export.py --run M8_64c                # mặc định 20 ảnh kiểm thử lấy đều các lớp từ tập val
```

Trong `model/exports/export_<run>/`:

| File | Nội dung | Định dạng |
|---|---|---|
| `weights/<tầng>_w.mem`, `_b.mem` | trọng số, bias từng tầng | hex bù 2: int8 = 2 chữ số, int4 = 1 chữ số, int32 = 8 chữ số |
| `weights/all_w.mem`, `all_b.mem` | mọi tầng nối liền: **một ROM** cho cả lõi | như trên |
| `layers.mem`, `layers.json` | **bảng mô tả tầng** cho `layer_ctrl` | 9 số 16 bit mỗi tầng |
| `testvec/imgXX_input.mem` | ảnh vào | uint8, thứ tự [kênh][hàng][cột] |
| `testvec/imgXX_conv1..4.mem` | đầu ra từng tầng (sau pool) | uint8 |
| `testvec/imgXX_fc.mem`, `_result.mem` | 10 logit; (lớp, margin) | int32 |
| `testvec/labels.csv` | nhãn thật, lớp và margin golden | |
| `README.md` | bảng các tầng (f_in, fw, f_out, shift), công thức, bảng mô tả tầng | |

Thứ tự phần tử (quan trọng khi viết RTL): conv `W[o][c][ky][kx]`, fc `W[k][i]` với i = c·S·S + h·S + w, ảnh `X[c][h][w]`.
**Lưu ý:** giao thức SPI gửi ảnh theo hàng, mỗi điểm R, G, B xen kẽ, nên `spi_slave` phải đổi chỗ khi ghi vào bộ đệm.

### Bảng mô tả tầng

Mỗi tầng 9 trường: `type` (0 conv, 1 fc), `in_ch`, `out_ch`, `in_size`, `pool`, `shift`, `wbits`, `w_base`, `b_base` (địa chỉ trong
`all_w.mem`/`all_b.mem`). Một bộ điều khiển (`layer_ctrl`) đọc bảng này để biết tầng kế tiếp chạy thế nào. Lợi ích: **cùng một lõi**
chạy được `M8`, `M16`, hay `L8` của chế độ 2 chỉ bằng cách đổi bảng và ROM, không viết lại RTL.

## 7. INT4

- Trọng số −7..7 (15 mức), lưu 4 bit: bộ nhớ trọng số giảm một nửa, và phép nhân 4×8 bit có thể làm bằng LUT thay vì DSP.
- `export.py` ghi trọng số int4 bằng **1 chữ số hex** mỗi dòng. Tầng nào int4, tầng nào int8 ghi trong trường `wbits` của bảng mô tả tầng.
- Bảng so sánh cần điền ở cổng 27/12 (`../docs/thiet_ke/model_spec.md` mục 5): float / PTQ int8 / QAT int8 / PTQ int4 / QAT int4 / QAT int4 có
  conv1 và fc int8. **Chưa có số.**

---

← [05_BO_PHIEU_AN_TOAN.md](05_BO_PHIEU_AN_TOAN.md) · [Mục lục](README.md) · [07_DANH_GIA.md](07_DANH_GIA.md) →
