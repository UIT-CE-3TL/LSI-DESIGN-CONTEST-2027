# Class 1 – Level 2: CNN phân loại ảnh 32×32 (4 lớp)

Hướng thứ nhất của dự án: CNN phân loại ảnh 32×32 RGB thành 4 lớp, đánh số theo thứ tự **0 cat, 1 dog, 2 deer, 3 horse**, chạy trên chip XC7S25. Từ 12/2026, phần này là **phương án dự phòng** của nhóm; hướng chính chuyển sang [Class 2: đọc tiền Việt Nam cho người khiếm thị](../class2_money/README.md).

- **Mô hình chọn đi thi:** `B3c_c4x4_128+cinic_ft`. Độ chính xác: float 87,67%, số nguyên 87,60%. Mỗi ảnh tốn 3.989.504 MAC. Tham số cho RTL nằm ở `model/exports/export_B3c_c4x4_128+cinic_ft/`.
- **Trạng thái:** phần Python và báo cáo giai đoạn 1 đã xong; RTL chưa làm.

## Cách chạy lệnh

Mọi lệnh trong tài liệu của Class 1 (ví dụ `python model/train.py ...`) được **chạy trong thư mục này**:

```bash
cd ~/projects/lsi-design-contest-2027/class1_level2
python model/kiem_chung.py nhanh
```

Dữ liệu (`data/cifar4.npz`, `data/cinic4_extra.npz`) nằm ở **`data/` của gốc repo** và dùng chung cho cả hai hướng. Code tự tìm đúng chỗ qua `model/config.py`.

## Nội dung thư mục

| Đường dẫn | Nội dung |
|---|---|
| `model/` | Code PyTorch: chuẩn bị dữ liệu, huấn luyện, lượng tử hóa, golden model, xuất `.mem`, kết quả thí nghiệm |
| `docs/` | Tài liệu riêng của Class 1: kế hoạch, đặc tả mô hình, kiểm chứng, bảng so sánh, giải thích code, hướng dẫn Word, báo cáo giai đoạn 1 |
| `documentation/` | Bộ tài liệu học chi tiết (15 chương) cùng hình vẽ và công cụ vẽ hình |
| `rtl/`, `tb/` | RTL và testbench của Class 1 (chưa làm) |
| `pi/` | Chương trình trên Raspberry Pi của Class 1 (chưa làm) |

## Tài liệu chính

- Giải thích toàn bộ code Python từ A đến Z: [`docs/GIAI_THICH_CODE_PYTHON.md`](docs/GIAI_THICH_CODE_PYTHON.md)
- Hướng dẫn A–Z (Word): [`docs/HuongDan_MoHinh_CNN_Python.docx`](docs/HuongDan_MoHinh_CNN_Python.docx)
- Đặc tả mô hình: [`docs/model_spec.md`](docs/model_spec.md)
- Kiểm chứng 5 mô hình chính: [`docs/KIEM_CHUNG.md`](docs/KIEM_CHUNG.md), bảng tự sinh [`docs/so_sanh_5_mo_hinh.md`](docs/so_sanh_5_mo_hinh.md)
- Kết quả thí nghiệm: [`model/results.md`](model/results.md)
- Kế hoạch 2 tuần (đã xong): [`docs/PLAN.md`](docs/PLAN.md)
- Báo cáo giai đoạn 1 (mã nguồn LaTeX): [`docs/bao_cao/`](docs/bao_cao/)

## Lưu ý về đường dẫn trong tài liệu cũ

Tài liệu của Class 1 được viết khi repo còn một hướng. Khi gặp đường dẫn trong đó, đọc theo quy tắc sau:

- `model/...`, `documentation/...`, và các file `docs/PLAN.md`, `docs/KIEM_CHUNG.md`, `docs/model_spec.md`, `docs/so_sanh_*.md`, `docs/GIAI_THICH_CODE_PYTHON.md`: tính từ thư mục `class1_level2/` này.
- `docs/hardware.md`, `docs/cnn23_reference.md`, `docs/SETUP.md`, `docs/README.md`, `docs/reference/`, `vivado/`, `reports/`, `data/`: nằm ở gốc repo.
- File Word và báo cáo LaTeX là tài liệu đã nộp, nên giữ nguyên, không sửa đường dẫn bên trong.
