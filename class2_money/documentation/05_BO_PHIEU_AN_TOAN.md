# 05 – Bỏ phiếu và an toàn: khi nào thiết bị được nói

← [04_HUAN_LUYEN.md](04_HUAN_LUYEN.md) · [Mục lục](README.md) · [06_LUONG_TU_HOA_PHAN_CUNG.md](06_LUONG_TU_HOA_PHAN_CUNG.md) →

Code: `model/chung/bo_phieu.py` (Pi và `evaluate.py` dùng chung file này). Lý do: `../docs/thiet_ke/TONG_QUAN.md` mục 6.

---

## 1. Vì sao không đọc ngay kết quả của một khung

**Đọc sai nguy hiểm hơn không đọc.** Người khiếm thị nghe "năm trăm nghìn" khi cầm tờ 20.000 có thể bị thiệt thật. Còn nếu thiết bị im
lặng, người dùng chỉ cần giơ lại tờ tiền.

Một khung đơn lẻ có thể sai vì tay rung, chói đèn, ngón tay che. Nhưng nếu nhiều khung liên tiếp cùng nói "20.000" một cách chắc chắn,
khả năng sai giảm rất nhiều. Vì vậy có hai lớp bảo vệ:

1. **Margin**: mỗi khung chỉ được tính là "chắc" khi logit lớn nhất hơn logit lớn nhì ít nhất `T`.
2. **Bỏ phiếu K/N**: chỉ nói khi trong `N` khung gần nhất có ít nhất `K` khung "chắc" và **cùng** một mệnh giá.

## 2. Margin là gì

```text
logit = [ -1,2   0,4   0,1   ...   5,3 (lớp 5)   ...   2,1 (lớp 9) ]
lớp   = 5 (logit lớn nhất 5,3)
margin = 5,3 − 2,1 = 3,2           (logit lớn nhì là của lớp 9)
```

- Margin tính trên **logit**, không cần softmax, nên phần cứng tính được bằng hai phép so sánh và một phép trừ (`argmax_margin` trong
  `../docs/thiet_ke/PHAN_CUNG.md`).
- FPGA trả margin dạng số nguyên int32. Đổi sang số thực: margin_thực = margin_int / 2^f_logit, với f_logit ghi trong
  `export_<run>/qparams.json`. Ngưỡng T luôn ở đơn vị số thực, nên dùng được cho cả mô hình float lẫn số nguyên.

## 3. Thuật toán `BoPhieu.cap_nhat(lop, margin)`

Mỗi khung, Pi gọi một lần. Bên trong có một **cửa sổ** chứa `N` phiếu gần nhất:

| Khung | Phiếu |
|---|---|
| lớp 0 (nền) | `0` |
| lớp c > 0, margin ≥ T | `c` (phiếu chắc) |
| lớp c > 0, margin < T | `−1` (không chắc) |

Quy tắc:

1. Nếu có mệnh giá `c` với **≥ K phiếu** trong cửa sổ, và `c` khác mệnh giá vừa đọc → trả `("doc", c)`: đọc to.
2. Đã đọc `c` rồi thì **không đọc lại** `c` khi tờ vẫn đang trong khung.
3. Thấy nền **`leave` = 3 khung liên tiếp** → coi như tờ đã rời khung: quên mệnh giá vừa đọc và **xóa cửa sổ**. Lần sau giơ tờ (dù cùng
   tờ) sẽ được đọc lại.
4. Có thứ gì đó không phải nền liên tiếp **`unsure` = 12 khung** mà chưa quyết được → trả `("chua_ro", None)` một lần: "chưa rõ, đưa lại gần".

Giá trị mặc định (`config.py`): T = 2,0; K/N = 5/7; leave = 3; unsure = 12. **T, K, N thật sẽ được chọn trên tập val** bằng
`chon_nguong.py` (chương 07); mặc định chỉ để chạy thử.

## 4. Ví dụ chạy tay

T = 2,0; K/N = 5/7. Lớp 5 = 20.000, lớp 9 = 500.000. Bảng này in ra bằng chính `bo_phieu.py`:

| Khung | Lớp | Margin | Cửa sổ phiếu sau khung này | Sự kiện |
|---|---|---|---|---|
| 1 | 0 | 9,0 | `[0]` | |
| 2 | 0 | 9,0 | `[0, 0]` | |
| 3 | 5 | 1,0 | `[0, 0, −1]` | (không chắc: 1,0 < 2,0) |
| 4 | 5 | 3,1 | `[0, 0, −1, 5]` | |
| 5 | 9 | 2,5 | `[0, 0, −1, 5, 9]` | (một khung nhầm sang 500.000) |
| 6 | 5 | 4,0 | `[0, 0, −1, 5, 9, 5]` | |
| 7 | 5 | 2,6 | `[0, 0, −1, 5, 9, 5, 5]` | 3 phiếu "5" |
| 8 | 5 | 3,3 | `[0, −1, 5, 9, 5, 5, 5]` | 4 phiếu |
| 9 | 5 | 5,0 | `[−1, 5, 9, 5, 5, 5, 5]` | **5 phiếu → đọc "hai mươi nghìn đồng"** |
| 10–11 | 5 | | | đã đọc, không lặp |
| 12–13 | 0 | | | |
| 14 | 0 | | `[]` | 3 khung nền liên tiếp: tờ rời khung, xóa cửa sổ |
| 15–18 | 5 | 3,0 | `[5, 5, 5, 5]` | chưa đủ 5 |
| 19 | 5 | 3,0 | `[5, 5, 5, 5, 5]` | **đọc lại** (người dùng giơ tờ lần hai) |

Khung 5 nhầm sang 500.000 nhưng chỉ có một phiếu, nên không gây đọc sai. Ở 4 khung/giây, khung 9 là khoảng 2,25 giây sau khi bắt đầu video.

## 5. Đánh đổi

| Tăng | Lợi | Hại |
|---|---|---|
| T | ít khung sai lọt qua | khung tối/mờ không bao giờ đủ chắc → hay "chưa rõ" |
| K (giữ N) | cần nhiều khung đồng ý hơn | đọc chậm hơn |
| N (giữ K/N) | chịu được vài khung nhiễu | đọc chậm hơn, tờ phải giữ lâu hơn |

Không có bộ số "đúng" cho mọi trường hợp. Nhóm đặt mục tiêu (đề xuất: tỉ lệ đọc sai ≤ 1% số video, không đọc nhầm trên video nền), rồi
chọn bộ đọc được nhiều nhất trong các bộ đạt mục tiêu (chương 07).

## 6. Dùng ở đâu

- `pi/money_reader.py`: mỗi khung camera → `cap_nhat` → nếu có sự kiện thì đọc bằng loa.
- `model/chung/evaluate.py` (`simulate_videos`): chạy **đúng** thuật toán này trên chuỗi khung của từng video val/test, để đếm số video đọc
  đúng, đọc sai, "chưa rõ". Nhờ dùng chung một file, con số trên laptop đúng với hành vi trên Pi.

---

← [04_HUAN_LUYEN.md](04_HUAN_LUYEN.md) · [Mục lục](README.md) · [06_LUONG_TU_HOA_PHAN_CUNG.md](06_LUONG_TU_HOA_PHAN_CUNG.md) →
