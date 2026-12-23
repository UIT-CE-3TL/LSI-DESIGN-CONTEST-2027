# Tham số số nguyên cho RTL – M16_64c_ck5_s2_w4f8

> Sinh tự động bởi `model/luong_tu/quantize.py` và `model/luong_tu/export.py` – không sửa tay.

- Cách lượng tử hóa: QAT; nguồn dữ liệu: pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single, single_b04.
- Ảnh vào: 64×64 màu, uint8, f = 8 (pixel uint8, f=8 (x = pixel/256), R,G,B xen kẽ theo từng điểm ảnh).
- Đầu ra: 10 logit int32 (f = 13); lớp = argmax (bằng điểm lấy chỉ số nhỏ hơn), margin = logit lớn nhất − logit lớn nhì.
- Lớp 0..9: nền, 1.000, 2.000, 5.000, 10.000, 20.000, 50.000, 100.000, 200.000, 500.000 (lớp 0 = nền, thiết bị im lặng).

| Tầng | Loại | Trọng số | Kích thước trọng số | f_in | fw | f_out | shift | Pool | Đầu ra |
|---|---|---|---|---|---|---|---|---|---|
| conv1 | conv 3×3 + ReLU | int8 | [16, 3, 3, 3] | 8 | 4 | 5 | 7 | có | [16, 32, 32] |
| conv2 | conv 3×3 + ReLU | int4 | [32, 16, 3, 3] | 5 | 4 | 5 | 4 | có | [32, 16, 16] |
| conv3 | conv 3×3 + ReLU | int4 | [64, 32, 3, 3] | 5 | 4 | 6 | 3 | có | [64, 8, 8] |
| conv4 | conv 3×3 + ReLU | int4 | [64, 64, 3, 3] | 6 | 4 | 6 | 4 | có | [64, 4, 4] |
| fc | Linear (logit) | int8 | [10, 1024] | 6 | 7 | – | – | không | [10] |

Công thức tầng conv: `y = clamp((acc + 2^(shift-1)) >> shift, 0, 255)`, rồi MaxPool 2×2. Tầng fc: `logit = Σ W·x + b` (int32), x trải phẳng theo (kênh, hàng, cột).

## Bảng mô tả tầng (`layers.mem`, `layers.json`)

Mỗi tầng 9 dòng 16 bit trong `layers.mem`, theo thứ tự: `type`, `in_ch`, `out_ch`, `in_size`, `pool`, `shift`, `wbits`, `w_base`, `b_base`. `type` 0 = conv 3×3 + ReLU (+ pool), 1 = Linear, 2 = conv 1×1 từng ô (bộ tìm tờ). `w_base`, `b_base` là địa chỉ (đếm theo phần tử) trong `weights/all_w.mem`, `weights/all_b.mem`. Trong `all_w.mem`, mỗi hàng trọng số của fc (và head) được đệm số 0 cho đủ bội số của 9 phần tử (từ ROM 9 trọng số không vắt qua hai hàng); `w_base` luôn chia hết cho 9.

| tầng | type | in_ch | out_ch | in_size | pool | shift | wbits | w_base | b_base |
|---|---|---|---|---|---|---|---|---|---|
| conv1 | 0 | 3 | 16 | 64 | 1 | 7 | 8 | 0 | 0 |
| conv2 | 0 | 16 | 32 | 32 | 1 | 4 | 4 | 432 | 16 |
| conv3 | 0 | 32 | 64 | 16 | 1 | 3 | 4 | 5040 | 48 |
| conv4 | 0 | 64 | 64 | 8 | 1 | 4 | 4 | 23472 | 112 |
| fc | 1 | 1024 | 10 | 4 | 0 | 0 | 8 | 60336 | 176 |

Vector kiểm thử: 20 ảnh tập val (chia đều các lớp) trong `testvec/`; `imgXX_result.mem` = 2 dòng 32 bit (lớp, margin); `labels.csv` ghi nhãn thật và kết quả golden.
