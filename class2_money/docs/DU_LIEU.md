# Dữ liệu – Thiết bị đọc tiền Việt Nam

Dữ liệu nằm ở `data/class2_money/` của gốc repo. Thư mục `data/` đã có trong `.gitignore`. **Không commit video, ảnh, checkpoint, file âm thanh ghi âm.** Repo công khai, và ảnh tiền chụp gần có số sê-ri của tờ tiền thật.

Nguồn dữ liệu chính là **video nhóm tự quay bằng điện thoại**. Không có bộ dữ liệu công khai nào được chọn sẵn; nếu sau này dùng bộ có sẵn trên mạng thì phải ghi rõ tên, link, giấy phép, số ảnh (tự kiểm tra), và **không dùng nó làm tập test**.

## 1. Các lớp

Theo trang tiền giấy của Ngân hàng Nhà nước (sbv.gov.vn, mục "A. Banknotes"), danh sách có 12 mệnh giá tiền giấy: 100, 200, 500, 1.000, 2.000, 5.000 (cotton) và 10.000, 20.000, 50.000, 100.000, 200.000, 500.000 (polymer). **Nhóm kiểm tra lại trên trang NHNN trước khi chốt**, kể cả các tờ cũ khác mẫu và tờ lưu niệm.

Đề xuất 10 lớp (chốt ở `TONG_QUAN.md` mục 8, điểm 2):

| Chỉ số | Lớp | Ghi chú |
|---|---|---|
| 0 | nền | Không có tiền: tay không, tường, bàn, quần áo, giấy khác, thẻ, hóa đơn, tiền xu, ngoại tệ. Thiết bị **im lặng** |
| 1 | 1.000 | cotton |
| 2 | 2.000 | cotton |
| 3 | 5.000 | cotton |
| 4 | 10.000 | polymer |
| 5 | 20.000 | polymer |
| 6 | 50.000 | polymer |
| 7 | 100.000 | polymer |
| 8 | 200.000 | polymer |
| 9 | 500.000 | polymer |

- Tờ 100, 200, 500 đồng: hiếm gặp, đề xuất chưa làm. Nếu quay được thì tạm xếp vào "nền" để thiết bị không đọc nhầm thành mệnh giá khác.
- Cả **hai mặt** của mỗi mệnh giá thuộc cùng một lớp. Mặt trước các tờ có chân dung giống nhau, nên mạng phải dựa vào màu, chữ số và họa tiết.

## 2. Tiền mẫu

- Mỗi mệnh giá ít nhất **6 tờ khác nhau** (khác số sê-ri; có tờ mới, tờ cũ, tờ nhàu). Đánh số tờ: `t01`, `t02`, ... và ghi vào bảng `data/class2_money/danh_sach_to.csv` (mệnh giá, mã tờ, tình trạng: mới/cũ/nhàu/rách nhẹ). **Không ghi số sê-ri thật** vào file.
- Tờ lớn (200.000, 500.000) mượn người nhà, trả ngay sau buổi quay. Ghi ai giữ tờ nào.
- Phân tờ ngay từ đầu: **2 tờ mỗi mệnh giá dành riêng cho tập test** (không bao giờ quay cho phần huấn luyện), 1 tờ cho val, còn lại cho train.

## 2b. Cách nhóm chốt ngày 13/12/2026 (quay một lần ở nhà)

| Tờ | Tập | Thư mục trên Drive | Khu / vị trí quay |
|---|---|---|---|
| `t01`, `t02`, `t03` | train | `train/train1`, `train/train2`, `train/train3` | `b01`: `tuong` (tường, hơi tối), `ghe` (ghế); vài video đầu còn `ban`, `toi` |
| `t04` | val | `val` | `b01`: như train |
| `t05`, `t06` | **test** | `test/test1`, `test/test2` | **`b02`: `bep` (bếp), `bancong` (ban công)** – không dùng cho tờ train/val |
| nền | train | `nen` | `nen_x_b01_thang_tuong`, `nen_x_b01_thang_toi` |
| nền | val | `nen` | `nen_x_b01_thang_ghe` (dòng `b01_ghe,val` trong `danh_sach_buoi.csv`) |
| nền | test | `nen` | `nen_x_b02_thang_bep`, `nen_x_b02_thang_bancong` |

`danh_sach_buoi.csv`: `b01,train` · `b02,test` · `b01_ghe,val`. Camera đặt cố định ngang ngực, quay ra phía trước (không thấy mặt người quay;
nhóm không đeo được trên ngực). Video 30–40 giây, lật nhanh; `xu_ly_video.py` lấy 1 khung mỗi 3 khung và bỏ khung mờ nhòe hẳn,
`danh_dau_nen.py` đổi đoạn đầu/cuối không có tiền thành nền.

**Giới hạn cần ghi trong báo cáo:** cùng một ngày, cùng một nhà, cùng một người, cùng một điện thoại. Tập test khác tờ và khác chỗ
(b02) nhưng vẫn cùng camera và cùng người, nên điểm test tự quay **lạc quan hơn** thực tế. Bộ hoang1910 (khác người, khác camera)
vẫn là phép thử "ngoài đời" thứ hai. Nếu kịp: quay thêm một ít bằng camera Pi và bằng điện thoại khác.

## 3. Quay video cho chế độ 1 (một tờ)

Mỗi video chỉ có **một tờ**, nên nhãn lấy luôn từ tên file. Không phải gán nhãn từng ảnh.

### Cách quay

| Mục | Hướng dẫn |
|---|---|
| Thiết bị | Điện thoại, quay ngang, 1080p 30 khung/giây. Đặt điện thoại **ở ngực** (kẹp áo, dây đeo) cho giống camera thật; một phần quay cầm tay |
| Thời lượng | 20–40 giây mỗi video |
| Động tác | Đưa tờ vào khung từ ngoài, giữ, xoay nghiêng, lật mặt, đưa ra. Khoảng cách 15–50 cm |
| Biến thể bắt buộc | Mặt trước / mặt sau; phẳng / gấp đôi / nhàu; ngón tay che 10–40%; nghiêng, xoay |
| Ánh sáng | Trong nhà sáng, trong nhà tối, ngoài trời nắng, chói đèn (tiền polymer phản sáng), đèn vàng |
| Nền | Tường trơn, bàn gỗ, quần áo hoa văn, quầy chợ, đường phố |
| Mờ | Một số video tay rung, đưa nhanh |
| Người | Mỗi thành viên quay; tay khác nhau |
| **Camera** | **Nhiều máy khác nhau** (mỗi người một điện thoại) **và có video quay bằng chính camera sẽ dùng khi demo (camera Pi)**. Lý do: 12/12 thấy camera khác nhau lệch màu rất nhiều; mạng học trên một camera đoán sai hàng loạt trên camera khác (`NHAT_KY.md` 12/12) |
| Lật gương | Tắt chế độ gương của camera trước (selfie) nếu quay bằng camera trước; camera Pi không lật gương |

### Video "nền" (lớp 0)

Quan trọng không kém video tiền, vì đây là thứ giúp thiết bị im lặng. Quay các cảnh **không có tiền**: tay không đưa ra đưa vào, tay cầm điện thoại/thẻ/hóa đơn/tờ rơi/vé số/khăn giấy, mặt bàn, tường, quần áo, chợ, đường phố, tiền xu. Tổng thời lượng video nền nên **bằng khoảng tổng video tiền**.

### Đặt tên file

```
<menh_gia>_<ma_to>_<buoi>_<nguoi>_<ghi_chu>.mp4
```

| Phần | Ví dụ | Ý nghĩa |
|---|---|---|
| `menh_gia` | `20000`, `nen` | Lớp. `nen` cho video không có tiền |
| `ma_to` | `t03`, `x` | Mã tờ trong `danh_sach_to.csv`; `x` cho video nền |
| `buoi` | `b02` | Mã buổi quay (ngày + địa điểm), ghi trong `danh_sach_buoi.csv` |
| `nguoi` | `thinh` | Người quay |
| `ghi_chu` | `toi_nhau` | Điều kiện, viết không dấu, nối bằng `_` |

Ví dụ: `20000_t03_b02_thinh_toi_nhau.mp4`, `nen_x_b02_thinh_cho.mp4`.

Video gốc để ở `data/class2_money/videos/<buoi>/`.

### Trích khung

Dùng lại script của `class2_vehicle/` (không cần viết mới):

```bash
cd ~/projects/lsi-design-contest-2027/class2_money
python ../class2_vehicle/model/extract_frames.py ../data/class2_money/videos/b02/20000_t03_b02_thinh_toi_nhau.mp4 \
    --out ../data/class2_money/frames/b02 --every 0.25 --roi 420,0,1080 --size 256
```

- `--every 0.25`: 4 khung mỗi giây (khung liền nhau quá giống nhau, lấy dày hơn không có ích).
- `--roi 420,0,1080`: cắt ô vuông 1080×1080 ở giữa khung 1920×1080, giống vùng Pi sẽ cắt. Phải có `--roi` trước `--size`, vì `--size` thu ảnh về hình **vuông**; thu thẳng khung 16:9 sẽ làm méo tờ tiền.
- `--size 256`: lưu ảnh 256×256 cho nhẹ ổ đĩa. Ảnh vào mạng (64×64) được cắt ngẫu nhiên và thu nhỏ từ ảnh này lúc huấn luyện.
- Script `prepare_single.py` (dự kiến, `CAU_TRUC_CODE.md`) đọc tên file để gán nhãn, **bỏ các khung không thấy tờ tiền** ở đầu và cuối video (người xem nhanh và đánh dấu bằng công cụ xem ảnh), rồi lưu `.npz`.

Ước lượng: 6 tờ × 9 mệnh giá × 4 video × 30 giây × 4 khung/giây ≈ 26.000 khung tiền. Đây là ước lượng để lên kế hoạch, không phải số đã có.

## 4. Chia train / val / test: theo tờ và theo buổi

Khung liên tiếp của một video gần giống hệt nhau. Nếu chia ngẫu nhiên từng khung, ảnh gần giống nhau rơi vào cả train lẫn test, điểm test sẽ **đẹp giả** (bài học từ kiểm tra rò rỉ CINIC ở Class 1, và cách chia theo nhóm ở `class2_vehicle/model/data.py`).

| Tập | Tờ tiền | Buổi quay | Dùng để |
|---|---|---|---|
| train | Tờ train | Các buổi train | Huấn luyện |
| val | Tờ val | Buổi train hoặc buổi riêng | Chọn checkpoint, chọn ngưỡng tin cậy và K/N |
| **test** | **2 tờ test mỗi mệnh giá, không xuất hiện ở train/val** | **Ít nhất 2 buổi riêng, khác địa điểm/ánh sáng** | Con số đưa vào báo cáo. Chỉ chạy khi chốt mô hình |

- Ghi việc chia vào `data/class2_money/split.csv` (cột: tên video, tập). Không chia bằng hàm băm như `class2_vehicle/`, vì phải bảo đảm mỗi mệnh giá đều có tờ test.
- Video nền cũng chia theo buổi.
- Không nhìn kết quả trên tập test rồi sửa mô hình nhiều lần. Muốn thử thì dùng val.

## 5. Dữ liệu cho chế độ 2 (nhiều tờ)

### Ảnh ghép (chỉ để huấn luyện)

Chụp nhiều tờ một lúc rồi gán nhãn tay thì lâu. Thay vào đó, ghép tự động:

1. Chụp từng tờ (cả hai mặt, phẳng và nhàu) trên nền trơn một màu, ánh sáng đều.
2. Tách tờ khỏi nền: ngưỡng màu + đường viền (OpenCV). Kiểm tra bằng mắt, bỏ ảnh tách lỗi.
3. Script `make_composite.py` (dự kiến) dán 2–6 tờ lên ảnh nền thật (ảnh từ video nền), xoay ngẫu nhiên, chồng lên nhau một phần, đổi độ sáng, thêm bóng, mờ, chói; thêm ngón tay (cắt từ ảnh thật). Nhãn tự sinh: mệnh giá, vị trí, phần lộ ra của từng tờ.

Ảnh ghép chỉ dùng cho **train và val**.

### Ảnh chụp thật (bắt buộc cho tập test)

- Trải hoặc xòe 2–6 tờ trên bàn hoặc trên tay, chụp/quay bằng điện thoại đặt ở ngực. Dùng **tờ test** và **buổi quay test**.
- Gán nhãn bằng `label_notes.py` (dự kiến, dựa trên `class2_vehicle/model/label_points.py`): bấm vào giữa phần lộ ra của mỗi tờ, chọn mệnh giá bằng phím `1`–`9`. Đánh dấu ảnh "tờ chồng quá nhiều, người cũng không nhận ra" để loại khỏi phép chấm.
- Đề xuất ít nhất 150 ảnh test thật, đủ các mệnh giá.

## 6. Âm thanh tiếng Việt ghi sẵn

- Một giọng đọc (thành viên nhóm), ghi từng từ: "không", "một", "hai", ..., "chín", "mười", "mươi", "mốt", "lăm", "tư", "trăm", "nghìn", "triệu", "tờ", "tổng", "đồng", và các câu: "chưa rõ, đưa lại gần", "chưa rõ, trải các tờ ra", "thiết bị đã bật", "thiết bị tắt".
- Định dạng `.wav` mono 16 kHz, cắt sát đầu và cuối. Để ở `data/class2_money/am_thanh/` (không commit; nếu nhóm muốn commit vài chục KB file giọng mình thì chốt sau).
- Pi ghép câu theo cách đọc số tiếng Việt ("một trăm mười nghìn", "hai mươi lăm nghìn", "một triệu hai trăm nghìn"). Hàm đọc số nằm trong `pi/doc_so.py` (dự kiến) và có kiểm thử riêng.

## 7. Dữ liệu công khai (có từ 12/12)

Trước khi có video tự quay, dùng 4–5 bộ ảnh tiền Việt công khai để so sánh kiến trúc (`model/prepare_public.py`,
`../documentation/08_CHAY_TU_A_DEN_Z.md` Phần P):

| Bộ | Ảnh gốc | Kiểu | Giấy phép | Vai trò |
|---|---|---|---|---|
| `anh10010` (GitHub) | 5.210 | Khung webcam, một người giơ tờ, 9 mệnh giá, ảnh lật gương | Không ghi | train/val |
| `trongdat102` (GitHub) | 4.102 | Khung webcam, 10.000/20.000/50.000 + **nền** | Không ghi | train/val |
| `monhauvd` (GitHub, bản xuất Roboflow) | 2.194 | Khung bao; nhiều ảnh 3–5 tờ trên bàn | CC BY 4.0 | train/val; chế độ 2 |
| `hoang1910` (GitHub, bản xuất Roboflow) | 3.086 | Khung bao; một tờ cầm tay; ám màu hồng tím | CC BY 4.0 | **test** (khác nguồn) |
| `blindtrix` (Roboflow, tải bằng tay) | 4.030 | Khung bao; cầm tay và trên bàn | CC BY 4.0 | train/val (vòng chung kết) |

Giới hạn: không có mã tờ, mã buổi quay; nhóm ảnh được đoán bằng thứ tự khung và mã băm ảnh. Các bộ không ghi giấy phép chỉ dùng để thí
nghiệm nội bộ, **không commit, không đưa ảnh vào báo cáo**. Mô hình đi thi phải chấm trên tập test tự quay.

## 8. Bảng nguồn dữ liệu tự quay (nhóm cập nhật)

| Buổi | Ngày | Địa điểm, ánh sáng | Người quay | Tờ đã quay | Dùng cho |
|---|---|---|---|---|---|
| `b01` | 13/12/2026 | Nhà; `tuong` (tường, hơi tối), `ghe` (ghế), `toi` (tối); camera điện thoại cố định | thang | `t01`–`t04`, 9 mệnh giá | train (`t01`–`t03`), val (`t04`) |
| `b02` | 13/12/2026 | Nhà; `bep` (bếp), `bancong` (ban công) | thang | `t05`, `t06`, 9 mệnh giá | test |

Kiểm kê trên Google Drive ngày 13/12/2026 (sau khi sửa 3 lỗi: một video trùng tên ở `train3`, một video 1 MB hỏng ở `test1`, thiếu video nền):

| Thư mục | Tờ | Số video | Vị trí |
|---|---|---|---|
| `train/train1` | `t01` | 27 | 9 mệnh giá × `tuong`, `toi`, `ghe` |
| `train/train2` | `t02` | 19 | 9 × `tuong`, `ghe`; riêng 500.000 thêm `toi` |
| `train/train3` | `t03` | 19 | như `train2` |
| `val` | `t04` | 19 | như `train2` |
| `test/test1` | `t05` | 18 | 9 × `bep`, `bancong` |
| `test/test2` | `t06` | 18 | 9 × `bep`, `bancong` |
| `nen` | – | 5 | `b01`: `tuong`, `toi`, `ghe`; `b02`: `bep`, `bancong` |
| **Tổng** | | **125** | khoảng 30 GB, video MOV (phần lớn mất đuôi `.MOV` khi tải lên; `xu_ly_video.py` vẫn nhận) |

Lưu ý 13/12 (soát ảnh): `20000_t05_b02_thang_bep` là bản sao của `20000_t06_b02_thang_bep` (cùng kích thước, cùng nội dung) → không dùng;
cần quay lại tờ 20.000 `t05` ở bếp nếu muốn đủ 9 × 2 video test cho `t05`. Đoạn đầu/cuối không có tiền: `model/cat_dau_cuoi.csv`.
