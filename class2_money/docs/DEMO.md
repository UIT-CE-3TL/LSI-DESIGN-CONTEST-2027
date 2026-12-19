# Kịch bản demo và dàn ý thuyết trình

Thuyết trình ngày 05/03/2027, hybrid (Zoom và tại Chitose), **10 phút, tối đa 10 slide, 5 phút hỏi đáp**. Đề thi yêu cầu trình bày **tốc độ xuất kết quả**. Demo phải cho thấy ba điều: thiết bị đọc đúng, thiết bị **im lặng hoặc nói "chưa rõ"** khi không chắc, và con số tốc độ đo trên FPGA.

## 1. Bố trí

```
 Người đóng vai "ông A" (bịt mắt), camera kẹp trên áo
            │ cáp camera dài
 Raspberry Pi 5 + ZERO7 (trong túi đeo, pin dự phòng USB-C)
            │                     │
            ▼ loa USB             ▼ HDMI (chỉ để giám khảo xem)
 Giọng đọc tiếng Việt      Màn hình phụ: khung hình, trạng thái (TẮT/CHỜ/ĐỌC),
 (kèm phụ đề tiếng Anh     lớp + margin mỗi khung, phiếu bầu, thời gian từng khâu,
 trên màn hình phụ)        số chu kỳ FPGA
```

Giám khảo không hiểu tiếng Việt: màn hình phụ hiện phụ đề tiếng Anh của câu vừa đọc ("20,000 dong").

## 2. Kịch bản (khoảng 2 phút trong 10 phút)

| # | Hành động | Thiết bị phải làm | Điều muốn chứng minh |
|---|---|---|---|
| 1 | Bật công tắc, đứng yên | Nói "thiết bị đã bật", màn hình hiện CHỜ | Không cần điện thoại, không bấm gì thêm |
| 2 | Đưa tay không, cầm một tấm thẻ ra trước camera | Chuyển sang ĐỌC, rồi im lặng, về CHỜ | Lớp nền: không đọc bừa |
| 3 | Giơ tờ 20.000 | "hai mươi nghìn đồng" (một lần) | Chế độ 1 |
| 4 | Giữ nguyên tờ đó | Không đọc lại | Không đọc lặp |
| 5 | Giơ tờ 500.000 bị gấp đôi, mặt sau | "năm trăm nghìn đồng" | Gấp, hai mặt; cặp màu dễ nhầm với 20.000 |
| 6 | Giơ một tờ rất xa, rung tay | "chưa rõ, đưa lại gần" | An toàn: không chắc thì không đọc |
| 7 | Trải 50.000, 50.000, 10.000 trên tay | "hai tờ năm mươi nghìn, một tờ mười nghìn, tổng một trăm mười nghìn đồng" | Chế độ 2, tự chuyển chế độ |
| 8 | Chồng hai tờ lên nhau nhiều | "chưa rõ, trải các tờ ra" | Chế độ 2 chỉ đọc tổng khi mọi tờ chắc |
| 9 | Chỉ vào màn hình phụ | Thời gian từng khâu, số chu kỳ FPGA, số phiếu | Tốc độ |

Tờ tiền dùng khi demo là tờ **chưa dùng để huấn luyện** (tờ test hoặc tờ mới), nói rõ điều này.

## 3. Phương án dự phòng

| Sự cố | Dự phòng |
|---|---|
| FPGA hoặc SPI lỗi | `--backend golden` (mô hình số nguyên trên CPU Pi, kết quả giống hệt FPGA nhưng chậm hơn); nói rõ đang chạy dự phòng |
| Camera, ánh sáng tại hội trường lạ | Đèn bàn nhỏ mang theo; hoặc chạy trên video đã quay sẵn (`--source video_demo.mp4`) |
| Thi trực tuyến qua Zoom | Quay sẵn video demo có đồng hồ và màn hình phụ, chiếu video; nếu được thì chạy trực tiếp qua camera thứ hai |
| Chế độ 2 chưa lên board | Demo chế độ 2 bằng `golden` hoặc phương án B, nói rõ |
| Loa USB lỗi | Phụ đề trên màn hình phụ vẫn chạy; mang loa thứ hai |

## 4. Danh sách kiểm tra trước ngày thi

- [ ] Bitstream cuối đã nạp vào flash, có `.bit` dự phòng
- [ ] Pi khởi động tự chạy `money_reader.py` (để đúng tinh thần "bật là dùng")
- [ ] Tờ tiền demo (mượn), danh sách tờ, không dùng tờ train
- [ ] Đã đo: tỉ lệ đọc sai, đọc được, thời gian đến khi đọc trên tập test thật; thời gian từng khâu trên board; tài nguyên FPGA; công suất Pi ở Chờ/Đọc
- [ ] Video demo quay sẵn trên thẻ SD và USB
- [ ] Đã tập toàn bộ buổi ít nhất 2 lần, bấm giờ 10 phút

## 5. Dàn ý 10 slide

Giám khảo chấm nặng tốc độ, diện tích và tính độc đáo, nên **5 trên 10 slide** dành cho mạch, lượng tử hóa và tốc độ – diện tích.

| # | Slide | Nội dung chính |
|---|---|---|
| 1 | Vấn đề | Ông A ở chợ; tờ polymer dài hơn nhau 4 mm; 20.000 và 500.000 cùng tông xanh; không cần điện thoại |
| 2 | Hệ thống | Camera → Pi → SPI → FPGA → âm thanh; máy trạng thái Tắt/Chờ/Đọc; Pi chỉ là nguyên mẫu, ý tưởng tiết kiệm điện |
| 3 | Mạng | `M8` (20 nghìn tham số, 3,8 triệu MAC), `L8`; vì sao màu, vì sao không YOLO; so sánh phương án chế độ 2 |
| 4 | **Kiến trúc mạch** | Một lõi, hai mạng; bảng mô tả tầng; P làn MAC; gộp MaxPool |
| 5 | **Lượng tử hóa** | Lũy thừa của 2, dịch bit thay bộ chia; QAT INT4 so với INT8: bảng độ chính xác |
| 6 | **Diện tích** | Báo cáo tổng hợp XC7S25: LUT, FF, DSP, BRAM; LUT mỗi làn INT4 so với INT8 |
| 7 | **Tốc độ** | Thời gian từng khâu đo trên board; SPI là nút thắt; tốc độ dư dùng để bỏ phiếu nhiều lần (`0x12`) |
| 8 | **Tốc độ thành an toàn** | Đường risk–coverage; tỉ lệ đọc sai trước và sau bỏ phiếu; số tiền sai trung bình |
| 9 | Demo | Video hoặc chạy trực tiếp |
| 10 | Kết luận | Đóng góp, hạn chế (Pi tốn điện, chưa làm tiền xu/tiền giả), hướng sản phẩm thật |

Câu hỏi giám khảo dự kiến và ý trả lời: `TONG_QUAN.md` mục 9.
