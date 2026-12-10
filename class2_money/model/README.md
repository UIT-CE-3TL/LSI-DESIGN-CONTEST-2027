# model/ – Python của đề tài đọc tiền (chế độ 1)

Chuẩn bị dữ liệu, huấn luyện (float và QAT INT8/INT4), đánh giá có bỏ phiếu, chọn ngưỡng, lượng tử hóa, golden model bit-exact và xuất `.mem` cho RTL.

- Lệnh chạy trong thư mục `class2_money/`: `python model/<script>.py ...`.
- Mỗi file làm gì: [`../documentation/01_CAU_TRUC_CODE.md`](../documentation/01_CAU_TRUC_CODE.md); giải thích từng hàm: [`../documentation/11_GIAI_THICH_CODE.md`](../documentation/11_GIAI_THICH_CODE.md).
- Chạy từ đầu đến cuối: [`../documentation/08_CHAY_TU_A_DEN_Z.md`](../documentation/08_CHAY_TU_A_DEN_Z.md).
- Chạy thử nhanh trên dữ liệu giả: `python model/make_synthetic.py && python model/train.py --sources synthetic --epochs 10`.
- Không commit `checkpoints/` và `out/`. Commit `results.md`, `figures/`, và `export_<run>/` của mô hình được chọn.
- Chế độ 2 (`L8`, `make_composite.py`, `label_notes.py`, `tach_to.py`) chưa viết.
