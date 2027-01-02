# 02 – Dữ liệu: từ video đến ảnh vào mạng

← [01_CAU_TRUC_CODE.md](01_CAU_TRUC_CODE.md) · [Mục lục](README.md) · [03_MO_HINH_M8.md](03_MO_HINH_M8.md) →

Cách quay video, chọn tờ, ghi âm: `../docs/thiet_ke/DU_LIEU.md`. Chương này nói **code xử lý dữ liệu thế nào**.

---

## 1. Một file `.npz` chứa gì

Mọi nguồn dữ liệu (giả hay thật) đều lưu cùng một dạng trong `data/class2_money/<tên>.npz`. Mỗi **khung** (frame) là một dòng:

| Trường | Kiểu | Ví dụ | Ý nghĩa |
|---|---|---|---|
| `images` | uint8 (N, 96, 96, 3) | | ảnh vuông 96×96 màu, lớn hơn ảnh vào mạng (64) để còn chỗ cắt ngẫu nhiên khi tăng cường |
| `label` | int | `5` | lớp 0..9 (0 = nền, 5 = 20.000) |
| `note` | str | `20000_t03` | mã tờ; video nền là `nen_x` |
| `session` | str | `b02` | buổi quay |
| `video` | str | `20000_t03_b02_thinh_toi` | tên video gốc |
| `frame` | int | `7` | thứ tự khung trong video (để mô phỏng bỏ phiếu theo thời gian) |
| `cond` | str | `toi` | điều kiện quay (`phang`, `gap`, `che`, `toi`, `choi`, `mo`…) |
| `split` | str | `train` | tập: `train`, `val` hoặc `test` |

`data.load_sources()` nạp và nối nhiều file `.npz`. **[Dự án]** Nếu không chỉ định `--sources`, code dùng mọi file **trừ**
`synthetic.npz`; chỉ khi chưa có file nào khác mới dùng `synthetic`. Như vậy dữ liệu giả không bao giờ bị trộn nhầm vào dữ liệu thật.

## 2. Dữ liệu giả: `make_synthetic.py`

**Mục đích duy nhất:** chạy thử toàn bộ quy trình khi chưa quay được video. "Tờ tiền" ở đây là hình chữ nhật tô màu, có sọc, hình khối
và con số mệnh giá. **Không giống tiền thật**, nên điểm số trên dữ liệu giả không nói gì về thiết bị thật.

Dữ liệu giả cố ý có đúng cấu trúc của dữ liệu thật, để kiểm tra luôn phần chia tập:

| Mục | Dữ liệu giả |
|---|---|
| Mỗi video | 16 khung liên tiếp; tờ trôi và xoay dần như tay đang giơ |
| Số tờ mỗi mệnh giá | 6 (`t01`..`t06`, lệch màu, cũ/mới khác nhau) |
| Buổi quay | `b01`, `b02` → train; `b03` → val; `b04` → test (tối hơn, nền khác hẳn) |
| Chia theo tờ | `t01`–`t04` train, `t05` val, `t06` test |
| Điều kiện | `phang`, `gap` (gấp), `che` (ngón tay che), `toi`, `choi` (vệt chói), `mo` (mờ) |
| Video nền | có thêm giấy, thẻ màu để mạng học "giấy màu không phải tiền" |
| Cặp dễ nhầm | 20.000 và 500.000 cố ý cho màu gần nhau |

```bash
$ python model/du_lieu/make_synthetic.py          # khoảng 20 giây
$ python model/chung/data.py                    # thống kê
```

Thống kê thật của lần chạy ngày 10/12 (seed 2027):

```text
Nguồn: ['synthetic']  –  tổng 3552 khung, 222 video
       lớp   train     val    test   số tờ (train/val/test)
       nền     256      64      64   [1, 1, 1]
     1.000     256      48      48   [4, 1, 1]
       ...
   500.000     256      48      48   [4, 1, 1]
Buổi quay của từng tập: {'train': ['b01', 'b02'], 'val': ['b03'], 'test': ['b04']}
Kiểm tra rò rỉ (một tờ / một video ở hai tập): KHÔNG CÓ
```

Script cũng lưu ảnh PNG của tập test vào `data/class2_money/synthetic_png/` (tên file có dạng `<video>_<số khung>.png`) để thử
`predict_image.py` và `pi/money_reader.py --source <thư mục>`.

## 3. Dữ liệu thật: từ video đến `single.npz`

### 3.1 Tên video là nhãn

Mỗi video chỉ có **một tờ**, nên nhãn đọc từ tên file, không phải gán nhãn từng ảnh:

```text
<menh_gia>_<ma_to>_<buoi>_<nguoi>[_<ghi_chu>].mp4      20000_t03_b02_thinh_toi_nhau.mp4
nen_x_<buoi>_<nguoi>[_<ghi_chu>].mp4                   nen_x_b02_thinh_cho.mp4
```

`prepare_single.py` kiểm tra tên bằng biểu thức chính quy `^(nen|\d+)_(t\d+|x)_(b\d+)_([^_]+)(?:_(.+))?$`. Tên sai quy ước thì script
dừng và báo tên đó. Phần `ghi_chu` thành cột `cond` (không có thì là `phang`).

### 3.2 Trích khung

```bash
$ python model/du_lieu/xu_ly_video.py ../data/class2_money/videos
```

- Từ 23/12/2026 dùng `model/du_lieu/xu_ly_video.py` (một lệnh cho cả thư mục, tự cắt ô vuông giữa khung, bỏ khung mờ). Script trích khung cũ của hướng đếm xe đã gỡ khỏi repo.
- Mặc định lấy 1 khung mỗi 3 khung (`--step`), 4 tiến trình.
- Tên khung: `<tên video>_<số khung 6 chữ số>.jpg`, nên `prepare_single.py` đọc lại được tên video.

### 3.3 Đánh dấu khung "không thấy tờ"

Đầu và cuối video thường chưa có tờ trong khung. Nếu để nhãn "20.000" cho những khung đó, mạng sẽ học sai.

```bash
$ python model/du_lieu/xem_khung.py ../data/class2_money/frames/b01
```

Phím `n`/`Space` khung sau, `p` khung trước, `x` đánh dấu (viền đỏ), `v` sang video kế, `q` lưu và thoát. Kết quả ở
`frames/b01/khong_co_to.txt`. Khung chỉ thấy **một phần** tờ nhưng vẫn nhận ra được thì **không** đánh dấu: đó là dữ liệu khó có ích.

### 3.4 Chia tập theo tờ và theo buổi

**[Lý thuyết]** Nếu cùng một tờ (cùng vết gấp, vết bẩn) xuất hiện ở cả train và test, mạng có thể "nhớ tờ" thay vì học mệnh giá, và độ
chính xác test sẽ đẹp giả. Tương tự với cùng một buổi quay (cùng nền, cùng ánh sáng).

**[Dự án]** `prepare_single.py` chia như sau:

1. Nếu đã có `data/class2_money/split.csv` (cột `video,split`) thì dùng đúng file đó.
2. Nếu chưa có, tạo từ hai file nhóm tự điền:
   - `danh_sach_to.csv`, cột `menh_gia,ma_to,tap`: tờ nào thuộc tập nào (phân **trước khi quay**).
   - `danh_sach_buoi.csv`, cột `ma_buoi,tap`: buổi nào dành cho tập nào (dùng cho video nền).

   Video có tiền lấy tập của **tờ**; video nền lấy tập của **buổi**. Script in cảnh báo nếu tờ thuộc tập này mà buổi ghi tập khác.
3. Khung trong `khong_co_to.txt` đổi thành lớp 0 nhưng vẫn ở cùng tập với video của nó.

```bash
$ python model/du_lieu/prepare_single.py                 # mặc định đọc data/class2_money/frames/, ghi single.npz
$ python model/chung/data.py                           # PHẢI thấy "Kiểm tra rò rỉ: KHÔNG CÓ"
```

`train.py` cũng gọi `data.check_leak()` và **dừng** nếu một tờ hoặc một video nằm ở hai tập.

## 4. Tiền xử lý: cùng một hàm cho laptop và Pi

`preprocess.py`:

```text
khung camera (H×W×3) ──crop_center_square──> ô vuông giữa ──resize 96──> ảnh lưu (to_store)
ảnh lưu 96×96 ──resize 64──> ảnh vào mạng 64×64×3 (to_net; --gray thì đổi xám Y = (77R + 150G + 29B) >> 8)
```

`prepare_input(frame, img, gray)` = cả hai bước trên. Pi gọi đúng hàm này, nên ảnh Pi gửi sang FPGA giống hệt ảnh lúc chấm.

Thu nhỏ hai lần (khung → 96 → 64) thay vì một lần, để ảnh lúc chấm và ảnh lúc chạy thật đi qua **cùng** đường.

## 5. Tăng cường dữ liệu (`data.augment`)

Chỉ dùng khi huấn luyện. Mỗi lần bốc một khung, ảnh 96×96 được biến đổi ngẫu nhiên rồi mới thu về 64×64:

| Bước | Làm gì | Vì sao |
|---|---|---|
| 1. Phối cảnh | xoay góc bất kỳ, cắt 55–100% cạnh, dịch ±12%, nghiêng 4 góc ±10% | người khiếm thị không biết giơ tờ thẳng |
| 2. Ánh sáng | độ sáng ×0,45..1,4 ±25, tương phản ×0,7..1,3, gamma 0,7..1,4 | trong nhà/ngoài trời |
| 2b. Màu | mỗi kênh ×0,78..1,28, độ bão hòa ×0,6..1,3 (từ 12/12; trước đó chỉ ±3%) | đèn và camera khác nhau làm lệch màu, mạng không được chỉ dựa vào màu tuyệt đối |
| 3. Vệt chói | 25% số ảnh, đốm sáng hình elip | tiền polymer phản sáng |
| 4. Che | 30% số ảnh, elip màu da hoặc màu tối | ngón tay |
| 5. Mờ, nhiễu, JPEG | 30% mờ (Gauss hoặc chuyển động), 50% nhiễu, 30% nén JPEG chất lượng 30–80 | tay rung, camera rẻ |

**Không lật gương**: camera thật không bao giờ thấy chữ ngược, lật gương chỉ dạy mạng những ảnh không tồn tại.

Xem ảnh mẫu:

```bash
$ python model/chung/data.py --save-aug            # ghi figures/so_do/tang_cuong_mau.png
```

![Ảnh tăng cường mẫu trên dữ liệu giả](../figures/so_do/tang_cuong_mau.png)

## 6. Bốc mẫu cân bằng (`data.balanced_sampler`)

Dữ liệu thật sẽ không đều: có thể có nhiều video 10.000 hơn 500.000. `balanced_sampler` bốc **có hoàn lại** sao cho mỗi batch có khoảng
`BG_SHARE = 25%` ảnh nền, còn 75% chia đều cho 9 mệnh giá. Một epoch bốc đúng số khung train.

## 7. Ảnh đưa vào mạng

`data.to_tensor`: uint8 → float32, **chia 256** (không phải 255, không trừ trung bình). Lý do: phần cứng nhận pixel uint8 và coi đó là
số fixed-point có 8 bit phần lẻ (x = pixel/256). Huấn luyện bằng đúng quy ước này thì không phải đổi gì khi lượng tử hóa.

---

← [01_CAU_TRUC_CODE.md](01_CAU_TRUC_CODE.md) · [Mục lục](README.md) · [03_MO_HINH_M8.md](03_MO_HINH_M8.md) →
