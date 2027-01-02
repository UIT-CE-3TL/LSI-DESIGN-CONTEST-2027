# Huấn luyện và đánh giá

Tài liệu này mô tả cách huấn luyện `M8` (chế độ 1) và `L8` (chế độ 2), cách lượng tử hóa INT8/INT4, và **cách chấm** sao cho con số phản ánh đúng điều người dùng quan tâm: thiết bị có đọc sai không. Lệnh cụ thể nằm ở `HUONG_DAN_MAY_BAN.md`; tên script ở `CAU_TRUC_CODE.md`.

## 1. Huấn luyện `M8` (float)

| Mục | Giá trị đề xuất (sẽ nằm trong `model/chung/config.py`) |
|---|---|
| Dữ liệu | Khung trích từ video một tờ + video nền (`DU_LIEU.md` mục 3), chia theo tờ và buổi (mục 4 của tài liệu đó) |
| Ảnh lưu | 256×256 màu, cắt vuông giữa khung |
| Ảnh vào mạng | 64×64 màu, sau tăng cường |
| Loss | Cross-entropy 10 lớp |
| Cân bằng | Mỗi batch bốc đều các lớp (lớp nền chiếm khoảng 1/4 batch) |
| Tối ưu | AdamW, lr 2e-3, OneCycle, 40 epoch, batch 128, seed 2027 (giống tinh thần `class2_vehicle/`) |
| Chọn checkpoint | Tỉ lệ đọc sai sau bỏ phiếu thấp nhất trên **val**; hòa thì lấy độ chính xác val cao hơn |

### Tăng cường dữ liệu (mô phỏng điều kiện khó)

| Tăng cường | Mức | Lý do |
|---|---|---|
| Cắt ngẫu nhiên rồi thu nhỏ | 55–100% cạnh ảnh | Khoảng cách tay – camera thay đổi |
| Xoay | Bất kỳ góc nào (0–360°) | Người mù không giơ thẳng được |
| Nghiêng phối cảnh nhẹ | Biến dạng 4 góc ±10% | Tờ nghiêng so với camera |
| Độ sáng, tương phản, gamma | Mạnh | Chỗ tối, ngoài nắng |
| Cân bằng trắng, bão hòa | mỗi kênh ×0,78–1,28; bão hòa ×0,6–1,3 (từ 12/12; trước đó ±3%) | Đèn, camera khác nhau; mạng không được chỉ dựa vào màu tuyệt đối |
| Vệt chói | Vùng elip trắng ngẫu nhiên | Tiền polymer phản sáng |
| Che một phần | Khối màu da / màu tối, 10–40% | Ngón tay |
| Mờ chuyển động, nhiễu, nén JPEG | Vừa | Tay rung, camera rẻ |
| **Không lật gương** | – | Camera thật không bao giờ thấy chữ ngược gương |

Gấp và nhàu thì **không mô phỏng được tốt**: phải có trong video thật.

## 2. Huấn luyện kèm lượng tử hóa (QAT) INT8 và INT4

1. Huấn luyện float như mục 1 → `checkpoints/M8_64c.pt`.
2. Gộp BN, chọn thang lũy thừa của 2 cho từng tầng (giống `quantize.py` của `class2_vehicle/`: phân vị 99,99% của activation trên 1.000 ảnh train).
3. Tinh chỉnh QAT: giữ cố định các thang đã chọn; ở bước truyền xuôi, trọng số được làm tròn về int8 (hoặc int4 −7..7) và activation về uint8 **đúng như golden**; bước truyền ngược đi thẳng qua phép làm tròn. 10–15 epoch, lr nhỏ (khoảng 1/10 lr ban đầu).
4. Xuất số nguyên (`quantize.py --wbits 4`), chạy `golden_int.py` và **kiểm tra khớp từng bit** với cách tính thứ hai bằng PyTorch, giống hai class kia.
5. Ghi bảng float / PTQ INT8 / QAT INT8 / QAT INT4 vào `model/results.md` (mẫu bảng ở `model_spec.md` mục 5).

Luật chọn INT4 ở `model_spec.md` mục 5.

## 3. Huấn luyện `L8` (chế độ 2)

- Dữ liệu: ảnh ghép nhiều tờ (`DU_LIEU.md` mục 5), nhãn lưới 12×12 tự sinh: ô chứa tâm phần lộ ra của một tờ là "tâm tờ" (2), ô khác nằm trên phần lộ ra là "thân tờ" (1), còn lại "nền" (0).
- Dùng lại gần nguyên `train.py` của `class2_vehicle/` (loss cross-entropy từng ô, `--obj-weight` cho ô tâm tờ).
- Đồng thời tinh chỉnh `M8` thêm với ảnh cắt quanh tâm tờ trong ảnh ghép (có tờ khác lấn vào mép), để `M8` quen trả lời "tờ ở giữa là tờ gì".

## 4. Đánh giá chế độ 1

### 4.1. Một lần nhìn (từng khung)

- Độ chính xác trên tập test, theo lớp; **ma trận nhầm lẫn** 10×10.
- Báo riêng theo điều kiện (lấy từ phần `ghi_chu` trong tên video): phẳng / gấp / nhàu / che, sáng / tối / chói, mặt trước / mặt sau. Điều kiện nào yếu thì quay thêm dữ liệu cho điều kiện đó (vẫn theo đúng cách chia tờ/buổi).
- **Số tiền sai trung bình**: với mỗi lần đọc sai mệnh giá, lấy |mệnh giá đọc − mệnh giá thật|. Nhầm 500.000 ↔ 20.000 (480.000 đồng) nặng hơn nhiều so với nhầm 2.000 ↔ 1.000.

### 4.2. Sau bỏ phiếu (điều người dùng thật sự nghe)

Chạy lại **đúng thuật toán của Pi** (`pi/bo_phieu.py`, dùng chung như `preprocess.py`) trên chuỗi khung của từng video test, theo thứ tự thời gian:

| Chỉ số | Định nghĩa | Mục tiêu đề xuất (nhóm chốt) |
|---|---|---|
| Tỉ lệ đọc sai | Số video tiền mà thiết bị nói **sai** mệnh giá / số video tiền | ≤ 1% |
| Tỉ lệ đọc được | Số video tiền mà thiết bị nói **đúng** / số video tiền | ≥ 90% |
| Tỉ lệ "chưa rõ" | Thiết bị nói "chưa rõ, đưa lại gần" | Báo cáo, không có mục tiêu cứng |
| Thời gian đến khi đọc | Từ lúc tờ vào khung đến lúc đọc | ≤ 1,5 giây |
| Đọc nhầm khi không có tiền | Số lần nói một mệnh giá trên video nền, quy ra **mỗi giờ** | 0 trên toàn bộ video nền test |
| Đọc lặp | Số lần đọc lại cùng một tờ khi tờ chưa rời khung | 0 |

Các mục tiêu trên là **đề xuất** để nhóm có cái mà nhắm tới; chỉ chốt sau khi có kết quả đầu tiên.

### 4.3. Chọn ngưỡng `T` và số phiếu K/N (trên val, không trên test)

1. Với mỗi bộ (T, K, N) trong một lưới nhỏ (ví dụ T theo phân vị margin của val; K/N ∈ {3/5, 4/5, 5/7, 6/9}), chạy bỏ phiếu trên mọi video val.
2. Vẽ đường "tỉ lệ đọc sai – tỉ lệ đọc được" (đường risk–coverage). Hình này đưa vào báo cáo.
3. Chọn bộ có tỉ lệ đọc được cao nhất mà tỉ lệ đọc sai ≤ mục tiêu và không đọc nhầm trên video nền.
4. Ghi bộ đã chọn vào `model/results.md`, rồi mới chạy test **một lần**.

## 5. Đánh giá chế độ 2

Chấm trên **ảnh chụp thật** (tập test, `DU_LIEU.md` mục 5):

| Chỉ số | Định nghĩa |
|---|---|
| Đọc tổng đúng | Thiết bị đọc tổng, và danh sách mệnh giá **trùng khít** với nhãn |
| Đọc tổng sai | Thiết bị đọc tổng nhưng sai danh sách (thiếu tờ, thừa tờ, sai mệnh giá). **Mục tiêu: gần 0** |
| Từ chối | Thiết bị nói "chưa rõ, trải các tờ ra" |
| Tìm tờ (`L8`) | Precision / Recall của tâm tờ, ghép trong 1 ô như `class2_vehicle/model/chung/evaluate.py` |
| Phân loại từng tờ | Độ chính xác `M8` trên các tờ `L8` tìm đúng |

So sánh phương án B (xử lý ảnh cổ điển) và C (`L8`) trên **cùng** tập test này. Đây là bảng chứng minh lựa chọn C trong báo cáo.

## 6. Cổng quyết định

| Ngày | Điều kiện | Đạt | Không đạt |
|---|---|---|---|
| 27/12 | Chế độ 1, số nguyên, trên val: đạt mục tiêu đọc sai và đọc được ở mục 4.2 | Chốt `M8` (INT8 hoặc INT4), sang RTL | Thêm dữ liệu cho điều kiện yếu; thử `M16`; giảm số lớp (bỏ 1.000/2.000 nếu đó là chỗ yếu) |
| 10/01 | Chế độ 2 trên ảnh thật val: đọc tổng sai gần 0, đọc tổng đúng ≥ 70% (đề xuất) | Đưa `L8` lên board | Chế độ 2 chỉ demo bằng phương án B hoặc bằng `golden` trên Pi, nói rõ trong báo cáo |
