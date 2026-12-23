# 07 – Đánh giá và chọn ngưỡng

← [06_LUONG_TU_HOA_PHAN_CUNG.md](06_LUONG_TU_HOA_PHAN_CUNG.md) · [Mục lục](README.md) · [08_CHAY_TU_A_DEN_Z.md](08_CHAY_TU_A_DEN_Z.md) →

Code: `model/chung/evaluate.py`, `model/danh_gia/chon_nguong.py`, `model/huan_luyen/thi_nghiem.py`. Thiết kế: `../docs/thiet_ke/HUAN_LUYEN_DANH_GIA.md` mục 3–6.

---

## 1. Hai mức đánh giá

| Mức | Đơn vị | Trả lời câu hỏi | Hàm |
|---|---|---|---|
| Theo khung | một ảnh | mạng phân loại một ảnh đúng bao nhiêu? | `evaluate_frames` |
| Theo video | một lần giơ tờ | **người dùng nghe được gì?** | `simulate_videos` (chạy `bo_phieu` trên chuỗi khung) |

Mức theo video mới là thứ quan trọng với người dùng: một mạng đúng 95% từng khung có thể đọc đúng gần như mọi video nếu bỏ phiếu tốt,
và ngược lại.

## 2. Chỉ số theo khung

- **Độ chính xác** (accuracy): tỉ lệ khung đoán đúng lớp.
- **Độ chính xác từng lớp** và **ma trận nhầm lẫn** (`--write` lưu hình `figures/confusion_<run>_<float|int>_<tập>.png`): cho biết cặp nào
  hay nhầm (ví dụ 20.000 ↔ 500.000).
- **Số tiền sai trung bình**: khi nhầm từ mệnh giá này sang mệnh giá khác (không tính nhầm với nền), chênh lệch trung bình bao nhiêu đồng.
  Nhầm 1.000 ↔ 2.000 ít hại hơn nhiều so với 20.000 ↔ 500.000.

## 3. Chỉ số theo video (sau bỏ phiếu)

Với mỗi video có tiền:

| Kết cục | Định nghĩa |
|---|---|
| **Đọc sai** | có ít nhất một lần đọc mệnh giá **khác** nhãn |
| **Đọc được** | lần đọc đầu tiên đúng nhãn và không có lần đọc sai |
| **Chưa rõ** | không đọc mệnh giá nào, nhưng có nói "chưa rõ, đưa lại gần" |
| **Im lặng** | không đọc gì, không nói gì |

Thêm:

- **Thời gian đến khi đọc đúng**: (số khung đến lần đọc đúng) ÷ 4 khung/giây.
- **Đọc lặp**: số lần đọc thêm cùng một tờ (phải bằng 0).
- **Đọc nhầm trên video nền**: số lần thiết bị nói mệnh giá khi không có tiền, và quy ra số lần mỗi giờ. Mục tiêu: 0.
- **Số tiền sai trung bình** mỗi lần đọc sai.

## 4. Chạy

```bash
$ python model/chung/evaluate.py --run M8_64c                    # float, tập val, in bảng
$ python model/chung/evaluate.py --run M8_64c --int              # golden số nguyên (cần export_M8_64c/qparams.npz)
$ python model/chung/evaluate.py --run M8_64c --int --write      # ghi results.md + hình ma trận nhầm lẫn
```

Ngưỡng bỏ phiếu lấy từ `export_<run>/nguong.json` nếu có, nếu không thì dùng mặc định trong `config.py` (dòng "Ngưỡng bỏ phiếu" in ra
cho biết đang dùng nguồn nào).

## 5. Chọn ngưỡng trên val (`chon_nguong.py`)

```bash
$ python model/danh_gia/chon_nguong.py --run M8_64c                 # dùng golden nếu đã có qparams.npz, không thì float
$ python model/danh_gia/chon_nguong.py --run M8_64c --target 0.005  # mục tiêu đọc sai chặt hơn
```

Cách làm:

1. Tính (lớp, margin) cho mọi khung val **một lần**.
2. Lưới T: 0, các phân vị 0–60% của margin trên khung có tiền, và các giá trị cố định 0,5; 1; 2; 3; 4; 6; 8.
   Lưới K/N: 3/5, 4/5, 4/7, 5/7, 6/9, 7/9.
3. Với mỗi bộ (T, K, N), chạy bỏ phiếu trên từng video val.
4. Giữ các bộ có **tỉ lệ đọc sai ≤ mục tiêu** (mặc định 1%) **và không đọc nhầm lần nào trên video nền**.
5. Trong số đó lấy bộ **đọc được nhiều nhất**; hòa thì đọc nhanh hơn; hòa nữa thì T lớn hơn (an toàn hơn).
6. Không bộ nào đạt thì in **CẢNH BÁO** và lấy bộ ít đọc sai nhất. Đây là tín hiệu cần thêm dữ liệu hoặc sửa mô hình, không phải để
   chấp nhận.

Kết quả: `export_<run>/nguong.json` (Pi và `evaluate.py` tự đọc), hình `figures/risk_coverage_<run>.png`, mục "Chọn ngưỡng <run>" trong
`results.md`.

**[Lý thuyết] Đường risk–coverage**: trục ngang là tỉ lệ đọc được (coverage), trục dọc là tỉ lệ đọc sai (risk). Mỗi đường là một K/N, mỗi
điểm là một T. Đi sang phải (đọc được nhiều hơn) thường phải chịu đi lên (sai nhiều hơn). Ta chọn điểm xa nhất bên phải mà vẫn nằm dưới
đường mục tiêu màu đỏ.

## 6. Quy tắc tập test

- Chọn mô hình, chọn ngưỡng, chọn INT8/INT4: **chỉ dùng val**.
- `--split test` chạy **một lần** ở cổng quyết định (27/12), ghi kết quả vào `results.md` và `../docs/quan_ly/NHAT_KY.md`. Chạy test nhiều lần
  rồi chọn theo test là tự lừa mình.
- Tập test phải là **ảnh thật** quay bằng **tờ** và **buổi** chưa từng dùng cho train/val.
- `export.py` lấy ảnh kiểm thử cho RTL từ **val** (mặc định), để không phải đụng tập test.

## 7. So biến thể (`thi_nghiem.py`)

```bash
$ python model/huan_luyen/thi_nghiem.py                                # M8_64c, M8_64g, M8_48c, M8_96c, M16_64c
$ python model/huan_luyen/thi_nghiem.py --only M8_64c,M8_64g --epochs 20
$ python model/huan_luyen/thi_nghiem.py --skip-train                   # chỉ chấm lại checkpoint đã có
$ nohup python -u model/huan_luyen/thi_nghiem.py > ~/money_tn.log 2>&1 &   # chạy nền, xem bằng tail -f ~/money_tn.log
```

Mỗi lượt gọi `train.py` như gõ tay, rồi chấm trên val bằng mô hình float với ngưỡng mặc định. Bảng trong `results.md` liệt kê theo thứ
tự chạy. Khi chọn, xét lần lượt: ít đọc sai hơn, rồi độ chính xác cao hơn, rồi ít MAC hơn.

---

← [06_LUONG_TU_HOA_PHAN_CUNG.md](06_LUONG_TU_HOA_PHAN_CUNG.md) · [Mục lục](README.md) · [08_CHAY_TU_A_DEN_Z.md](08_CHAY_TU_A_DEN_Z.md) →
