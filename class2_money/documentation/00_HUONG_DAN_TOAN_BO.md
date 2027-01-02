# Hướng dẫn toàn bộ dự án: Thiết bị đọc tiền Việt Nam cho người khiếm thị trên ZERO7

> **LSI Design Contest in Hokkaido 2027 – Class 2 (ZERO7: Raspberry Pi 5 + FPGA AMD Spartan-7 XC7S25).**
> Nhánh GitHub `main`, thư mục `class2_money/`. Cập nhật **21/12/2026**: hết mục 5.4a (đã có bitstream đạt timing, chờ nạp board).
>
> File này là **điểm vào duy nhất**: đọc từ đầu đến cuối là nắm được toàn bộ dự án (bài toán, dữ liệu, mô hình, lượng tử hóa,
> an toàn, phần cứng, phần mềm Pi, cách chạy lại từng bước, kết quả, hạn chế). Các tài liệu khác trong repo là bản chi tiết của
> từng phần; link ở cuối mỗi mục. Mọi con số trong file lấy từ bảng tự sinh hoặc báo cáo công cụ có trong repo (ghi nguồn ở chú
> thích); số nào là **ước lượng** thì ghi rõ.

---

## Mục lục

0. [Tóm tắt một trang](#0-tóm-tắt-một-trang)
1. [Bài toán và người dùng](#1-bài-toán-và-người-dùng)
2. [Kiến trúc hệ thống](#2-kiến-trúc-hệ-thống)
3. [Lớp và dữ liệu](#3-lớp-và-dữ-liệu)
4. [Tiền xử lý ảnh](#4-tiền-xử-lý-ảnh)
5. [Mô hình CNN: sàng lọc 12 kiến trúc và chọn M16](#5-mô-hình-cnn-sàng-lọc-12-kiến-trúc-và-chọn-m16)
6. [Huấn luyện](#6-huấn-luyện)
7. [Lượng tử hóa số nguyên (INT8, INT4) và golden bit-exact](#7-lượng-tử-hóa-số-nguyên-int8-int4-và-golden-bit-exact)
8. [An toàn: ngưỡng margin, bỏ phiếu, kiểm tra theo lần giơ tờ](#8-an-toàn-ngưỡng-margin-bỏ-phiếu-kiểm-tra-theo-lần-giơ-tờ)
9. [Kết quả mô hình chốt](#9-kết-quả-mô-hình-chốt)
10. [Các hướng đã thử và bỏ](#10-các-hướng-đã-thử-và-bỏ)
11. [Phần cứng (RTL) trên XC7S25](#11-phần-cứng-rtl-trên-xc7s25)
12. [Kiểm chứng: từ PyTorch tới FPGA khớp từng bit](#12-kiểm-chứng-từ-pytorch-tới-fpga-khớp-từng-bit)
13. [Tổng hợp Vivado: tài nguyên, timing, công suất](#13-tổng-hợp-vivado-tài-nguyên-timing-công-suất)
14. [Phần mềm Raspberry Pi](#14-phần-mềm-raspberry-pi)
15. [Chạy lại từ A đến Z](#15-chạy-lại-từ-a-đến-z)
16. [Cấu trúc repo và quy ước](#16-cấu-trúc-repo-và-quy-ước)
17. [Hạn chế đã biết](#17-hạn-chế-đã-biết)
18. [Việc tiếp theo](#18-việc-tiếp-theo)
19. [Câu hỏi giám khảo dự kiến](#19-câu-hỏi-giám-khảo-dự-kiến)
20. [Thuật ngữ](#20-thuật-ngữ)
21. [Tài liệu liên quan trong repo](#21-tài-liệu-liên-quan-trong-repo)

---

## 0. Tóm tắt một trang

**Làm gì.** Người khiếm thị giơ một tờ tiền trước camera; thiết bị đọc to mệnh giá bằng tiếng Việt. Không chắc thì nói "chưa rõ,
đưa lại gần"; không có tiền thì im lặng. Đọc sai nguy hiểm hơn không đọc, nên cả hệ thống được thiết kế quanh **tỉ lệ đọc sai**.

**Chia việc.** Raspberry Pi 5 lấy ảnh camera, cắt ô vuông giữa, thu về 64×64 màu, gửi qua SPI. FPGA XC7S25 chạy mạng CNN `M16`
bằng số nguyên (trọng số INT4/INT8), trả về lớp và độ chênh logit (margin). Pi bỏ phiếu nhiều khung rồi phát âm thanh ghi sẵn.

**Các con số chính (đã đo):**

| Hạng mục | Kết quả | Nguồn |
|---|---|---|
| Mô hình chốt | `M16_64c_ck5_s2_w4f8`: 4 conv 3×3 (16-32-64-64 kênh) + Linear 1024→10, 70.762 tham số, 13,58 triệu MAC | `model/exports/export_M16_64c_ck5_s2_w4f8/README.md` |
| Lượng tử hóa | Trọng số **INT4** ở conv2–conv4, **INT8** ở conv1 và fc; activation uint8; thang lũy thừa của 2 | như trên |
| Trọng số | 41,4 KB (INT8 toàn bộ: 71,3 KB) | `docs/ket_qua/chung_ket_d5.md` |
| Đúng từng khung, test ảnh công khai khác nguồn (hoang1910) | **86,7 %** (golden số nguyên) | `docs/ket_qua/chung_ket_d5.md` |
| Đúng từng khung, test cảnh chuẩn b04 (tường + đèn cố định) | **83,3 %** | như trên |
| Đọc sai sau bỏ phiếu, test b04, 48 lần giơ tờ | **2,1 %** (1 lần; cận trên 95 % là 10,9 %), đọc đúng 87,5 % | `docs/ket_qua/an_toan_M16_64c_ck5_s2_w4f8_theo_lop.md` |
| RTL so với golden Python | **20/20 ảnh khớp từng bit** (5 tầng, 10 logit), cả qua SPI | `tb/chay_tb.sh` |
| Thời gian tính một ảnh | 2.584.200 chu kỳ = **129 ms ở 20 MHz** (cộng gửi ảnh SPI khoảng 25 ms) | `tb_money_core`, `tb_money_top` |
| Vivado 2025.2 sau route | 3.951 LUT (27 %), 2.288 FF (8 %), **33/45 RAMB36**, **72/80 DSP**, 0 LUTRAM; WNS **+32,0 ns** ở chu kỳ 50 ns; 0,108 W (ước lượng) | `reports/vivado_money_top/` |
| Trạng thái | Đã có bitstream; **chưa nạp board** (mục 5.4b, 5.4c) | `docs/quan_ly/VIEC_CUA_BAN.md` |

**Điều kiện dùng đã chốt:** tường trơn, đèn cố định, camera cố định, tờ giơ yên trước camera. Ở cảnh nhà bếp, ban công (nền rối)
thiết bị còn đọc sai nhiều (mục 9.3), nên báo cáo phải ghi rõ điều kiện này.

---

## 1. Bài toán và người dùng

### 1.1 Kịch bản

Ông A bị mù, đi chợ. Trong tay có vài tờ tiền nhưng không biết tờ nào bao nhiêu.

1. Ông giơ một tờ trước camera. Khoảng một giây sau thiết bị nói "hai mươi nghìn đồng".
2. Chưa giơ tiền (tay không, mặt bàn, tường) thì thiết bị **im lặng**.
3. Thiết bị không chắc thì nói "chưa rõ, đưa lại gần" (một lần), không đoán bừa.

**Chế độ 2** (trải nhiều tờ, đọc từng loại và tổng) đã thiết kế và có thí nghiệm (mục 10.2) nhưng **chưa đưa lên FPGA**; báo cáo đi thi
tập trung vào chế độ 1.

### 1.2 Vì sao khó và vì sao có ý nghĩa

- **Sờ khó phân biệt.** Theo trang Ngân hàng Nhà nước (sbv.gov.vn), các tờ polymer cao 65 mm (riêng 10.000 đồng 60 mm), chiều dài hơn
  nhau 4 mm giữa hai mệnh giá liền kề (136 mm cho 20.000 … 152 mm cho 500.000).
- **Màu dễ nhầm.** Tờ 500.000 "xanh lam và tím sẫm", tờ 20.000 "xanh lam sẫm" (cùng nguồn). Nhầm hai tờ này là **sai 480.000 đồng**,
  và đây đúng là lỗi còn sót lại của mô hình (mục 9.4).
- **Không cần điện thoại, không bấm gì.** Bật một lần rồi để đó; không gửi ảnh đi đâu.

### 1.3 Vì sao làm trên FPGA và hợp với cuộc thi

| Tiêu chí chấm | Dự án trả lời thế nào |
|---|---|
| Tốc độ | Một ảnh 13,58 triệu MAC tính trong 129 ms ở 20 MHz. Tốc độ dư được dùng để **nhìn nhiều lần rồi bỏ phiếu**, đổi tốc độ thành an toàn |
| Diện tích | Lượng tử hóa hỗn hợp **INT4/INT8** có quy tắc chấp nhận; ROM trọng số đóng gói 36 bit tiết kiệm **9 khối RAMB36** (mục 11.5) |
| Ý tưởng | Người dùng thật, tiêu chí "không chắc thì không đọc", chấm riêng lỗi đắt (500.000 → 20.000) |
| Bắt buộc | Tổng hợp vừa XC7S25CSGA225-1, có báo cáo Vivado (mục 13) |

---

## 2. Kiến trúc hệ thống

### 2.1 Sơ đồ khối

```mermaid
flowchart LR
    CAM["Camera<br/>(gắn cố định)"] --> PI
    subgraph PI["Raspberry Pi 5"]
        direction TB
        P1["Lấy khung hình"] --> P2["Phát hiện chuyển động<br/>(trạng thái CHỜ)"]
        P2 --> P3["Cắt ô vuông giữa<br/>thu về 64×64 RGB<br/>(model/chung/preprocess.py)"]
        P5["Bỏ phiếu K/N + ngưỡng margin<br/>(model/chung/bo_phieu.py)"] --> P6["Ghép câu tiếng Việt<br/>(pi/doc_so.py)"]
    end
    P3 -- "SPI0, 4 MHz<br/>lệnh RUN + 12.288 byte" --> FPGA
    subgraph FPGA["ZERO7: FPGA XC7S25, 20 MHz"]
        direction TB
        F1["spi_slave"] --> F2["money_core<br/>conv_engine 8 làn × 9 MAC<br/>fc_engine, argmax_margin"]
        F3["ROM trọng số INT4/INT8<br/>(wrom36, 9 RAMB36)"] --> F2
    end
    FPGA -- "lớp, margin, số chu kỳ" --> P5
    P6 --> SPK["Loa / tai nghe<br/>âm thanh ghi sẵn"]
```

### 2.2 Một lần đọc tốn bao lâu

| Khâu | Thời gian | Ghi chú |
|---|---|---|
| Gửi ảnh qua SPI | khoảng 25 ms | 12.289 byte × 8 bit ở 4 MHz (tính, chưa đo trên board) |
| FPGA tính | 129,2 ms | 2.584.200 chu kỳ ở 20 MHz (đo bằng mô phỏng, FPGA tự đếm và trả về) |
| Đọc kết quả | dưới 1 ms | 11 byte |
| **Một khung** | **khoảng 155 ms** (khoảng 6,5 khung/giây) | ước lượng, sẽ đo bằng `pi/kiem_tra_fpga.py` |
| Bỏ phiếu 4/7 | khoảng 0,6–1,1 s từ lúc giơ tờ tới lúc nói | cần ít nhất 4 lần nhìn chắc trong 7 lần gần nhất |

### 2.3 Máy trạng thái trên Pi

```mermaid
stateDiagram-v2
    [*] --> CHO: chạy chương trình
    CHO --> DOC: chuyển động lớn trước camera
    DOC --> CHO: chỉ thấy nền trong --ve-cho giây
    CHO --> CHO_CHAM: không có tiền trong --ngu phút
    CHO_CHAM --> DOC: chuyển động lớn
    state DOC {
        [*] --> Nhin
        Nhin --> Nhin: gửi khung sang FPGA, bỏ phiếu
        Nhin --> Noi: đủ K/N lần chắc cùng mệnh giá
        Nhin --> ChuaRo: có tiền quá 12 lần mà chưa quyết được
        Noi --> Nhin: không nói lại cùng tờ
    }
```

Trong trạng thái CHỜ, CNN **không chạy** (chỉ so khung liên tiếp bằng `pi/chuyen_dong.py`), để tiết kiệm điện.

---

## 3. Lớp và dữ liệu

### 3.1 Mười lớp

| Chỉ số | Lớp | Loại tờ |
|---|---|---|
| 0 | nền (im lặng) | tay không, tường, bàn, quần áo, giấy khác |
| 1 | 1.000 | cotton |
| 2 | 2.000 | cotton |
| 3 | 5.000 | cotton |
| 4 | 10.000 | polymer |
| 5 | 20.000 | polymer |
| 6 | 50.000 | polymer |
| 7 | 100.000 | polymer |
| 8 | 200.000 | polymer |
| 9 | 500.000 | polymer |

Không làm: tiền giả, tiền xu, ngoại tệ (coi như nền).

### 3.2 Nguồn dữ liệu

**Ảnh công khai** (`model/du_lieu/prepare_public.py`, file `data/class2_money/pub_*.npz`, không commit):

| Bộ | Ảnh gốc | Kiểu | Giấy phép | Vai trò |
|---|---|---|---|---|
| `anh10010` (GitHub) | 5.210 | khung webcam, một người giơ tờ | không ghi | train/val |
| `trongdat102` (GitHub) | 4.102 | webcam, 3 mệnh giá + nền | không ghi | train/val |
| `monhauvd` (GitHub, Roboflow) | 2.194 | khung bao, nhiều ảnh 3–5 tờ | CC BY 4.0 | train/val |
| `blindtrix` (Roboflow) | 4.030 | khung bao, cầm tay và trên bàn | CC BY 4.0 | train/val |
| `hoang1910` (GitHub, Roboflow) | 3.086 | một tờ cầm tay, ám màu hồng tím | CC BY 4.0 | **test khác nguồn** |

Bộ không ghi giấy phép chỉ dùng thí nghiệm nội bộ, **không đưa ảnh vào báo cáo**.

**Video tự quay** (điện thoại, 30 khung/giây; b04 quay 1080p theo hướng dẫn; file trên Google Drive, không commit):

| Buổi | Ngày | Cảnh | Người quay | Tờ | Dùng cho |
|---|---|---|---|---|---|
| `b01` | 13/12 | nhà: tường hơi tối, ghế, chỗ tối | nhóm | `t01`–`t04` × 9 mệnh giá | train (`t01`–`t03`), val (`t04`) |
| `b02` | 13/12 | bếp, ban công | nhóm | `t05`, `t06` × 9 | test |
| `b04` | 19/12 | **tường trơn + đèn cố định** (cảnh chuẩn) | bạn của nhóm | `t07`, `t08` × 9 (5.000 chỉ có 1 tờ) | `t07` train, `t08` test; 5.000 `t07` → test |

Buổi `b03` dự kiến nhóm tự quay đã bỏ; `b04` do một bạn quay theo hướng dẫn `HUONG_DAN_QUAY_TIEN_cho_ban.txt`.

**Tên video** theo quy ước `<mệnh giá>_<tờ>_<buổi>_<người>_<cảnh>`, ví dụ `20000_t07_b04_ban_codinh`, `nen_x_b04_ban_trong`. Biểu thức
kiểm tra (`model/du_lieu/prepare_single.py`):

```python
NAME_RE = r"^(?P<denom>nen|\d+)_(?P<note>t\d+|x)_(?P<session>b\d+)_(?P<who>[^_]+)(?:_(?P<cond>.+))?$"
```

`xu_ly_video.py` tự bỏ dấu cách và gạch dưới thừa (`clean_stem`), vì tên đổi trên điện thoại hay dính dấu cách.

### 3.3 Đường đi của dữ liệu tự quay

```mermaid
flowchart LR
    A["Video trên Drive"] --> B["tải zip<br/>giải nén vào<br/>data/class2_money/videos*"]
    B --> C["xu_ly_video.py<br/>3 khung lấy 1, bỏ khung mờ"]
    C --> D["soat_dau_cuoi.py --ve<br/>ảnh soát 12 khung đầu/cuối"]
    D --> E["cat_dau_cuoi.csv<br/>(người soát)"]
    E --> F["soat_dau_cuoi.py --ghi<br/>đầu/cuối chưa có tờ → nền hoặc bỏ"]
    F --> G["tao_danh_sach.py<br/>chia tập theo TỜ và BUỔI"]
    G --> H["prepare_single.py<br/>single.npz, single_b04.npz<br/>(ảnh 96×96)"]
```

### 3.4 Chia tập: theo tờ và theo buổi, không theo khung

Hai khung liền nhau của cùng một video gần như giống hệt. Chia ngẫu nhiên theo khung sẽ làm test "nhìn thấy" ảnh train, độ chính xác
ảo. Vì vậy **một tờ và một buổi chỉ thuộc một tập**:

| Tờ | Tập | | Buổi / video nền | Tập |
|---|---|---|---|---|
| `t01`, `t02`, `t03`, `t07` | train | | `b01` (trừ `b01_ghe` nền) | train |
| `t04` | val | | `b01_ghe` (nền) | val |
| `t05`, `t06`, `t08`, 5.000 `t07` | test | | `b02`, `b04_trongtay` | test |

`prepare_single.py` cảnh báo nếu tờ và buổi mâu thuẫn ở tập test, và `data.py` kiểm tra không có ảnh trùng giữa các tập.

### 3.5 Các phiên bản dữ liệu

So sánh công bằng: khi đổi dữ liệu thì **đặt tên phiên bản mới** và chạy lại đúng công thức huấn luyện.

| Phiên bản | Nguồn | Số khung (train / val / test) | Ghi chú |
|---|---|---|---|
| D1 | 4 bộ GitHub | 12.536 / 2.366 / 3.939 | sàng lọc kiến trúc vòng 1 |
| D2 | D1 + BlindTrix | 36.012 tổng | sàng lọc vòng 2, chung kết đầu |
| D3 | D2 + `single` (b01, b02) | 51.758 / 13.793 / 24.079 | test thêm tự quay b02 |
| D4 | như D3 nhưng khung tự quay cắt sát tờ theo hộp YOLO | – | thử hướng C, bỏ (mục 10.1) |
| **D5** | D3 + `single_b04` | **53.938 / 13.793 / 26.324** | dữ liệu của mô hình chốt |

![Số khung theo lớp và tập (D1)](../figures/so_do/bd_du_lieu.png)

*Hình 3.1 – Số khung theo lớp của D1 (`model/ve_hinh/ve_bieu_do.py`). Mỗi batch huấn luyện lấy khoảng 1/4 là nền, phần còn lại chia đều
9 mệnh giá (`config.BG_SHARE`), nên lớp ít ảnh vẫn được học đủ.*

### 3.6 Chất lượng ảnh buổi b04

Đo trên 1/10 số khung (`docs/quan_ly/NHAT_KY.md` 21:00 19/12):

| Nguồn | Độ sáng trung bình (0–255) | Điểm ảnh ≥ 250 |
|---|---|---|
| `single_b04` | 219 | **46,7 %** (cháy sáng) |
| `single` (b01, b02) | 161 | 15,6 % |

Ảnh b04 cháy sáng làm nhạt màu, là giả thuyết cho các cặp nhầm cùng tông màu (mục 9.4). Khi demo, camera Pi nên **khóa phơi sáng ở mức
không cháy**.

Chi tiết: [`docs/thiet_ke/DU_LIEU.md`](../docs/thiet_ke/DU_LIEU.md), [`02_DU_LIEU.md`](02_DU_LIEU.md).

---

## 4. Tiền xử lý ảnh

Pi và Python phải xử lý ảnh **giống hệt nhau**, nếu không ảnh gửi sang FPGA khác ảnh mô hình đã học. Cả hai cùng import
`model/chung/preprocess.py`:

```
khung camera (H, W, 3) --cắt ô vuông giữa--> (s, s, 3) --thu về 96 (lưu trong .npz)--> --thu về 64 (đưa vào mạng)-->
```

```python
# model/chung/preprocess.py (trích nguyên văn)
def crop_center_square(frame, roi=None):
    h, w = frame.shape[:2]
    if roi is None:
        s = min(w, h)
        roi = ((w - s) // 2, (h - s) // 2, s)       # ô vuông giữa khung
    x0, y0, s = roi
    return np.ascontiguousarray(frame[y0:y0 + s, x0:x0 + s]), roi

def prepare_input(frame_rgb, img_size, gray, roi=None):
    """Khung hình RGB -> ảnh đưa vào mạng (uint8). Trả về (ảnh, roi). Pi gọi đúng hàm này."""
    sq, roi = crop_center_square(frame_rgb, roi)
    return to_net(resize(sq, config.STORE_SIZE), img_size, gray), roi   # 96 rồi 64, bilinear của Pillow
```

Lúc huấn luyện, bước cuối thay bằng tăng cường ngẫu nhiên (`model/chung/data.py`): cắt ngẫu nhiên, xoay (không lật gương), đổi sáng, **lệch cân bằng trắng
từng kênh** (`WB_JITTER = 0.25`) và đổi độ bão hòa. Lý do: bộ test `hoang1910` ám hồng tím. Thí nghiệm 12/12 trên `M8_32c`: tắt lệch màu
được 41,9 % trên test khác nguồn, bật được 51,1 %.

Ảnh gửi FPGA: 64×64×3 byte **theo hàng, mỗi điểm R, G, B**. `spi_slave` trên FPGA tự đổi sang thứ tự (kênh, hàng, cột) của bộ đệm.

---

## 5. Mô hình CNN: sàng lọc 12 kiến trúc và chọn M16

### 5.1 Các họ kiến trúc

Ràng buộc chung của repo: chỉ Conv 3×3, ReLU, MaxPool 2×2, Linear; ra 10 logit, phần cứng lấy argmax. Định nghĩa trong
`model/chung/config.py`, mỗi phần tử là `(số kênh ra, có pool không)`:

```python
ARCHS = {
    "T4":  ((4, P), (8, P), (16, P), (16, P)),                 # rất nhỏ
    "M8":  ((8, P), (16, P), (32, P), (32, P)),                # đề xuất ban đầu
    "M12": ((12, P), (24, P), (48, P), (48, P)),               # rộng 1,5 lần
    "M16": ((16, P), (32, P), (64, P), (64, P)),               # rộng 2 lần  <- CHỌN
    "D8":  ((8, P), (16, P), (32, P), (32, P), (64, F)),       # thêm conv ở 4×4
    "E8":  ((8, P), (16, P), (32, P), (32, F), (64, P)),       # cặp conv kép ở 8×8
    "P5":  ((8, P), (16, P), (32, P), (32, P), (64, P)),       # 5 lần pool
    "B3c": ((16, P), (32, P), (64, P), (128, F)),              # kiến trúc Class 1, ảnh 32×32
}
```

Tên lượt chạy: `<kiến trúc>_<cỡ ảnh><c|g>[_tag]`. Ví dụ `M16_64c_ck5_s2_w4f8`: M16, ảnh 64 màu, tag `ck5` (chung kết lần 5 = D5),
seed thứ 2, QAT INT4 (`w4`) giữ conv1 và fc INT8 (`f8`).

### 5.2 Sàng lọc trên ảnh công khai

![Sàng lọc 12 kiến trúc](../figures/so_do/bd_kien_truc.png)

*Hình 5.1 – Đúng trên test khác nguồn (`hoang1910`) của 12 kiến trúc, dữ liệu D1 (xanh) và D2 (cam), mô hình float
(`docs/ket_qua/so_sanh_kien_truc.md`). Mạng rộng hơn tận dụng thêm dữ liệu tốt hơn: M16 tăng từ 67,1 % lên 77,3 % khi thêm BlindTrix, E8 gần
như không tăng.*

Hai mạng vào chung kết: **M16** (đúng nhất) và **E8** (nhẹ nhất trong nhóm khá: 5,0 triệu MAC).

### 5.3 Vòng chung kết: ba bản số nguyên mỗi mạng

![Chung kết D2](../figures/so_do/bd_chung_ket.png)

*Hình 5.2 – Chung kết đầu (D2): PTQ INT8, QAT INT8, QAT INT4 (conv1, fc INT8). Mọi số là golden số nguyên. M16 INT4 có rủi ro một lần
nhìn thấp nhất (11,8 %).*

Kết quả chung kết D5 (dữ liệu chốt), `docs/ket_qua/chung_ket_d5.md`:

| Biến thể | Bản số nguyên | Trọng số KB | Triệu MAC | Đúng test % | hoang1910 % | b04 % | Đọc sai sau bỏ phiếu (val) % |
|---|---|---|---|---|---|---|---|
| `M16_64c_ck5_s2` | PTQ INT8 | 71,3 | 13,58 | 48,2 | 85,9 | 83,3 | 0,9 |
| `M16_64c_ck5_s2_q8` | QAT INT8 | 71,3 | 13,58 | 48,3 | 85,7 | 85,4 | 0,9 |
| **`M16_64c_ck5_s2_w4f8`** | **QAT INT4/INT8** | **41,4** | 13,58 | **48,3** | **86,7** | 83,3 | **0,7** |
| `E8_64c_ck5` | PTQ INT8 | 44,5 | 5,02 | 43,2 | 80,4 | 79,3 | 0,7 |
| `E8_64c_ck5_q8` | QAT INT8 | 44,5 | 5,02 | 44,0 | 82,1 | 81,1 | 0,8 |
| `E8_64c_ck5_w4f8` | QAT INT4/INT8 | 27,8 | 5,02 | 43,8 | 80,0 | 78,2 | 0,8 |

"Đúng test %" chung thấp (khoảng 48 %) vì tập test có 20.140 khung tự quay ở bếp và ban công (đọc kém, mục 9.3); phải đọc theo từng nguồn.

### 5.4 Vì sao chọn `M16_64c_ck5_s2_w4f8`

- **Quy tắc INT4** (đặt trước khi thí nghiệm): chỉ dùng INT4 nếu độ chính xác giảm ≤ 1 điểm và tỉ lệ đọc sai không tăng.
  M16: test 48,3 % so với PTQ 48,2 %; đọc sai 0,7 % so với 0,9 %, **đạt**. E8: đọc sai tăng 0,7 → 0,8 %, **trượt**, nên E8 giữ INT8.
- Chênh lệch đọc sai 0,2 điểm chỉ khoảng 3 video trên 1.565 video val, nằm trong dao động ngẫu nhiên. Vì vậy ghi là INT4
  **"không kém hơn"**, không ghi là "an toàn hơn".
- Trọng số 41,4 KB thay vì 71,3 KB, giảm rủi ro thiếu BRAM (đã kiểm chứng ở mục 11.5).
- Cách gọi khi trình bày: **lượng tử hóa hỗn hợp INT4/INT8 có quy tắc chấp nhận**. Đây không phải kỹ thuật mới (đã có nhiều công trình
  công bố). Chưa kiểm chứng các đội thi trước có làm INT4 hay không.

### 5.5 Mạng M16 chi tiết

```mermaid
flowchart LR
    I["Ảnh 64×64×3<br/>uint8"] --> C1["conv1 3×3, 16 kênh<br/>ReLU, pool<br/>INT8"]
    C1 -->|"32×32×16"| C2["conv2 3×3, 32 kênh<br/>ReLU, pool<br/>INT4"]
    C2 -->|"16×16×32"| C3["conv3 3×3, 64 kênh<br/>ReLU, pool<br/>INT4"]
    C3 -->|"8×8×64"| C4["conv4 3×3, 64 kênh<br/>ReLU, pool<br/>INT4"]
    C4 -->|"4×4×64 = 1024"| FC["Linear 1024→10<br/>INT8"]
    FC --> O["10 logit int32<br/>argmax → lớp<br/>nhất − nhì → margin"]
```

| Tầng | Vào | Ra (sau pool) | Trọng số | Tham số | MAC | Bit trọng số |
|---|---|---|---|---|---|---|
| conv1 | 64×64×3 | 32×32×16 | [16, 3, 3, 3] | 448 | 1.769.472 | 8 |
| conv2 | 32×32×16 | 16×16×32 | [32, 16, 3, 3] | 4.640 | 4.718.592 | 4 |
| conv3 | 16×16×32 | 8×8×64 | [64, 32, 3, 3] | 18.496 | 4.718.592 | 4 |
| conv4 | 8×8×64 | 4×4×64 | [64, 64, 3, 3] | 36.928 | 2.359.296 | 4 |
| fc | 1024 | 10 | [10, 1024] | 10.250 | 10.240 | 8 |
| **Tổng** | | | | **70.762** | **13.576.192** | |

Padding 1 ở mọi conv nên cạnh không đổi trước pool. MAC = cạnh vào² × kênh ra × kênh vào × 9 (fc: 1024 × 10).

Chi tiết: [`12_SO_SANH_KIEN_TRUC.md`](12_SO_SANH_KIEN_TRUC.md), [`docs/thiet_ke/model_spec.md`](../docs/thiet_ke/model_spec.md).

---

## 6. Huấn luyện

| Tham số (`model/chung/config.py`) | Giá trị |
|---|---|
| Bộ tối ưu | AdamW, lr 2e-3, weight decay 1e-4 |
| Epoch | 40 (float) + 12 (QAT, lr 2e-4) |
| Batch | 128, khoảng 1/4 là nền |
| Seed | 2027 (seed thứ 2: tag `_s2`) |
| Tăng cường | cắt, xoay (không lật gương), sáng, lệch cân bằng trắng ±0,25, bão hòa 0,6–1,3 |

```bash
# trong class2_money/ (WSL, venv ~/eda-venv)
python model/huan_luyen/train.py --arch M16 --img 64 --epochs 40 --tag ck5 --seed 2027 \
    --sources pub_anh10010,pub_blindtrix,pub_hoang1910,pub_monhauvd,pub_trongdat102,single,single_b04
# vòng chung kết đầy đủ (2 seed × PTQ, QAT8, QAT4, chọn ngưỡng, golden số nguyên): khoảng 10 giờ trên CPU laptop
nohup python model/huan_luyen/chung_ket.py --only M16_64c,E8_64c --name d5 --tag ck5 \
    --sources pub_anh10010,pub_blindtrix,pub_hoang1910,pub_monhauvd,pub_trongdat102,single,single_b04 > ~/chung_ket_d5.log 2>&1 &
```

**Luôn ghi `--sources` rõ ràng.** `data.available_sources()` tự lấy mọi file `.npz` trong `data/class2_money/`, nên thiếu `--sources` sẽ
lẫn nguồn mới vào mà không biết.

![Đường học M16 D5](../figures/huan_luyen/train_M16_64c_ck5_s2.png)

*Hình 6.1 – Loss và độ đúng theo epoch của `M16_64c_ck5_s2` (float), tự sinh bởi `train.py`.*

Trên Python 3.14 của laptop, DataLoader nhiều tiến trình phải dùng `multiprocessing_context="fork"` (mặc định `forkserver` gây lỗi
"pickle data was truncated" khi dữ liệu lớn); `train.py` đã sửa.

Chi tiết: [`04_HUAN_LUYEN.md`](04_HUAN_LUYEN.md), [`docs/thiet_ke/HUAN_LUYEN_DANH_GIA.md`](../docs/thiet_ke/HUAN_LUYEN_DANH_GIA.md).

---

## 7. Lượng tử hóa số nguyên (INT8, INT4) và golden bit-exact

### 7.1 Định dạng số

| Đại lượng | Kiểu | Thang |
|---|---|---|
| Ảnh vào | uint8 | x = pixel / 2^8 (f = 8) |
| Activation giữa các tầng | uint8 (sau ReLU) | 2^-f_out, f_out chọn theo phân vị 99,99 % trên 1.000 ảnh train |
| Trọng số | INT8 (−127..127) hoặc INT4 (−7..7) | 2^-fw |
| Bias, bộ cộng dồn | int32 | 2^-(f_in + fw) |
| Logit | int32 | 2^-13 (mô hình chốt) |

Mọi thang là **lũy thừa của 2**, nên đổi thang chỉ là **dịch bit**, phần cứng không cần bộ nhân hay bộ chia.

### 7.2 Công thức một tầng conv (giống hệt nhau ở Python và RTL)

```
acc   = bias + Σ_c Σ_(ky,kx) x[c, h+ky, w+kx] · W[o, c, ky, kx]        (int32)
y     = clamp((acc + 2^(s−1)) >> s, 0, 255)      với s = f_in + fw − f_out   (ReLU + bão hòa uint8, làm tròn)
y_out = max của ô 2×2                                                        (MaxPool)
```

Code chuẩn (`model/chung/golden_int.py`), là "đáp án" cho mọi testbench:

```python
def requant_relu(acc, shift):
    if shift > 0:
        acc = (acc + (1 << (shift - 1))) >> shift       # >> của NumPy trên số âm là dịch số học (giữ dấu)
    return np.clip(acc, 0, 255)
```

**Ví dụ tính tay.** Tầng conv2 của mô hình chốt có `shift = 4`. Một điểm có `acc = 1.000` thì `y = (1.000 + 8) >> 4 = 1.008 / 16 = 63`
(lấy phần nguyên). Nếu `acc = −50` thì `(−50 + 8) >> 4 = −3`, sau clamp còn 0 (ReLU).

Tham số thật của mô hình chốt (`model/exports/export_M16_64c_ck5_s2_w4f8/README.md`):

| Tầng | Trọng số | f_in | fw | f_out | shift |
|---|---|---|---|---|---|
| conv1 | INT8 | 8 | 4 | 5 | 7 |
| conv2 | INT4 | 5 | 4 | 5 | 4 |
| conv3 | INT4 | 5 | 4 | 6 | 3 |
| conv4 | INT4 | 6 | 4 | 6 | 4 |
| fc | INT8 | 6 | 7 | – | – |

### 7.3 Ba cách lượng tử hóa đã so

| Cách | Làm gì | Tag |
|---|---|---|
| PTQ INT8 | Học float xong, chọn thang rồi làm tròn trọng số | (không tag) |
| QAT INT8 | Tinh chỉnh 12 epoch có giả lập làm tròn (fake quant) | `_q8` |
| QAT INT4 hỗn hợp | Như QAT nhưng trọng số conv2–conv4 chỉ 15 mức (−7..7); conv1 (ảnh vào) và fc (logit) giữ 8 bit vì nhạy nhất | `_w4f8` |

### 7.4 Xuất cho RTL

```bash
python model/luong_tu/export.py --run M16_64c_ck5_s2_w4f8 --n 20 --rtl
```

| File (`model/exports/export_M16_64c_ck5_s2_w4f8/`) | Nội dung |
|---|---|
| `qparams.npz` | Trọng số, bias, shift của mọi tầng (golden đọc file này) |
| `layers.mem`, `layers.json` | Bảng mô tả tầng: type, in_ch, out_ch, in_size, pool, shift, wbits, w_base, b_base (9 từ 16 bit mỗi tầng) |
| `weights/all_w.mem` | Mỗi dòng 1 trọng số 8 bit (INT4 mở rộng dấu); dùng cho `tb_conv_engine` |
| `weights/all_w36.mem`, `all_w36_b0..8.mem` | ROM **đóng gói 36 bit** (mục 11.5), cả bản chia 9 bank |
| `weights/all_b.mem` | Bias int32 |
| `testvec/imgXX_*.mem` | 20 ảnh kiểm thử: ảnh vào, đầu ra từng tầng, 10 logit, (lớp, margin) |
| `nguong*.json` | Các bộ ngưỡng bỏ phiếu (mục 8) |

`--rtl` chép bản ROM sang `rtl/rom/` (nơi `money_top` và Vivado nạp).

Chi tiết: [`06_LUONG_TU_HOA_PHAN_CUNG.md`](06_LUONG_TU_HOA_PHAN_CUNG.md).

---

## 8. An toàn: ngưỡng margin, bỏ phiếu, kiểm tra theo lần giơ tờ

### 8.1 Ba lớp bảo vệ

1. **Margin** = logit lớn nhất − logit lớn nhì (đổi sang số thực). Một lần nhìn chỉ "chắc" khi margin ≥ T.
2. **Bỏ phiếu K/N**: chỉ nói mệnh giá c khi trong N lần nhìn gần nhất có ít nhất K lần chắc và cùng là c.
3. **Không nói lại** cùng một tờ cho tới khi tờ rời khung (thấy nền 3 lần liên tiếp). Có tiền mà 12 lần vẫn chưa quyết được thì nói
   "chưa rõ, đưa lại gần" một lần.

```python
# model/chung/bo_phieu.py – dùng chung cho Pi và cho chấm điểm
bp = BoPhieu(T={0: 2.0, 1: 2.75, 3: 3.25, 4: 2.5}, K=4, N=7)   # ngưỡng chốt (mục 8.4)
for lop, margin in ket_qua_tung_khung:
    su_kien = bp.cap_nhat(lop, margin)      # None, ("doc", lớp) hoặc ("chua_ro", None)
```

**Ví dụ chạy tay** với T = 2, K/N = 4/7 (mỗi ô là (lớp, margin) của một lần nhìn; `-` = không chắc):

| Lần | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Kết quả | (5, 3,1) | (9, 1,2) | (5, 2,6) | (5, 0,8) | (5, 4,0) | (5, 2,2) | (5, 3,3) |
| Phiếu | 5 | – | 5 | – | 5 | 5 | 5 |
| Số phiếu cho 5 trong cửa sổ | 1 | 1 | 2 | 2 | 3 | **4 → nói "hai mươi nghìn"** | 5 (đã nói, im) |

Lần 2 mạng đoán 500.000 nhưng margin 1,2 < 2 nên không được tính. Đó là cơ chế chặn đọc sai.

### 8.2 Các thước đo

| Thước đo | Định nghĩa |
|---|---|
| Đúng (từng khung) | % khung có argmax đúng lớp |
| Rủi ro một lần nhìn | Trong các khung chắc (lớp ≠ nền, margin ≥ T), % khung sai mệnh giá |
| Độ phủ | % khung có tiền được tính là chắc |
| **Đọc sai** (sau bỏ phiếu) | % **lần giơ tờ** mà thiết bị nói ít nhất một mệnh giá khác mệnh giá thật |
| Đọc được | % lần giơ tờ mà thiết bị nói đúng mệnh giá |
| Đọc nhầm trên nền | Số lần thiết bị nói mệnh giá khi trước camera không có tiền |

`model/danh_gia/kiem_tra_an_toan.py` cắt mỗi video thành các **đoạn 5 giây**, mỗi đoạn là một lần giơ tờ (bộ bỏ phiếu bắt đầu lại), rồi chạy
đúng `bo_phieu.py` trên **golden số nguyên** (kết quả bằng FPGA). Mục tiêu đề xuất: đọc sai ≤ 1 %.

### 8.3 Cỡ mẫu và cận trên 95 %

Với k lần đọc sai trên n lần thử, cận trên Wilson 95 % là

```
p̂ = k/n,   z = 1,96
cận trên = [p̂ + z²/(2n) + z·√(p̂(1−p̂)/n + z²/(4n²))] / (1 + z²/n)
```

| n (lần giơ tờ) | 0 lần sai → cận trên |
|---|---|
| 48 (test b04 hiện có) | 7,4 % |
| 200 | 1,9 % |
| 300 | 1,3 % |
| 381 | 1,0 % (370 lần: 1,03 %) |

Muốn **chứng minh** đọc sai ≤ 1 % cần khoảng 380 lần giơ tờ không sai lần nào (381 lần, khoảng 32 phút video test ở cảnh chuẩn; số 370 ghi trước đây cho cận trên 1,03 %). Nhóm quyết
định không quay thêm (20/12), nên báo cáo ghi tỉ lệ kèm cận trên, **không khẳng định "≤ 1 %"**.

### 8.4 Chọn ngưỡng: ba bộ đã thử

| Bộ ngưỡng | Chọn trên | Test b04: đọc sai (cận trên) | Đọc đúng | Chưa rõ | Test b02: đọc sai |
|---|---|---|---|---|---|
| Cũ: T = 1,49, 3/5 (`chon_nguong.py`) | val mọi nguồn, theo video | 6,2 % (16,8 %) | 89,6 % | 2,1 % | 54,0 % |
| An toàn chung: T = 2, 4/7 (`--quet`) | val tự quay b01, đoạn 5 s | 4,2 % (14,0 %) | 89,6 % | 4,2 % | 43,0 % |
| **Theo mệnh giá** (`--theo-lop`) | val mọi nguồn D5, từng khung | **2,1 % (10,9 %)** | 87,5 % | 8,3 % | 41,8 % |

![So sánh ba bộ ngưỡng](../figures/so_do/hd_nguong.png)

*Hình 8.1 – Đọc sai (trái, có cận trên 95 %) và đọc đúng (phải) trên test b04, 48 lần giơ tờ, golden số nguyên
(`docs/an_toan_M16_64c_ck5_s2_w4f8*.md`).*

**Vì sao bộ cũ lạc quan:** `chon_nguong.py` chọn trên val gồm mọi nguồn, phần lớn là ảnh công khai rời rạc (không thành chuỗi khung),
nên hiếm khi đủ K phiếu và gần như không bao giờ "đọc sai". Con số 0,7 % trên val đó không phản ánh khi chạy trên video.

**Ngưỡng theo mệnh giá** (chốt, `export_M16_64c_ck5_s2_w4f8/nguong_theo_lop.json`): với mỗi lớp c, chọn T_c nhỏ nhất (không dưới 2)
sao cho trong các khung val "chắc" đoán ra c, tỉ lệ sai ≤ 2 % (tham số chọn trước, không chỉnh theo test):

| Mệnh giá đọc ra | Sai % ở T = 2 | T riêng | Sai % ở T riêng |
|---|---|---|---|
| 1.000 | 3,0 | **2,75** | 1,1 |
| 5.000 | 5,3 | **3,25** | 1,1 |
| 10.000 | 2,7 | **2,5** | 1,7 |
| các mệnh giá khác | ≤ 1,8 | 2 | ≤ 1,8 |

K/N = 4/7. Ngưỡng riêng của 5.000 chặn được hai lỗi 20.000 → 5.000 và 500.000 → 5.000.

Lệnh:

```bash
python model/danh_gia/kiem_tra_an_toan.py --quet               # quét 64 bộ (T, K/N) trên val tự quay -> nguong_an_toan.json
python model/danh_gia/kiem_tra_an_toan.py --theo-lop           # ngưỡng theo mệnh giá trên val -> nguong_theo_lop.json
python model/danh_gia/kiem_tra_an_toan.py --nguong theo_lop    # chấm test bằng bộ đó -> docs/ket_qua/an_toan_<run>_theo_lop.md
```

**Không chọn ngưỡng trên test.** Lỗi 500.000 → 20.000 còn lại có margin cao (mô hình tin chắc mà sai) và không xuất hiện trên val, nên
ngưỡng của 20.000 giữ ở 2. Nâng tay theo test thì số liệu sẽ lạc quan giả.

Chi tiết: [`05_BO_PHIEU_AN_TOAN.md`](05_BO_PHIEU_AN_TOAN.md), [`docs/ket_qua/quet_nguong_M16_64c_ck5_s2_w4f8.md`](../docs/ket_qua/quet_nguong_M16_64c_ck5_s2_w4f8.md).

---

## 9. Kết quả mô hình chốt

### 9.1 Theo nguồn test

![Theo nguồn test D3 và D5](../figures/so_do/hd_nguon_d3_d5.png)

*Hình 9.1 – M16 PTQ INT8, golden số nguyên, đúng từng khung theo nguồn test (`docs/ket_qua/chung_ket_d3.md`, `docs/ket_qua/chung_ket_d5.md`). Thêm b04
vào train không làm hỏng nguồn khác (hoang1910 −0,6 điểm, b02 −2 điểm).*

### 9.2 Theo mệnh giá trên cảnh chuẩn b04

![Theo mệnh giá trên b04](../figures/so_do/hd_b04_menh_gia.png)

*Hình 9.2 – Mô hình float, một lần nhìn, cùng cách đo cho D3 (chưa từng thấy cảnh b04) và D5 (`docs/phan_tich_M16_64c_ck*_b04.md`).
Khung có tiền đọc đúng: 78,1 % → 84,0 %. Mạng chưa học cảnh b04 vẫn đọc tốt hơn hẳn cảnh bếp, ban công, đó là bằng chứng cho quyết
định dùng cảnh chuẩn.*

### 9.3 Cảnh nền rối (bếp, ban công) vẫn kém

| Cảnh test | Đúng từng khung (D5, M16 INT4) | Đọc sai sau bỏ phiếu (ngưỡng chốt) |
|---|---|---|
| hoang1910 (ảnh công khai) | 86,7 % | – (ảnh rời, không có chuỗi) |
| tự quay b02 (bếp, ban công) | 36,8 % | 41,8 % (402 lần giơ tờ) |
| **b04 (tường cố định)** | **83,3 %** | **2,1 %** (48 lần giơ tờ) |

Ở ban công, mạng hay đọc mọi tờ thành 100.000 (nền cây xanh, cùng tông với tờ 100.000). Phân tích màu không thấy lệch sáng hay lệch màu
đáng kể giữa các cảnh, nên nguyên nhân là **đồ vật nền** chứ không phải ánh sáng. Vì vậy chốt điều kiện dùng: **tường trơn, đèn cố định,
camera cố định**.

### 9.4 Các cặp nhầm còn lại

![Ma trận nhầm lẫn b04](../figures/nham_lan/nham_M16_64c_ck5_s2_single_b04_test.png)

*Hình 9.3 – Ma trận nhầm lẫn M16 D5 trên test b04 (float, từng khung).*

| Thật | Đoán nhầm thành | Tỉ lệ trong mệnh giá (từng khung) | Chênh tiền |
|---|---|---|---|
| 500.000 | 20.000 | 30 % | −480.000 đ |
| 2.000 | 1.000 | 27 % | −1.000 đ |
| 50.000 | 10.000 | 21 % | −40.000 đ |
| 20.000 | 5.000 | 12 % | −15.000 đ |

Lỗi dồn vào **cặp màu gần nhau**. Giả thuyết (chưa kiểm chứng): ảnh b04 cháy sáng làm nhạt màu. Sau bỏ phiếu + ngưỡng theo mệnh giá,
trên 48 lần giơ tờ chỉ còn **1 lần 500.000 → 20.000**.

---

## 10. Các hướng đã thử và bỏ

Ghi lại để trả lời giám khảo "đã thử gì khác?" và để không làm lại.

### 10.1 Hướng C: cắt sát tờ bằng bộ tìm tờ (14–15/12)

Ý tưởng: thay vì cắt ô vuông giữa, dùng bộ tìm tờ để cắt sát tờ rồi mới phân loại. Giáo viên YOLOv8n (một lớp "tờ", chỉ dùng để gán
nhãn, không chạy trên thiết bị) đạt mAP50 0,987 trên val công khai, nhưng trên khung tự quay có tới 79 % khung nền bị gán nhầm hộp
(miếng dán tủ lạnh). Kết quả đọc đúng trên mọi khung (`docs/ket_qua/doc_mot_to_test.md`, `doc_mot_to_val.md`):

| Cách | val | test bếp | test ban công |
|---|---|---|---|
| **Ô vuông giữa** (`thang`, đang dùng) | **66,5 %** | **48,8 %** | **32,8 %** |
| Bộ tìm tờ L8 → cắt → phân loại (`chuoi`) | 30,0 % | 27,8 % | 23,1 % |
| Cắt theo hộp giáo viên (`hop_gv`, trần trên của hướng C) | 61,3 % | 46,1 % | 23,4 % |

Kể cả với hộp hoàn hảo của giáo viên, cắt sát vẫn không hơn ô vuông giữa, nên **dừng hướng C**. Mạng L8 giữ lại cho chế độ 2.

### 10.2 Chế độ 2 (nhiều tờ)

Mạng `L8` kiểu FOMO (ảnh xám 96×96, lưới 12×12, 3 lớp nền / thân tờ / tâm tờ) dùng chung lõi với bộ phân loại. Đã có code và thí nghiệm
(`13_CHE_DO_2.md`), chưa đưa lên FPGA. RTL còn dư 12 RAMB36 và khoảng 10.600 LUT cho việc này.

### 10.3 Hướng đếm xe (dừng 20/12)

Hướng đếm và định vị xe kiểu FOMO là hướng chính trước 10/12. Nhóm bỏ hẳn ngày 20/12; ngày 23/12 thư mục `class2_vehicle/`
được gỡ khỏi nhánh `main` cho gọn (lịch sử git vẫn còn). Những gì `class2_money/` cần (quy trình lượng tử hóa, golden, xuất `.mem`,
SPI, chương trình Pi) đã nằm sẵn trong `class2_money/`, không còn phụ thuộc thư mục cũ.

### 10.4 Những thứ khác đã bỏ

| Thử | Kết quả | Lý do bỏ |
|---|---|---|
| E8 INT4 | đọc sai tăng 0,7 → 0,8 % | trượt quy tắc INT4 |
| Cân bằng trắng gray-world trước khi vào mạng | 45,0 % (kém hơn 51,1 % của lệch màu ngẫu nhiên) | kém hơn |
| Ảnh xám (`M8_64g`) | 43,2 % trên D1 (màu: 61,1 %) | màu là thông tin quan trọng |
| Quay buổi b05 để có val cảnh chuẩn | – | nhóm quyết định không quay (20/12) |

---

## 11. Phần cứng (RTL) trên XC7S25

### 11.1 Tài nguyên của chip

| | XC7S25CSGA225-1 |
|---|---|
| LUT / FF | 14.600 / 29.200 |
| DSP48E1 | 80 |
| Block RAM | 45 RAMB36 (khoảng 202 KB) |
| LUT dùng làm RAM | 5.000 |
| Clock trên ZERO7 | 20 MHz ở chân B13 |

### 11.2 Sơ đồ khối RTL

```mermaid
flowchart TB
    subgraph TOP["money_top (rtl/money_top.v)"]
        SPI["spi_slave<br/>lệnh RUN / STATUS / RESULT / LOGITS<br/>đổi RGB theo hàng → (kênh, hàng, cột)"]
        subgraph CORE["money_core (điều khiển tầng theo layers.mem)"]
            BA["bộ đệm A<br/>32 KB, 8 RAMB36"]
            BB["bộ đệm B<br/>32 KB, 8 RAMB36"]
            CONV["conv_engine<br/>8 làn × mac9 (9 DSP)<br/>RAM trọng số các làn: 8 RAMB36"]
            FCE["fc_engine<br/>1 MAC/chu kỳ"]
            ARG["argmax_margin"]
            UNP["giải nén INT4 → 8 bit<br/>đổi địa chỉ từ → dòng"]
        end
        WROM["wrom36<br/>9 bank × 1024 × 36 bit<br/>9 RAMB36"]
        BROM["rom_sync: bias"]
        DROM["rom_sync: bảng tầng"]
        LG["10 logit, bộ đếm chu kỳ,<br/>reset khi bật nguồn, LED"]
    end
    SPI -->|"ghi ảnh"| BA
    BA <-->|"ping-pong theo tầng"| CONV
    CONV <--> BB
    BA --> FCE
    BB --> FCE
    FCE --> ARG
    WROM --> UNP --> CONV
    UNP --> FCE
    BROM --> CONV
    DROM --> CORE
    ARG --> LG --> SPI
```

### 11.3 Các module

| File (`rtl/`) | Làm gì | Ghi chú |
|---|---|---|
| `mac9.v` | 9 phép nhân x·w song song + cộng dồn | 9 DSP48 mỗi làn; có bản WBITS = 4 |
| `requant.v` | `clamp((acc + 2^(s−1)) >> s, 0, 255)` | đúng công thức mục 7.2 |
| `conv_engine.v` | Một tầng conv 3×3 + ReLU + pool, 8 kênh ra song song | địa chỉ tính bằng bộ đếm và phép cộng, không nhân (tiết kiệm 7 DSP) |
| `fc_engine.v` | Tầng Linear, 1 MAC mỗi chu kỳ | |
| `argmax_margin.v` | Lớp lớn nhất và margin | |
| `money_core.v` | Chạy lần lượt các tầng theo `layers.mem`, 2 bộ đệm ping-pong, ROM đóng gói | |
| `wrom36.v` | ROM trọng số 2 cổng, 9 bank | mục 11.5 |
| `rom_sync.v` | ROM 1 cổng (bias, bảng tầng) | |
| `spi_slave.v` | SPI chế độ 0 theo `pi/spi_link.py` | mục 11.6 |
| `money_top.v` | Top trên ZERO7 | mục 11.2 |

Quy ước: Verilog-2001, một module mỗi file, reset đồng bộ tích cực mức thấp `rst_n`, clock `clk`, định dạng số ghi ở đầu module.

### 11.4 Lõi tính chạy một tầng thế nào

Thứ tự vòng lặp của `conv_engine`: nhóm 8 kênh ra → nạp trọng số và bias của nhóm → từng điểm ra (nếu pool: 4 điểm của ô 2×2) → từng
kênh vào. Cửa sổ 3×3 đọc tuần tự 9 byte (khoảng 13 chu kỳ mỗi cửa sổ: 1 chuẩn bị, 11 đọc, 1 tính; bản H2a). Mỗi chu kỳ 8 làn nhân 9 cặp = 72 MAC.

![Chu kỳ và MAC theo tầng](../figures/so_do/hd_chu_ky_tang.png)

*Hình 11.1 – Trái: số chu kỳ từng tầng đo bằng `tb_conv_engine` (ms ở 20 MHz). Phải: số MAC. conv2 và conv3 chiếm 68 % thời gian. Hiệu
suất khoảng 13,58 triệu MAC / 2,58 triệu chu kỳ = 5,3 MAC/chu kỳ trên 72 bộ nhân, vì đọc cửa sổ tuần tự. Bản H2b (9 bank, 1 chu kỳ mỗi
cửa sổ) sẽ nhanh hơn nhiều lần.*

### 11.5 ROM trọng số INT4 đóng gói

RAMB36 của Spartan-7 có sẵn cổng rộng **36 bit = đúng 9 trọng số × 4 bit**, mà `conv_engine` mỗi lần đọc đúng 9 trọng số (một bộ lọc
3×3).

| Tầng | Một "từ" 9 trọng số chiếm | Bố trí bit |
|---|---|---|
| INT4 | 1 dòng 36 bit | trọng số j ở bit 4j..4j+3 |
| INT8 | 2 dòng liền nhau (72 bit) | dòng chẵn = bit 35..0, dòng lẻ = bit 71..36; trọng số j ở bit 8j..8j+7 |

Đổi địa chỉ (trong `money_core`, chỉ trừ và dịch, không nhân):

```
dòng = pbase + (INT8 ? 2·lệch : lệch),      lệch = địa chỉ từ − w_base/9 của tầng
pbase(tầng i+1) = pbase(i) + (INT8 ? 2 : 1) · (w_base(i+1) − w_base(i)) / 9
```

Giải nén: trọng số INT4 n (4 bit) được mở rộng dấu thành `{n[3], n[3], n[3], n[3], n}`, nên `conv_engine` không phải sửa (bit-exact vì
−7..7 nằm gọn trong 8 bit).

**Ví dụ.** Từ INT4 có 9 trọng số `[1, −2, 3, 0, −7, 7, 0, 0, −1]`. Mỗi số 4 bit bù 2: 1 → `1`, −2 → `e`, 3 → `3`, 0 → `0`, −7 → `9`,
7 → `7`, −1 → `f`. Ghép theo bit thấp trước, dòng 36 bit là `f007903e1` (hex, trọng số 8 ở bên trái).

| Cách lưu | Bit | RAMB36 |
|---|---|---|
| Mọi trọng số 8 bit | 70.596 × 8 = 564.768 | khoảng 18 |
| **Đóng gói** (conv1, fc 8 bit; còn lại 4 bit) | 432×8 + 59.904×4 + 10.260×8 = 325.152 (9.032 dòng) | **9** |

ROM chia **9 bank × 1.024 dòng** (`wrom36.v`, mỗi bank đúng 1 RAMB36 ở chế độ 1K×36). Bản một mảng 9.216 dòng bị Vivado làm tròn độ sâu
lên 16.384 và dùng 18 RAMB36 (lỗi gặp 21/12, mục 13.3).

### 11.6 Giao thức SPI

Raspberry Pi là master, chế độ 0, bit cao trước, mỗi lệnh là **một** giao dịch (CE0 giữ thấp suốt giao dịch).

| Lệnh | Pi gửi | FPGA trả |
|---|---|---|
| `0x10` RUN | `0x10` + 12.288 byte ảnh (theo hàng, R, G, B) | – ; nhận đủ thì tự bắt đầu tính |
| `0x02` STATUS | `0x02, 0x00` | byte thứ 2: bit0 = 1 nếu đã xong |
| `0x03` RESULT | `0x03, 0x00` + 9 byte 0 | từ byte 3: lớp (1 byte), margin (4 byte), số chu kỳ (4 byte), big-endian |
| `0x04` LOGITS | `0x04, 0x00` + 40 byte 0 | 10 logit int32 big-endian |

| Chân ZERO7 | Bank | Pi |
|---|---|---|
| A6 | 15 | GPIO10 (MOSI) |
| A7 | 15 | GPIO9 (MISO) |
| A8 | 15 | GPIO11 (SCLK) |
| D9 | 15 | GPIO8 (CE0) |
| B13 | 15 | clock 20 MHz |
| A10 / B10 | 15 | LED D3 xanh dương (đang tính) / D9 xanh lá (có kết quả); dùng chung GPIO6 / GPIO13 |

**Ràng buộc tốc độ.** `spi_slave` lấy mẫu SCLK bằng clock 20 MHz qua 2 flip-flop đồng bộ, nên cần clock ≥ khoảng 4 lần SCLK. MISO đổi bit
ngay sau khi dò được cạnh lên; trễ dò khoảng 150 ns. Với **SCLK ≤ 4 MHz** (chu kỳ 250 ns) còn khoảng 100 ns dư. `spi_link.py` và
`money_reader.py` mặc định 4 MHz.

**Ràng buộc driver.** `spidev.writebytes2` cắt dữ liệu theo `bufsiz` (mặc định 4.096 byte). Một ảnh 12.289 byte sẽ thành 4 giao dịch, CE0
nhả giữa chừng, FPGA bắt đầu lại từ đầu. **Bắt buộc** thêm `spidev.bufsiz=65536` vào `/boot/firmware/cmdline.txt`.

Chi tiết: [`14_LO_TRINH_PHAN_CUNG.md`](14_LO_TRINH_PHAN_CUNG.md), [`docs/thiet_ke/PHAN_CUNG.md`](../docs/thiet_ke/PHAN_CUNG.md), [`rtl/README.md`](../rtl/README.md).

---

## 12. Kiểm chứng: từ PyTorch tới FPGA khớp từng bit

```mermaid
flowchart LR
    A["PyTorch float<br/>(train.py)"] --> B["quantize.py<br/>PTQ / QAT"]
    B --> C["golden_int.py<br/>chỉ số nguyên NumPy<br/>= ĐÁP ÁN"]
    C --> D["export.py<br/>.mem + 20 ảnh kiểm thử"]
    D --> E["Testbench RTL<br/>iverilog / Verilator"]
    D --> F["FPGA thật<br/>pi/kiem_tra_fpga.py"]
    E -. "so từng byte, từng logit" .-> C
    F -. "so lớp, margin, 10 logit" .-> C
```

Mọi số "đúng %, rủi ro, đọc sai" trong file này đều chấm bằng **golden số nguyên**, nên đó cũng là kết quả FPGA sẽ cho.

| Testbench (`tb/`) | Kiểm gì | Kết quả 21/12 (Verilator 5.032 trên laptop) |
|---|---|---|
| `tb_requant` | 100.000 mẫu `requant` | PASS 100.000/100.000 |
| `tb_mac9` | INT8 và INT4 | PASS 3.000/3.000 điểm ảnh mỗi loại |
| `tb_argmax_margin` | 20.000 nhóm logit | PASS |
| `tb_conv_engine` | 4 tầng conv của mô hình chốt, từng byte | PASS cả 4 tầng |
| `tb_money_core` | Cả mạng, ROM đóng gói | **PASS 20/20 ảnh** (5 tầng, 10 logit), 2.584.200 chu kỳ/ảnh |
| `tb_money_top` | Pi giả lập gửi ảnh qua SPI 4 MHz, đọc kết quả | **PASS 20/20 ảnh** qua SPI |

```bash
cd class2_money
bash tb/chay_tb.sh 2>&1 | grep -E "PASS|FAIL|lint" | grep -v "PASS ảnh"
```

Kết quả đúng: mọi dòng là `lint …: sạch` hoặc `PASS …`, không có `FAIL`. Với Verilator 5, 20 ảnh mô phỏng mất khoảng 30 giây; iverilog
mất khoảng 5 phút mỗi ảnh.

---

## 13. Tổng hợp Vivado: tài nguyên, timing, công suất

### 13.1 Cách chạy

Vivado chạy trên Windows, đọc file trong WSL không ổn định, nên chép thiết kế sang `D:\LSI2027\money_h4` trước:

```bash
# WSL
cp -r class2_money/rtl /mnt/d/LSI2027/money_h4/class2_money/
cp -r vivado /mnt/d/LSI2027/money_h4/
```

```powershell
# PowerShell
cd D:\LSI2027\money_h4
& "D:\fpga\2025.2\Vivado\bin\vivado.bat" -mode batch -source vivado/scripts/synth_xc7s25.tcl -log vivado_money_top.log -nojournal `
    -tclargs money_top class2_money/rtl vivado/constraints/money_top.xdc impl
```

Đối số `impl` chạy tiếp opt, place, phys_opt, route, các báo cáo và bitstream `vivado/build/money_top.bit` (mất khoảng 4–30 phút tùy máy).

### 13.2 Kết quả chính thức (sau route, 21/12)

![Tài nguyên XC7S25](../figures/so_do/hd_tai_nguyen.png)

*Hình 13.1 – Tài nguyên sau route (`reports/vivado_money_top/money_top_route_utilization.rpt`).*

| Khối | LUT | FF | RAMB36 | DSP |
|---|---|---|---|---|
| money_top (tổng) | 3.951 | 2.288 | 33 | 72 |
| ↳ money_core (điều khiển + 2 bộ đệm) | 140 | 232 | 16 | 0 |
| ↳ conv_engine (8 làn mac9 + RAM trọng số làn) | 2.735 | 1.164 | 8 | 72 |
| ↳ wrom36 | – | – | 9 | 0 |

| Hạng mục | Kết quả |
|---|---|
| Timing ở 20 MHz | **WNS +32,0 ns**, WHS +0,03 ns, 0 điểm cuối vi phạm |
| Đường dài nhất | mạng reset (fanout lớn) tới chân RSTP của DSP, gần như toàn là dây; theo slack chạy được tới khoảng 55 MHz (1 / (50 − 32,0) ns), chưa thử |
| Công suất | 0,108 W (động 0,045 W, tĩnh 0,063 W); **ước lượng** vì không có file hoạt động chuyển mạch |
| DRC | 0 lỗi; 72 cảnh báo DPIP-1 (gợi ý thêm thanh ghi đầu vào DSP, không cần ở 20 MHz) |
| Còn trống | 12 RAMB36, khoảng 10.600 LUT, 8 DSP |

### 13.3 Bài học: yosys không thay được Vivado

Lần chạy Vivado đầu (20/12) tổng hợp xong nhưng **place lỗi DRC UTLZ-1**: cần 13.056 ô LUTRAM, chip có 5.000. Yosys ước lượng trước đó
(33 RAMB36, 0 LUTRAM) không bắt được.

| Lỗi | Nguyên nhân | Sửa |
|---|---|---|
| Bộ đệm `buf_a` thành LUTRAM (12.288 ô) | Ghi từ 2 nhánh `if / else if` với 2 địa chỉ khác nhau (ảnh SPI và kết quả conv), Vivado coi là 2 cổng ghi | Gộp thành 1 cổng ghi (chọn địa chỉ và dữ liệu bằng mux trước), mỗi bộ đệm một `always`, gắn `(* ram_style = "block" *)` |
| ROM trọng số 18 RAMB36 | Mảng 9.216 dòng bị làm tròn lên 16.384 | Chia 9 bank × 1.024 dòng |

```verilog
// money_core.v sau khi sửa: đúng 1 cổng ghi + 1 cổng đọc đồng bộ mỗi bộ đệm
wire             wa_img  = img_we && !busy;
wire             wa_en   = wa_img || (cv_we && use_b);
wire [ABITS-1:0] wa_addr = wa_img ? img_addr : cv_waddr[ABITS-1:0];
wire [7:0]       wa_data = wa_img ? img_data : cv_wdata;
always @(posedge clk) begin
    if (wa_en) buf_a[wa_addr] <= wa_data;
    qa <= buf_a[raddr];
end
```

### 13.4 Đối chiếu chân với tài liệu BTC

File `vivado/constraints/money_top.xdc` đối chiếu với `Initialize_20260618_EN.pdf` và `ZERO7FPGA_Connection-table_261109_001.pdf`
(trong `D:\LSI2027\docs\`):

- Ảnh xem trước `Zero7.xdc` (trang 31) ghi "Clock (20MHz, 3.3V) … B13", nên bank 15 là 3,3 V và LVCMOS33 đúng cho mọi chân dùng.
- Chân CFGBVS nối VCC3V3, nên `CFGBVS VCCO`, `CONFIG_VOLTAGE 3.3`.
- JP9, JP11 (CUT) chỉ nối A6, A8 sang QSPI flash; đường tới Pi vẫn nối thẳng.
- Bank 34 (LED D5/D6) không ghi điện áp, nên không dùng; LED chuyển sang bank 15.

---

## 14. Phần mềm Raspberry Pi

| File (`pi/`) | Làm gì |
|---|---|
| `money_reader.py` | Chương trình chính: máy trạng thái, 3 backend `fake` / `golden` / `spi`, đo thời gian; mặc định `--run M16_64c_ck5_s2_w4f8 --nguong-file nguong_theo_lop.json --spi-mhz 4` |
| `spi_link.py` | Giao thức SPI (mục 11.6) |
| `kiem_tra_fpga.py` | Kiểm tra FPGA thật: đọc STATUS, gửi 20 ảnh kiểm thử, so với golden |
| `chuyen_dong.py` | Phát hiện chuyển động nhẹ cho trạng thái CHỜ |
| `doc_so.py` | Đổi số tiền thành câu tiếng Việt (có tự kiểm tra) |
| `am_thanh.py` | Ghép và phát file `.wav` ghi sẵn |

Ba backend giúp làm phần mềm Pi **trước** khi có FPGA: `fake` (kết quả giả xoay vòng, thử camera và loa), `golden` (chạy `golden_int.py`
trên CPU Pi, kết quả giống hệt FPGA nhưng chậm), `spi` (chạy thật trên FPGA).

Cài trên Pi:

```bash
sudo raspi-config                                   # Interface Options -> SPI -> Enable
sudo apt install -y python3-spidev python3-numpy python3-pil
sudo sed -i 's/$/ spidev.bufsiz=65536/' /boot/firmware/cmdline.txt && sudo reboot   # chạy MỘT lần
git clone https://github.com/UIT-CE-3TL/LSI-DESIGN-CONTEST-2027.git && cd LSI-DESIGN-CONTEST-2027/class2_money
python3 pi/kiem_tra_fpga.py              # bước 1: STATUS phải là 0x0 hoặc 0x1
python3 pi/kiem_tra_fpga.py --n 20       # bước 2: 20 ảnh khớp golden, đo thời gian một ảnh
python3 pi/money_reader.py --source camera --backend spi --log pi/log.csv
```

Chi tiết: [`09_PHAN_MEM_PI.md`](09_PHAN_MEM_PI.md), [`pi/README.md`](../pi/README.md).

---

## 15. Chạy lại từ A đến Z

Môi trường: Ubuntu WSL2 (ổ ảo trên D:), user `ngoc_thang`, repo `~/projects/lsi-design-contest-2027`, venv `~/eda-venv` (PyTorch CPU);
Windows có Vivado 2025.2 ở `D:\fpga\2025.2`. Mọi lệnh Python chạy trong `class2_money/`.

| Bước | Lệnh | Ra gì | Thời gian |
|---|---|---|---|
| A. Môi trường | `source ~/eda-venv/bin/activate`; cài `iverilog`, `verilator` (≥ 5), `yosys` | | một lần |
| B. Dữ liệu công khai | `python model/du_lieu/prepare_public.py` | `pub_*.npz` | vài phút |
| C. Video tự quay | `python model/du_lieu/xu_ly_video.py ../data/class2_money/videos_b04 --out ../data/class2_money/frames_b04 --jobs 6` | khung `.jpg` | vài phút |
| D. Soát đầu/cuối | `python model/du_lieu/soat_dau_cuoi.py --frames <thư mục khung> --ve`, rồi `--ghi model/ket_qua/cat_dau_cuoi.csv` | ảnh soát, nhãn nền | |
| E. Chia tập | `python model/du_lieu/tao_danh_sach.py --ghi-de` | `danh_sach_to.csv`, `danh_sach_buoi.csv` | giây |
| F. Đóng gói | `python model/du_lieu/prepare_single.py --frames ../data/class2_money/frames_b04 --name single_b04 --split-file split_b04.csv` | `single_b04.npz` | phút |
| G. Chung kết | `nohup python model/huan_luyen/chung_ket.py --only M16_64c,E8_64c --name d5 --tag ck5 --sources …` | `docs/ket_qua/chung_ket_d5.md`, `export_*` | khoảng 10 giờ |
| H. Phân tích | `python model/danh_gia/phan_tich.py --run M16_64c_ck5_s2 --nguon single_b04 --hau-to b04` | bảng theo nguồn, mệnh giá, ma trận nhầm | phút |
| I. An toàn | `python model/danh_gia/kiem_tra_an_toan.py --quet`; `--theo-lop`; `--nguong theo_lop` | `nguong_*.json`, `docs/an_toan_*.md` | 5–10 phút mỗi lệnh |
| J. Xuất RTL | `python model/luong_tu/export.py --run M16_64c_ck5_s2_w4f8 --n 20 --rtl` | `export_…/`, `rtl/rom/` | phút |
| K. Mô phỏng RTL | `bash tb/chay_tb.sh` | mọi dòng PASS | khoảng 5 phút |
| L. Vivado | mục 13.1 | `reports/`, `money_top.bit` | 15–30 phút |
| M. Nạp board | Hardware Manager, JTAG-H53, JTAG 3 MHz, Program Device chọn `money_top.bit` (không cần file `.ltx`) | DONE sáng | phút |
| N. Pi | mục 14 | 20/20 khớp golden, thời gian thật | phút |
| O. Hình cho tài liệu | `python model/ve_hinh/ve_bieu_do.py`; `python model/ve_hinh/ve_bieu_do_huong_dan.py` | `figures/so_do/bd_*.png`, `hd_*.png` | giây |

Bitstream nạp qua JTAG nằm trong SRAM của FPGA, **tắt nguồn là mất**; nạp vào flash để tự chạy khi bật nguồn làm ở bước demo.

Hướng dẫn chi tiết từng bước có ảnh chụp màn hình lệnh: [`08_CHAY_TU_A_DEN_Z.md`](08_CHAY_TU_A_DEN_Z.md) (phần cũ, viết cho M8) và
[`docs/quan_ly/VIEC_CUA_BAN.md`](../docs/quan_ly/VIEC_CUA_BAN.md) (checklist theo từng mục nhỏ, cập nhật nhất).

---

## 16. Cấu trúc repo và quy ước

```
LSI-DESIGN-CONTEST-2027/ (nhánh main)
├── class2_money/                         # dự án này (hướng chính)
│   ├── README.md
│   ├── documentation/                    # tài liệu học (file này là 00; 01–14 viết lúc mạng còn là M8)
│   ├── docs/
│   │   ├── thiet_ke/                     # tổng quan, dữ liệu, đặc tả mô hình, phần cứng, huấn luyện, cấu trúc code, demo
│   │   ├── huong_dan/                    # hướng dẫn trên máy, hướng dẫn quay, lộ trình báo cáo
│   │   ├── quan_ly/                      # PLAN, NHAT_KY (nhật ký), VIEC_CUA_BAN (checklist)
│   │   └── ket_qua/                      # bảng TỰ SINH bởi script (không sửa tay)
│   ├── model/                            # Python, chia theo việc (bảng: model/README.md)
│   │   ├── duong_dan.py                  # cho script ở thư mục con import lẫn nhau
│   │   ├── chung/                        # config, preprocess, data, net, qat, golden_int, evaluate, report, bo_phieu
│   │   ├── du_lieu/  huan_luyen/  luong_tu/  danh_gia/  ve_hinh/  che_do_2/
│   │   ├── exports/export_M16_64c_ck5_s2_w4f8/   # mô hình chốt (export duy nhất được commit)
│   │   ├── ket_qua/                      # chung_ket*.json, so_sanh_*.json, logs/
│   │   └── results.md                    # bảng kết quả thí nghiệm
│   ├── figures/                          # hình: so_do/, huan_luyen/, rui_ro/, nham_lan/
│   ├── pi/                               # chương trình Raspberry Pi
│   ├── rtl/                              # Verilog; rtl/rom/ = ROM của mô hình đang nạp
│   ├── tb/                               # testbench + chay_tb.sh
│   └── reports/vivado_money_top/         # báo cáo Vivado chính thức
├── class1_level2/                        # dự phòng: Class 1, B3c (export gom ở model/exports/)
├── docs/                                 # tài liệu chung: chip, board, thể lệ, cài đặt
├── vivado/                               # script tổng hợp, file .xdc
└── data/                                 # dữ liệu (KHÔNG commit)
```

| Quy ước | Nội dung |
|---|---|
| Không commit | dữ liệu, video, ảnh tự quay, checkpoint, `.vcd`, thư mục build Vivado, `export_*` (trừ mô hình chốt) |
| Tên lượt chạy | `<kiến trúc>_<cỡ ảnh><c\|g>_<tag>[_s2][_q8\|_w4f8]` (mục 5.1) |
| Bảng tự sinh | mọi file trong `docs/ket_qua/` (`chung_ket*.md`, `an_toan_*.md`, `phan_tich_*.md`, `quet_nguong_*.md`, `nguong_theo_lop_*.md`, …): không sửa tay |
| Nhật ký | mọi quyết định và kết quả ghi theo ngày ở `docs/quan_ly/NHAT_KY.md` |
| Checklist | việc nhóm làm bằng tay ở `docs/quan_ly/VIEC_CUA_BAN.md`, chia mục nhỏ, đánh dấu `[x]` khi xong |
| Quy trình cập nhật | Claude soạn patch (`git format-patch`) vào `D:\LSI DESIGN\reference\`; nhóm chạy `git am "<patch>"` rồi `git push` |

---

## 17. Hạn chế đã biết

| Hạn chế | Ảnh hưởng | Ghi trong báo cáo |
|---|---|---|
| Chỉ một cảnh chuẩn (b04), một người quay, mỗi mệnh giá 1 tờ test | Kết quả cảnh chuẩn chưa tổng quát | Có |
| Test cảnh chuẩn chỉ 48 lần giơ tờ | Cận trên 95 % của đọc sai là 10,9 %, chưa chứng minh ≤ 1 % | Có |
| Cảnh chuẩn không có val riêng | Ngưỡng chọn trên val cảnh khác | Có |
| Tờ 5.000 không có trong train b04 (chỉ có 1 tờ) | Kết quả 5.000 trên b04 là phép thử khó hơn | Có |
| Ảnh b04 cháy sáng (46,7 % điểm ảnh ≥ 250) | Có thể làm nhầm các cặp cùng màu | Có, là giả thuyết |
| Còn lỗi 500.000 → 20.000 có margin cao | Lỗi đắt nhất (−480.000 đ) chưa chặn được | Có |
| Cảnh nền rối (bếp, ban công) đọc sai khoảng 42 % | Ngoài điều kiện dùng | Có, nêu rõ điều kiện dùng |
| Công suất là ước lượng của Vivado | Chưa đo thật | Có |
| Chưa chạy trên board thật | Thời gian SPI và kết quả trên board chưa đo | Đang làm (mục 18) |
| Chế độ 2 chưa lên FPGA | | Có |

---

## 18. Việc tiếp theo

```mermaid
gantt
    title Lộ trình còn lại (đề xuất)
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    section Board
    5.4b Nạp bitstream qua JTAG           :a1, 2026-12-22, 2d
    5.4c Pi + kiem_tra_fpga.py 20 ảnh     :a2, after a1, 2d
    Demo trực tiếp camera + loa           :a3, after a2, 5d
    Nạp flash, tự chạy khi bật nguồn      :a4, after a3, 3d
    section Báo cáo
    Viết báo cáo cuối                     :b1, 2027-01-02, 25d
    Hạn nộp báo cáo + báo cáo tổng hợp    :milestone, 2027-01-31, 0d
    section Thuyết trình
    Slide + video demo                    :c1, 2027-02-01, 25d
    Thuyết trình                          :milestone, 2027-03-05, 0d
```

| Ưu tiên | Việc | Ghi chú |
|---|---|---|
| 1 | **5.4b** nạp bitstream (Hardware Manager, JTAG-H53, 3 MHz) | `Initialize_20260618_EN.pdf` trang 41–49 |
| 2 | **5.4c** trên Pi: bật SPI, `bufsiz`, `kiem_tra_fpga.py --n 20` | đo thời gian thật một khung |
| 3 | Demo trực tiếp: `money_reader.py --backend spi` với camera và loa, **khóa phơi sáng** | |
| 4 | Nạp bitstream vào flash QSPI | |
| 5 | Báo cáo cuối (hạn 31/01/2027) | dùng các bảng và hình trong file này |
| Tùy chọn | H2b: đọc cửa sổ bằng 9 bank, tăng tốc nhiều lần | còn dư tài nguyên |
| Tùy chọn | Hỏi BTC: dùng video quay sẵn khi demo Class 2 có được không | soạn mới (mẫu email cũ đã gỡ cùng hướng đếm xe) |

---

## 19. Câu hỏi giám khảo dự kiến

| Câu hỏi | Trả lời ngắn (có số) |
|---|---|
| Vì sao dùng FPGA mà không chạy trên Pi? | FPGA tính một ảnh 129 ms với 0,108 W (ước lượng) và chạy song song với Pi; Pi rảnh cho camera, bỏ phiếu, âm thanh. Kết quả FPGA khớp từng bit với golden nên có thể kiểm chứng trọn vẹn |
| INT4 có làm mô hình kém đi không? | Không kém hơn theo quy tắc định trước: test 48,3 % so với 48,2 % (PTQ INT8), đọc sai 0,7 % so với 0,9 %. Lợi ích đo được: ROM 9 RAMB36 thay vì khoảng 18 |
| Làm sao bảo đảm không đọc sai? | Ba lớp: margin, bỏ phiếu 4/7, ngưỡng theo mệnh giá. Trên cảnh chuẩn đọc sai 2,1 % (1/48), cận trên 95 % là 10,9 %; chúng tôi không khẳng định ≤ 1 % vì cần khoảng 380 lần thử |
| Lỗi nguy hiểm nhất? | 500.000 đọc thành 20.000 (−480.000 đ), cặp cùng tông xanh; còn 1 lần trên 48. Không chỉnh ngưỡng theo test để tránh lạc quan giả |
| Vì sao chỉ dùng được ở tường trơn? | Nền rối (ban công cây xanh) kéo dự đoán về 100.000: đọc sai khoảng 42 %. Ở tường trơn mô hình chưa học cảnh đó vẫn đúng 78 % từng khung |
| Dữ liệu chia thế nào để không rò rỉ? | Theo tờ và theo buổi quay, không theo khung; tập test là tờ khác, buổi khác; `data.py` kiểm tra ảnh trùng |
| Vì sao M16 chứ không phải mạng nhỏ hơn? | Sàng lọc 12 kiến trúc: M16 đúng nhất (77,3 % trên D2 so với 68,1 % của E8), vẫn vừa chip: 72/80 DSP, 33/45 RAMB36 |
| Tốc độ còn tăng được không? | Hiệu suất mới 5,3 MAC/chu kỳ trên 72 bộ nhân do đọc cửa sổ tuần tự. Bản 9 bank (H2b) sẽ nhanh hơn nhiều lần; timing còn dư (chạy được tới khoảng 55 MHz theo slack, chưa thử) |

---

## 20. Thuật ngữ

| Thuật ngữ | Nghĩa |
|---|---|
| MAC | Một phép nhân rồi cộng dồn (multiply-accumulate) |
| Logit | Điểm số thô của mỗi lớp ở đầu ra mạng, trước softmax |
| Margin | Logit lớn nhất trừ logit lớn nhì; càng lớn mạng càng chắc |
| PTQ / QAT | Lượng tử hóa sau huấn luyện / huấn luyện có giả lập lượng tử hóa |
| INT4 / INT8 | Số nguyên có dấu 4 bit / 8 bit |
| Golden | Mô hình tham chiếu chỉ dùng số nguyên (`golden_int.py`), là đáp án để so RTL |
| Bit-exact | Khớp từng bit với golden, không chỉ "gần đúng" |
| Rủi ro / độ phủ | % khung chắc mà sai / % khung có tiền được tính là chắc |
| Đọc sai / đọc được | % lần giơ tờ thiết bị nói sai / nói đúng mệnh giá (sau bỏ phiếu) |
| Cận trên Wilson 95 % | Giới hạn trên của tỉ lệ thật với độ tin cậy 95 %, dùng khi số lần thử ít |
| BRAM / RAMB36 | Khối RAM 36 Kb trong FPGA |
| LUTRAM | Dùng LUT làm RAM nhỏ; XC7S25 chỉ có 5.000 ô |
| DSP48E1 | Khối nhân-cộng cứng trong FPGA |
| WNS / WHS | Độ dư thời gian setup / hold xấu nhất; dương là đạt timing |
| FOMO | Kiểu mạng ra lưới ô (mỗi ô: có vật hay không), dùng cho bộ tìm tờ L8 |
| Ping-pong | Hai bộ đệm luân phiên: tầng này đọc A ghi B, tầng sau đọc B ghi A |

---

## 21. Tài liệu liên quan trong repo

| File | Nội dung |
|---|---|
| [`../README.md`](../README.md) | Giới thiệu thư mục |
| [`README.md`](README.md) | Mục lục tài liệu học 01–14 |
| [`../docs/thiet_ke/TONG_QUAN.md`](../docs/thiet_ke/TONG_QUAN.md) | Bài toán, ý nghĩa, các điểm đã chốt (mục 8), câu hỏi giám khảo (mục 9) |
| [`../docs/quan_ly/NHAT_KY.md`](../docs/quan_ly/NHAT_KY.md) | Nhật ký quyết định và kết quả theo ngày (chi tiết nhất) |
| [`../docs/quan_ly/VIEC_CUA_BAN.md`](../docs/quan_ly/VIEC_CUA_BAN.md) | Checklist việc nhóm làm, mục nào đang làm |
| [`../docs/thiet_ke/DU_LIEU.md`](../docs/thiet_ke/DU_LIEU.md) | Dữ liệu, quy ước quay và đặt tên |
| [`../docs/ket_qua/chung_ket_d5.md`](../docs/ket_qua/chung_ket_d5.md) | Bảng chung kết D5 (tự sinh) |
| [`../docs/ket_qua/an_toan_M16_64c_ck5_s2_w4f8_theo_lop.md`](../docs/ket_qua/an_toan_M16_64c_ck5_s2_w4f8_theo_lop.md) | Kiểm tra an toàn với ngưỡng chốt (tự sinh) |
| [`12_SO_SANH_KIEN_TRUC.md`](12_SO_SANH_KIEN_TRUC.md) | So sánh kiến trúc, cách đọc bảng chung kết |
| [`14_LO_TRINH_PHAN_CUNG.md`](14_LO_TRINH_PHAN_CUNG.md) | Lộ trình phần cứng H1–H7 |
| [`../rtl/README.md`](../rtl/README.md) | Bảng module RTL, tài nguyên |
| [`../reports/vivado_money_top/README.md`](../reports/vivado_money_top/README.md) | Báo cáo Vivado chính thức |
| `../../docs/hardware.md` (gốc repo) | Tài nguyên XC7S25, bảng chân ZERO7 |
