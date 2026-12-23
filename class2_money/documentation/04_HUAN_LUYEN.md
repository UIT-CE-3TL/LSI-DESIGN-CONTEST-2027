# 04 – Huấn luyện: float rồi QAT

← [03_MO_HINH_M8.md](03_MO_HINH_M8.md) · [Mục lục](README.md) · [05_BO_PHIEU_AN_TOAN.md](05_BO_PHIEU_AN_TOAN.md) →

Code: `model/huan_luyen/train.py`, `model/chung/qat.py`. Lý do thiết kế: `../docs/thiet_ke/HUAN_LUYEN_DANH_GIA.md` mục 1–2.

---

## 1. Hai bước

```text
Bước A – float:   python model/huan_luyen/train.py                                → checkpoints/M8_64c.pt
Bước B – QAT:     python model/huan_luyen/train.py --qat --wbits 8 --from M8_64c  → checkpoints/M8_64c_q8.pt
                  python model/huan_luyen/train.py --qat --wbits 4 --from M8_64c  → checkpoints/M8_64c_w4.pt
```

Bước B là **tùy chọn với INT8** (lượng tử hóa thẳng từ float thường đủ tốt) nhưng **cần thiết với INT4** (chỉ có 15 mức −7..7, làm tròn
thẳng thường mất nhiều độ chính xác). Luật chọn INT4: chỉ dùng nếu độ chính xác giảm ≤ 1 điểm % so với INT8 **và** tỉ lệ đọc sai không tăng.

## 2. Bước A: huấn luyện float

| Mục | Giá trị (`config.py`) | Ghi chú |
|---|---|---|
| Hàm mất mát | cross-entropy, 10 lớp | lớp 0 (nền) là một lớp bình thường |
| Tối ưu | AdamW, lr 2e-3, weight decay 1e-4 | |
| Lịch lr | OneCycle, 15% đầu tăng dần, sau đó giảm | |
| Batch | 128 | |
| Epoch | 40 | `--epochs 10` để chạy thử |
| Bốc mẫu | `balanced_sampler`: 25% nền, 75% chia đều 9 mệnh giá | chương 02 mục 6 |
| Tăng cường | `data.augment` | chương 02 mục 5 |
| Seed | 2027 | `--seed` để chạy lặp |
| Lưu checkpoint | khi **độ chính xác val** cao nhất | không bao giờ nhìn test |

**[Dự án]** Vòng lặp (`run_epochs`) dùng chung cho float và QAT:

```text
mỗi epoch:
    model.train()
    với mỗi batch (x, y): logit = model(x); loss = CE(logit, y); lùi; cập nhật; lịch lr bước một bước
    model.eval(); acc_val = độ chính xác từng khung trên val
    nếu acc_val tốt nhất: lưu checkpoint (kèm arch, img, gray, sources, seed, epoch)
vẽ figures/train_<run>.png; ghi mục "Huấn luyện <run>" vào results.md
```

Trước khi học, `train.py` gọi `data.check_leak()` và dừng nếu có rò rỉ; dừng nếu train hoặc val rỗng.

## 3. Bước B: QAT (huấn luyện có lượng tử hóa)

**[Lý thuyết]** QAT (quantization-aware training) = tiếp tục huấn luyện, nhưng ở mỗi lượt tính xuôi thì trọng số và activation được **làm
tròn giả** đúng như phần cứng sẽ làm. Mạng học cách chịu được sai số làm tròn. Lượt tính ngược dùng STE (straight-through estimator):
coi phép làm tròn có đạo hàm bằng 1, vì đạo hàm thật bằng 0 gần như khắp nơi.

### 3.1 Các bước trong `train.py --qat`

1. Nạp mạng float (`--from M8_64c`), **gộp BN** vào conv (`qat.fold_bn`). Từ đây mạng là `FoldedNet`: conv có bias, không còn BN.
2. **Hiệu chuẩn**: chạy 1.000 ảnh train (không tăng cường), lấy phân vị 99,99% của activation sau ReLU từng tầng (`calib_amax`).
3. **Chọn thang** cho từng tầng (`qat.choose_qcfg`), rồi **cố định** trong suốt QAT:
   - `fw` (số bit phần lẻ của trọng số): thử `f0` (không cắt giá trị nào) và `f0 + 1` (lưới mịn gấp đôi nhưng cắt vài trọng số lớn nhất),
     lấy cái có sai số bình phương nhỏ hơn.
   - `f_out` (số bit phần lẻ của activation uint8): lớn nhất sao cho phân vị 99,99% × 2^f_out ≤ 255.
4. In độ chính xác val **trước** QAT (đây chính là lượng tử hóa thẳng).
5. Huấn luyện tiếp 12 epoch, lr 2e-4, với làm tròn giả.

### 3.2 Làm tròn giả khớp với golden

Điểm khó là làm tròn giả phải **giống hệt** phép tính số nguyên của `golden_int.py`, nếu không độ chính xác QAT sẽ không phải độ chính
xác của phần cứng:

| Đại lượng | Phần cứng (`golden_int.py`) | Làm tròn giả (`qat.py`) |
|---|---|---|
| Trọng số | `clamp(round(w·2^fw), −qmax, qmax)` | `fq_weight`: như bên trái rồi chia 2^fw; qmax = 127 (int8) hoặc 7 (int4) |
| Bias | `round(b·2^(f_in+fw))` | `round_ste(b·2^f_acc) / 2^f_acc` |
| Activation | `clamp((acc + 2^(s−1)) >> s, 0, 255)` | `fq_act`: `clamp(floor(acc·2^f_out + 0,5), 0, 255) / 2^f_out` |

Dịch phải có cộng nửa (`(acc + 2^(s−1)) >> s`) chính là `floor(acc/2^s + 0,5)`, nên hai cột cho cùng kết quả. `quantize.py` kiểm tra lại
bằng cách so từng bit (chương 06).

`--first-last 8`: khi `--wbits 4`, giữ conv1 và fc ở int8. Hai tầng này thường nhạy nhất với làm tròn; tốn thêm ít bộ nhớ (conv1 chỉ
216 trọng số).

### 3.3 Checkpoint QAT chứa gì

Ngoài trọng số, checkpoint QAT lưu `kind = "qat"`, `layers` (mạng đã gộp BN ban đầu), `qcfg` (thang đã chọn), `wbits`, `src` (lượt
float gốc), `acc_before` (độ chính xác trước QAT). `quantize.py` dùng đúng `qcfg` này, không chọn lại thang.

## 4. Đọc kết quả

`results.md` mục "Huấn luyện <run>" có: ảnh vào, tham số, MAC, (QAT: số bit, độ chính xác trước QAT), độ chính xác val tốt nhất và epoch
đạt được. Đồ thị `figures/train_<run>.png` có loss và độ chính xác train/val theo epoch.

| Dấu hiệu trên đồ thị | Nghĩa | Thử |
|---|---|---|
| train cao, val thấp, khoảng cách tăng dần | học thuộc (overfit) | thêm tờ khác nhau (không phải thêm video cùng tờ) |
| cả hai thấp | mạng hoặc dữ liệu chưa đủ | `M16_64c`, kiểm tra nhãn bằng `xem_khung.py` |
| val dao động mạnh | val quá ít video | quay thêm buổi val |

**Lưu ý:** độ chính xác train được đo trên ảnh **đã tăng cường** (khó hơn), nên có thể thấp hơn val. Đó không phải lỗi.

## 5. Chưa chạy

Container của Claude không cài được PyTorch ngày 10/12, nên `train.py` **chưa chạy lần nào**. Phần chỉ cần NumPy (golden, xuất `.mem`,
chọn ngưỡng, Pi) đã chạy thử với tham số ngẫu nhiên để kiểm tra code, xem chương 10.

---

← [03_MO_HINH_M8.md](03_MO_HINH_M8.md) · [Mục lục](README.md) · [05_BO_PHIEU_AN_TOAN.md](05_BO_PHIEU_AN_TOAN.md) →
