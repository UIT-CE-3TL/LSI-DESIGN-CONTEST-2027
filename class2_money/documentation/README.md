# Tài liệu học: bộ đọc tiền Việt Nam trên ZERO7 (Class 2)

Bộ tài liệu này giải thích **code thật** trong `class2_money/model/` và `class2_money/pi/` (nhánh `class2-money`): dữ liệu đi vào
thế nào, mạng `M8` tính gì, huấn luyện và lượng tử hóa ra sao, vì sao phải bỏ phiếu nhiều khung, cách đưa mô hình xuống FPGA bằng
số nguyên, và chương trình trên Raspberry Pi chạy thế nào. Cách trình bày giống `class1_level2/documentation/`.

- Viết cho sinh viên năm 2; thuật ngữ tiếng Anh để trong ngoặc.
- Chương 01–11 nói về **chế độ 1** (giơ một tờ); chương 13 là **chế độ 2** (nhiều tờ, tính tổng); chương 12 so sánh nhiều kiến
  trúc; chương 14 là lộ trình phần cứng.
- Từ 12/12/2026 đã có kết quả trên **4 bộ ảnh tiền Việt công khai** (`model/du_lieu/prepare_public.py`); chưa có video tự quay. Chỗ nào cần số
  liệu của dữ liệu tự quay thì ghi "chưa có", không đoán.
- Tài liệu thiết kế (vì sao chọn như vậy) nằm ở `../docs/`; tài liệu này nói **code làm gì và chạy thế nào**.

## Bắt đầu từ đâu?

> **Mới vào dự án? Đọc [00_HUONG_DAN_TOAN_BO.md](00_HUONG_DAN_TOAN_BO.md) trước**: toàn bộ dự án A–Z trong một file, cập nhật 21/12/2026 (mô hình chốt M16 INT4, RTL, Vivado, board). Các chương 01–14 dưới đây là bản chi tiết; một số chương viết khi mạng còn là `M8` (12/12).

| Bạn muốn… | Đọc |
|---|---|
| **Nắm toàn bộ dự án** (mới nhất) | **[00_HUONG_DAN_TOAN_BO.md](00_HUONG_DAN_TOAN_BO.md)** |
| **Chỉ cần chạy được** từ đầu đến cuối | **[08_CHAY_TU_A_DEN_Z.md](08_CHAY_TU_A_DEN_Z.md)** |
| Biết file nào làm gì trước khi mở code | [01_CAU_TRUC_CODE.md](01_CAU_TRUC_CODE.md) |
| Hiểu từng file, từng hàm | [11_GIAI_THICH_CODE.md](11_GIAI_THICH_CODE.md) |
| Hiểu vì sao thiết bị "im lặng" khi không chắc | [05_BO_PHIEU_AN_TOAN.md](05_BO_PHIEU_AN_TOAN.md) |
| Chuẩn bị cho phần RTL | [06_LUONG_TU_HOA_PHAN_CUNG.md](06_LUONG_TU_HOA_PHAN_CUNG.md), [14_LO_TRINH_PHAN_CUNG.md](14_LO_TRINH_PHAN_CUNG.md) |
| Biết vì sao chọn kiến trúc nào | [12_SO_SANH_KIEN_TRUC.md](12_SO_SANH_KIEN_TRUC.md) |
| Làm chế độ nhiều tờ, tính tổng | [13_CHE_DO_2.md](13_CHE_DO_2.md) |

## Thứ tự đọc khuyến nghị

| # | File | Nội dung |
|---|---|---|
| 1 | [01_CAU_TRUC_CODE.md](01_CAU_TRUC_CODE.md) | Cây thư mục, bảng **công đoạn → file Python**, đồ thị import, tên lượt chạy, file nào commit |
| 2 | [02_DU_LIEU.md](02_DU_LIEU.md) | Dữ liệu giả lập, quy ước tên video thật, chia tập theo tờ và buổi, tăng cường dữ liệu |
| 3 | [03_MO_HINH_M8.md](03_MO_HINH_M8.md) | Mạng `M8` từng tầng: kích thước, tham số, MAC, tính tay |
| 4 | [04_HUAN_LUYEN.md](04_HUAN_LUYEN.md) | Huấn luyện float, QAT INT8/INT4, bốc mẫu cân bằng, checkpoint |
| 5 | [05_BO_PHIEU_AN_TOAN.md](05_BO_PHIEU_AN_TOAN.md) | Margin, bỏ phiếu K/N, chống đọc lặp, "chưa rõ" |
| 6 | [06_LUONG_TU_HOA_PHAN_CUNG.md](06_LUONG_TU_HOA_PHAN_CUNG.md) | Gộp BN, số fixed-point lũy thừa 2, golden model, file `.mem`, bảng mô tả tầng |
| 7 | [07_DANH_GIA.md](07_DANH_GIA.md) | Chỉ số theo khung và theo video, chọn ngưỡng trên val, đường risk–coverage |
| 8 | [**08_CHAY_TU_A_DEN_Z.md**](08_CHAY_TU_A_DEN_Z.md) | **Lệnh thật, từng bước**: cài đặt → dữ liệu giả → huấn luyện → QAT → xuất → Pi; rồi dữ liệu thật |
| 9 | [09_PHAN_MEM_PI.md](09_PHAN_MEM_PI.md) | `money_reader.py`: máy trạng thái, 3 backend, đọc số tiếng Việt, âm thanh |
| 10 | [10_GIOI_HAN_VA_VIEC_TIEP.md](10_GIOI_HAN_VA_VIEC_TIEP.md) | Đã kiểm tra gì, chưa kiểm tra gì, giới hạn, việc tiếp theo |
| 11 | [11_GIAI_THICH_CODE.md](11_GIAI_THICH_CODE.md) | Giải thích từng file, từng khối code |
| 12 | [12_SO_SANH_KIEN_TRUC.md](12_SO_SANH_KIEN_TRUC.md) | 8 họ kiến trúc, cách chấm (test khác nguồn, rủi ro, bỏ phiếu), bài học ám màu camera, kết quả và mạng chọn |
| 13 | [13_CHE_DO_2.md](13_CHE_DO_2.md) | Chế độ 2: bộ tìm tờ `L8`, ảnh ghép, trọn chuỗi tìm → cắt → phân loại → tổng tiền, luật an toàn |
| 14 | [14_LO_TRINH_PHAN_CUNG.md](14_LO_TRINH_PHAN_CUNG.md) | Lộ trình phần cứng A–Z: lõi "9 nhân mỗi làn", 10 module, giai đoạn H0–H7, cổng kiểm tra, ai làm gì |

Mỗi file có thanh điều hướng `← trước · Mục lục · sau →` ở đầu và cuối.

## Mô hình trong một bảng

| Mục | Giá trị | Nguồn |
|---|---|---|
| Đầu vào | ảnh màu 64×64, uint8, x = pixel/256 | `model/chung/config.py` |
| Đầu ra | 10 logit: 0 nền, 1..9 = 1.000 … 500.000 đồng | `config.DENOMS` |
| Mạng | 8 họ trong `config.ARCHS` (T4, M8, M12, M16, D8, E8, P5, B3c); đề xuất ban đầu `M8`: conv 3×3 8-16-32-32, mỗi conv có MaxPool 2×2, Linear 512→10. Mạng chọn: chương 12 | `model/chung/net.py` |
| Tham số / MAC | 20.410 / 3.838.976 mỗi lần nhìn | `python model/chung/net.py` |
| Số học | int8 (hoặc int4) trọng số, uint8 activation, int32 bias, thang lũy thừa 2 | `model/chung/qat.py`, `golden_int.py` |
| Quyết định nói | margin ≥ T trong ít nhất K/N khung gần nhất | `model/chung/bo_phieu.py` |

## Quy ước trong tài liệu

- Số viết kiểu Việt Nam: `20.410` (dấu chấm ngăn nghìn), `0,5%` (dấu phẩy thập phân). Trong lệnh và code giữ kiểu Python (`2e-3`).
- Lệnh bắt đầu bằng `$` gõ trong terminal Ubuntu (WSL2), không gõ dấu `$`. Mọi lệnh `python model/...` chạy **trong thư mục
  `class2_money/`**.
- "Golden" = `model/chung/golden_int.py`, tính chỉ bằng số nguyên, cho đúng kết quả FPGA sẽ cho.
- **[Lý thuyết]**: kiến thức chung. **[Dự án]**: cách code này làm.
