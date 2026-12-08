# Kết quả thí nghiệm – Class 2

File này do các script tự ghi (`train.py`, `evaluate.py --write`, `thi_nghiem.py`, `quantize.py`). Mỗi lượt chạy là một mục `## ...`; chạy lại cùng lượt thì mục cũ được thay.

Chưa có kết quả trên dữ liệu thật. Kết quả chạy thử trên dữ liệu giả không ghi ở đây.

## Huấn luyện F8_96g

> Ghi bởi `python model/train.py --arch F8 --img 96` – nguồn coco_train, coco_val, visdrone_train, visdrone_val; 30 epoch, 45.4 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 96×96 xám, lưới 12×12 |
| Tham số (sau gộp BN) | 15,301 |
| MAC mỗi ảnh | 7,322,112 |
| Trọng số loss | [1.0, 10.0, 10.0, 10.0, 10.0] |
| F1 val tốt nhất | **0.380** ở epoch 15 (chỉ vị trí 0.435) |

Đồ thị: `model/figures/train_F8_96g.png`. Điểm trên tập test: chạy `python model/evaluate.py --run F8_96g --write`.

## Đánh giá F8_96g (float, tập test, nguồn coco_val,visdrone_val)

| Góc camera | Số xe có nhãn | F1 ô tô | F1 xe máy | F1 xe buýt | F1 xe tải | P chung | R chung | F1 chung |
|---|---|---|---|---|---|---|---|---|
| tất cả | 7608 | 0.424 | 0.248 | 0.000 | 0.000 | 0.405 | 0.327 | **0.362** |
| trên cao | 7190 | 0.437 | 0.253 | 0.000 | 0.000 | 0.422 | 0.337 | **0.374** |
| ngang tầm mắt | 418 | 0.214 | 0.075 | 0.000 | 0.000 | 0.173 | 0.165 | **0.169** |

Chỉ xét vị trí, bỏ qua loại xe: P 0.480, R 0.389, F1 0.430. Sai số đếm MAE: 2.97 xe/ảnh trên 2254 ảnh.

## Huấn luyện F8_128g

> Ghi bởi `python model/train.py --arch F8 --img 128` – nguồn coco_val, visdrone_val; 30 epoch, 118.3 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 128×128 xám, lưới 16×16 |
| Tham số (sau gộp BN) | 15,301 |
| MAC mỗi ảnh | 13,017,088 |
| Trọng số loss | [1.0, 10.0, 18.40999984741211, 40.0, 40.0] |
| F1 val tốt nhất | **0.395** ở epoch 12 (chỉ vị trí 0.431) |

Đồ thị: `model/figures/train_F8_128g.png`. Điểm trên tập test: chạy `python model/evaluate.py --run F8_128g --write`.

## Huấn luyện F16_96g

> Ghi bởi `python model/train.py --arch F16 --img 96` – nguồn coco_train, coco_val, visdrone_train, visdrone_val; 30 epoch, 86.1 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 96×96 xám, lưới 12×12 |
| Tham số (sau gộp BN) | 60,549 |
| MAC mỗi ảnh | 27,915,264 |
| Trọng số loss | [1.0, 10.0, 10.0, 10.0, 10.0] |
| F1 val tốt nhất | **0.403** ở epoch 23 (chỉ vị trí 0.458) |

Đồ thị: `model/figures/train_F16_96g.png`. Điểm trên tập test: chạy `python model/evaluate.py --run F16_96g --write`.

## So sánh thí nghiệm Giai đoạn 1

> Ghi bởi `python model/thi_nghiem.py`. F1 trên tập test, mô hình float. Thời gian tính là cận dưới lý thuyết (32 DSP, 20 MHz); thời gian SPI giả định 5 MHz.

| Lượt | Ảnh vào | Tham số | Triệu MAC | Tính (ms) | SPI (ms) | F1 | F1 trên cao | F1 ngang tầm mắt | MAE |
|---|---|---|---|---|---|---|---|---|---|
| F8_96g | 96×96 xám | 15,301 | 7.3 | 11.4 | 14.7 | **0.409** | 0.436 | 0.214 | 2.67 |
| F16_96g | 96×96 xám | 60,549 | 27.9 | 43.6 | 14.7 | **0.437** | 0.462 | 0.238 | 2.84 |
