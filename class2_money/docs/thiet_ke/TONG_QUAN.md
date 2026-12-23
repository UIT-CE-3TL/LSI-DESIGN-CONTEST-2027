# Tổng quan đề tài – Thiết bị đọc tiền Việt Nam cho người khiếm thị

Tài liệu này trả lời các câu hỏi: làm gì, cho ai, vì sao làm trên FPGA, hệ thống gồm những gì, làm sao để thiết bị không đọc sai. Cuối tài liệu có **các điểm nhóm cần chốt** (mục 8) và **câu hỏi giám khảo dự kiến** (mục 9).

Mọi con số có ghi "ước lượng" hoặc "cần kiểm chứng" là chưa đo; không đưa vào báo cáo khi chưa đo lại.

## 1. Bài toán và kịch bản

**Kịch bản.** Ông A bị mù, đi chợ mua món đồ 20.000 đồng. Trong tay có vài tờ tiền nhưng ông không biết tờ nào là bao nhiêu.

1. Ông giơ một tờ trước camera nhỏ gắn trên áo. Khoảng một giây sau, thiết bị nói "hai mươi nghìn đồng". Ông đưa tờ đó cho người bán.
2. Người bán thối lại mấy tờ. Ông trải chúng ra trước camera. Thiết bị nói "hai tờ năm mươi nghìn, một tờ mười nghìn, tổng một trăm mười nghìn đồng". Ông biết mình được thối đúng, không phải tin hoàn toàn vào người khác.
3. Khi ông chưa giơ tiền (tay không, mặt bàn, tường, quần áo), thiết bị **im lặng**.

**Hai chế độ.**

| Chế độ | Đầu vào | Đầu ra (âm thanh) |
|---|---|---|
| 1 (chính) | Một tờ, giơ gần camera | "hai mươi nghìn đồng" / "chưa rõ, đưa lại gần" / im lặng |
| 2 | Nhiều tờ trải hoặc xòe ra, mỗi tờ lộ đủ để nhận ra | "hai tờ năm mươi nghìn, một tờ mười nghìn, tổng một trăm mười nghìn đồng" / "chưa rõ, trải các tờ ra" |

Thiết bị **tự nhận ra** đang ở chế độ nào (thấy một tờ hay nhiều tờ), người dùng không phải bấm gì. Xem `PHAN_CUNG.md` mục 1.

**Yêu cầu về độ bền:** vẫn nhận đúng khi tiền gấp đôi, nhàu, bị ngón tay che một phần, giơ mặt trước hay mặt sau, chỗ tối, ảnh mờ do tay rung, chói đèn (tiền polymer phản sáng), nền rối (chợ, quần áo hoa văn).

**Không làm (nói rõ trong báo cáo):** phát hiện tiền giả, tiền xu, ngoại tệ. Những thứ này thiết bị coi là "nền" và im lặng.

## 2. Ý nghĩa

- **Không cần điện thoại, không cần bấm gì.** Nhiều người mù và người già không dùng được smartphone; ứng dụng đọc tiền trên điện thoại đòi mở máy, mở app, hướng camera. Thiết bị này bật một lần rồi để đó.
- **Rẻ, có thể phát miễn phí.** Mục tiêu sản phẩm là một chip nhỏ + camera rẻ, không cần mạng, không gửi ảnh đi đâu.
- **Sờ khó phân biệt.** Theo trang Ngân hàng Nhà nước (sbv.gov.vn), các tờ polymer cùng cao 65 mm (riêng 10.000 đồng 60 mm), chiều dài chỉ hơn nhau 4 mm giữa hai mệnh giá liền kề: 136 mm (20.000), 140 mm (50.000), 144 mm (100.000), 148 mm (200.000), 152 mm (500.000). Tờ nhàu hoặc gấp thì gần như không sờ ra được.
- **Màu dễ nhầm cả với người sáng mắt.** Cũng theo trang đó, tờ 500.000 có màu "xanh lam và tím sẫm", tờ 20.000 "xanh lam sẫm". Nhầm hai tờ này là sai 480.000 đồng. Vì vậy đề tài **chấm riêng các lỗi đắt** (mục 5).

## 3. Vì sao đề tài hợp với cuộc thi

Giám khảo chấm **tốc độ, diện tích**, và cả **ý tưởng, tính độc đáo** (trang chủ cuộc thi, mục "Suggestion from judges"). Đề tài có:

| Tiêu chí | Đề tài trả lời thế nào |
|---|---|
| Tốc độ | Mạng chế độ 1 chỉ khoảng 3,8 triệu MAC mỗi lần nhìn. Tốc độ dư dùng để **nhìn nhiều lần rồi bỏ phiếu**, giảm đọc sai. Đây là chỗ tốc độ phần cứng biến thành an toàn cho người dùng |
| Diện tích | Thử **INT4** (huấn luyện kèm lượng tử hóa) so với INT8: bộ nhân 4×8 bit rẻ hơn nhiều, trọng số giảm một nửa. Một lõi tính dùng chung cho cả hai mạng |
| Ý tưởng | Người dùng thật, kịch bản thật, không cần điện thoại; tiêu chí an toàn "không chắc thì không đọc"; máy trạng thái tiết kiệm điện |
| Bắt buộc | Tổng hợp vừa XC7S25CSGA225-1, nộp báo cáo tổng hợp |

So với `class2_vehicle/`: dùng lại gần như toàn bộ quy trình (lượng tử hóa lũy thừa của 2, golden bit-exact, xuất `.mem`, giao thức SPI, chương trình Pi 3 backend `fake/golden/spi`). Phần mới là: ảnh màu, bộ phân loại, INT4/QAT, bỏ phiếu, máy trạng thái, âm thanh.

## 4. Hệ thống

```
 Camera nhỏ (gắn áo) ──► Raspberry Pi 5 ──SPI──► ZERO7: FPGA XC7S25
                           │   ▲                    │  lõi CNN dùng chung
                           │   └──── kết quả ───────┘  (M8 phân loại, L8 tìm tờ)
                           ▼
                  Loa / tai nghe USB: âm thanh tiếng Việt ghi sẵn
```

| Phần | Làm gì |
|---|---|
| Raspberry Pi 5 | Lấy khung hình, phát hiện chuyển động (trạng thái Chờ), cắt vùng tờ tiền, gửi sang FPGA, bỏ phiếu nhiều khung, ghép câu đọc, phát âm thanh |
| FPGA XC7S25 | Chạy toàn bộ CNN: bộ phân loại `M8` (chế độ 1 và từng tờ ở chế độ 2), bộ tìm tờ `L8` (chế độ 2) |
| Âm thanh | File `.wav` ghi sẵn từng từ ("một", "hai", ..., "mươi", "trăm", "nghìn", "tờ", "tổng", "đồng", "chưa rõ, đưa lại gần"); Pi ghép lại. Pi 5 không có cổng âm thanh 3,5 mm nên dùng loa/tai nghe USB (kiểm tra lại khi mượn thiết bị) |

### Trạng thái của thiết bị

Có một công tắc bật/tắt. Khi bật, thiết bị chuyển giữa các trạng thái sau mà người dùng không phải làm gì:

```
          công tắc bật                 có chuyển động lớn
  TẮT ───────────────► CHỜ ───────────────────────────────► ĐỌC
   ▲                    ▲  camera chậm (vài khung/giây),       │ CNN chạy trên FPGA,
   │ công tắc tắt       │  ảnh nhỏ, so sánh khung liên tiếp,   │ bỏ phiếu nhiều khung
   └────────────────────┤  CNN KHÔNG chạy                      │
                        │                                      │
                        └──────────────────────────────────────┘
                           đọc xong, hoặc chỉ thấy "nền" liên tục vài giây
```

- **Chờ:** camera chạy chậm, Pi chỉ so sánh hai khung liên tiếp (rất nhẹ). FPGA không tính.
- **Đọc:** khi có chuyển động lớn (tay đưa tiền vào), CNN chạy. Đọc xong thì về Chờ.
- **Tự ngủ:** ở Chờ quá vài phút không thấy tiền thì giảm tốc độ camera hơn nữa (ví dụ 1 khung/giây). Con số "vài phút" nhóm chốt.
- **Không đọc lặp lại một tờ:** sau khi đọc "hai mươi nghìn đồng", thiết bị chỉ đọc tiếp khi tờ đó đã rời khỏi khung (thấy "nền") hoặc kết quả ổn định đổi sang mệnh giá khác.

## 5. An toàn: đọc sai nguy hiểm hơn không đọc

| Nguyên tắc | Cách làm |
|---|---|
| Có lớp "nền" | Mạng học riêng lớp nền (tay không, tường, bàn, giấy khác, quần áo). Gặp nền thì im lặng. Lớp nền chỉ dùng nội bộ, không bao giờ đọc ra |
| Ngưỡng tin cậy | FPGA trả về điểm (logit) của từng lớp. Pi lấy **độ chênh giữa lớp cao nhất và lớp nhì**; chênh ít thì coi như "không chắc" |
| Bỏ phiếu nhiều khung | Chỉ đọc khi ít nhất K trong N lần nhìn gần nhất cùng một mệnh giá và đều chắc (ví dụ 5 trong 7, nhóm chốt sau khi đo) |
| Không chắc thì nói | Quá vài giây vẫn không đủ phiếu thì nói "chưa rõ, đưa lại gần" |
| Chế độ 2 chặt hơn | Chỉ đọc tổng khi **mọi tờ** đều chắc và số tờ ổn định qua nhiều khung. Có tờ chưa chắc thì nói "chưa rõ, trải các tờ ra" |
| Chấm theo tiền | Ngoài độ chính xác, báo **tỉ lệ đọc sai** và **số tiền sai trung bình**. Nhầm 500.000 thành 20.000 tính nặng hơn nhầm 2.000 thành 1.000 |

Cách chọn ngưỡng và cách đo: `HUAN_LUYEN_DANH_GIA.md` mục 4–5.

## 6. Điện năng: Pi chỉ là nguyên mẫu

- Raspberry Pi 5 tiêu thụ **cỡ vài watt** (con số thật phải đo bằng đồng hồ đo USB, ghi vào `NHAT_KY.md`). Như vậy **không hợp làm thiết bị đeo dùng pin cả ngày**.
- Trong cuộc thi, Pi chỉ là **nguyên mẫu để demo**: board ZERO7 bắt buộc cắm lên Pi, Pi lo camera và âm thanh.
- Ý tưởng tiết kiệm điện cho sản phẩm thật nằm ở **thiết kế hệ thống**, không ở Pi:
  - trạng thái Chờ: camera chậm, chỉ phát hiện chuyển động, CNN không chạy;
  - CNN chỉ chạy khi có tiền, và chạy rất nhanh rồi nghỉ (tốc độ cao = thời gian bật ngắn);
  - INT4 giảm bộ nhớ và mạch nhân.
- Sản phẩm thật: thay Pi bằng vi điều khiển nhỏ + camera rẻ + FPGA/ASIC nhỏ. Nhóm **không** khẳng định số pin bao nhiêu giờ nếu chưa đo.

Câu nói gợi ý khi thuyết trình: "Pi trong demo là bộ nguyên mẫu. Phần đóng góp của nhóm là lõi CNN trên FPGA và cách thiết bị chỉ thức dậy khi cần."

## 7. Điểm khác với cách làm phổ biến

- **Không dùng YOLO, MobileNet hay app điện thoại** làm giải pháp chính. Những mạng này quá lớn cho XC7S25 (không có DDR, 202 KB BRAM). Mạng của nhóm chỉ dùng Conv 3×3, ReLU, MaxPool 2×2, Linear như cả repo.
- Mạng nhỏ nhưng được bù bằng: ảnh màu (màu là đặc trưng mạnh nhất của tiền Việt), dữ liệu sát kịch bản thật, và bỏ phiếu nhiều khung.
- Công trình liên quan (nhận dạng tiền Việt Nam bằng CNN, ứng dụng đọc tiền cho người khiếm thị): nhóm **cần tìm và trích dẫn** trong báo cáo; tài liệu này chưa liệt kê nguồn nào vì chưa kiểm chứng.

## 8. Các điểm nhóm cần chốt

| # | Câu hỏi | Đề xuất | Hạn |
|---|---|---|---|
| 1 | Bỏ hẳn đề tài đếm xe hay giữ làm dự phòng? Class 1 B3c vẫn là dự phòng cuối | **Chốt 20/12: bỏ hẳn đếm xe.** Giữ code `class2_vehicle/` để tham khảo, xóa dữ liệu xe khỏi máy. Class 1 B3c vẫn là dự phòng cuối | ✅ 20/12 |
| 2 | Những mệnh giá nào? | 9 lớp tờ polymer và cotton thường gặp: 1.000, 2.000, 5.000, 10.000, 20.000, 50.000, 100.000, 200.000, 500.000 + lớp nền. Tờ 100, 200, 500 đồng vẫn có trong danh sách của NHNN nhưng hiếm gặp: coi là nền hoặc thêm sau (`DU_LIEU.md` mục 1) | 13/12 |
| 3 | Ảnh màu 64×64 hay ảnh xám? | Màu 64×64; thử thêm 48×48 và xám để so | 20/12 |
| 4 | Ngưỡng chấp nhận cho chế độ 1 | Tỉ lệ đọc sai trên tập test thật ≤ 1%, tỉ lệ đọc được ≥ 90% sau bỏ phiếu (đề xuất, chốt sau khi có số đầu tiên) | 27/12 |
| 5 | Dùng INT4 khi nào? | Chỉ khi độ chính xác số nguyên giảm ≤ 1 điểm % so với INT8 **và** tỉ lệ đọc sai không tăng | 27/12 |
| 6 | Chế độ 2: phương án nào? | Phương án C "tìm rồi phân loại, cả hai trên FPGA" (`model_spec.md` mục 4) | 03/01 |
| 7 | Có làm chế độ 2 trên board không? | Có nếu cổng 10/01 đạt; không thì chế độ 2 chỉ demo bằng `golden` và nói rõ | 10/01 |
| 8 | Cách đeo camera khi demo | Camera Module của Pi kẹp trên áo bằng dây cáp dài; Pi + pin dự phòng trong túi đeo | 17/01 |
| 9 | Ai giữ tiền mẫu, cần bao nhiêu tờ | Mỗi mệnh giá ít nhất 6 tờ khác nhau (khác số sê-ri, cũ mới khác nhau); mượn người nhà, trả lại sau mỗi buổi quay | 13/12 |
| 10 | Thời gian "tự ngủ", số K/N khi bỏ phiếu | Chốt sau khi đo trên Pi | 24/01 |
| 11 | Hỏi BTC: đề tài này có hợp Class 2 không, demo hybrid thế nào | Sửa Email 2 trong `class2_vehicle/docs/EMAIL_MAU.md` cho đề tài mới | 13/12 |

## 9. Câu hỏi giám khảo dự kiến

| Câu hỏi | Ý trả lời |
|---|---|
| Sao không dùng app điện thoại? | Nhiều người mù, người già không dùng được smartphone; app cần mở máy, mở app, hướng camera. Thiết bị này bật một lần, không cần bấm, không cần mạng. Nếu có app cụ thể hỗ trợ tiền Việt thì nhóm nêu tên sau khi đã tự kiểm chứng |
| Pi 5 tốn điện, đeo cả ngày sao được? | Đồng ý. Pi chỉ là nguyên mẫu bắt buộc của ZERO7. Đã đo: Pi tốn ___ W ở trạng thái Chờ, ___ W khi Đọc (điền số đo thật). Đóng góp là lõi CNN nhỏ và máy trạng thái chỉ cho CNN chạy khi cần; sản phẩm thật thay Pi bằng vi điều khiển |
| Đọc sai thì sao? | Đọc sai nguy hiểm hơn không đọc: lớp nền, ngưỡng tin cậy, bỏ phiếu K/N khung, chế độ 2 chỉ đọc tổng khi mọi tờ chắc. Đưa bảng tỉ lệ đọc sai, tỉ lệ đọc được, số tiền sai trung bình đo trên tập test thật |
| Vì sao không dùng YOLO/MobileNet? | Quá lớn cho XC7S25 (không DDR, 202 KB BRAM, 80 DSP). Mạng của nhóm khoảng 20 nghìn tham số, 3,8 triệu MAC |
| Dữ liệu ít, có học thuộc không? | Chia train/val/test **theo từng tờ và từng buổi quay**: tờ trong tập test chưa từng xuất hiện khi huấn luyện, quay ở buổi khác. Tập test là ảnh chụp thật |
| INT4 có làm giảm độ chính xác không? | Đưa bảng float / INT8 / INT4 (QAT) đo trên cùng tập test; chỉ dùng INT4 nếu giảm không đáng kể. Đưa cả số LUT/DSP của bộ nhân INT4 và INT8 từ báo cáo tổng hợp |
| Tốc độ bao nhiêu, nghẽn ở đâu? | Đưa bảng thời gian từng khâu đo trên board: truyền SPI, tính trên FPGA (số chu kỳ ÷ tần số), Pi. Ước lượng hiện tại: SPI chiếm phần lớn (`PHAN_CUNG.md` mục 4) |
| Tốc độ dư dùng làm gì? | Nhìn nhiều lần (nhiều khung, nhiều vị trí cắt) rồi bỏ phiếu: đổi tốc độ lấy an toàn |
| Tiền giả? | Không làm. Thiết bị đọc mệnh giá, không xác thực tiền |
| Tiền xu, tờ 100/200/500 đồng? | Hiếm gặp trong mua bán hằng ngày, chưa làm; thiết bị coi là nền và im lặng (tùy điểm chốt số 2) |
| Hai tờ chồng khít lên nhau? | Camera không thấy tờ bên dưới, không thiết bị nhìn nào đếm được. Thiết bị chỉ đọc những gì thấy rõ, và nhắc "trải các tờ ra" khi thấy vùng tiền lớn bất thường |
| Quyền riêng tư khi camera đeo trên áo? | Ảnh chỉ nằm trong RAM để tính, không lưu, không gửi đi đâu |
| Khác gì nghiên cứu nhận dạng tiền đã có? | Chạy hoàn toàn trên FPGA rất nhỏ, có tiêu chí an toàn và chế độ nhiều tờ có tổng; dẫn chứng các nghiên cứu đã có (cần tìm, kiểm chứng) |
| Thiết bị bao nhiêu tiền? | Chưa tính được giá sản phẩm thật; chỉ nêu linh kiện của nguyên mẫu nếu đã có hóa đơn hoặc báo giá |

## 10. Tiến độ

Đánh dấu `[x]` khi xong. Chi tiết theo tuần: [`PLAN.md`](../quan_ly/PLAN.md); quyết định và kết quả theo ngày: [`NHAT_KY.md`](../quan_ly/NHAT_KY.md).

| | Hạng mục | Trạng thái |
|---|---|---|
| [x] | Tài liệu thiết kế `docs/` | 10/12 |
| [x] | Nhóm đồng ý đề tài, cho viết code | 10/12 |
| [x] | Code Python chế độ 1 (`model/`) và phần mềm Pi (`pi/`) | 10/12, trên nhánh `class2-money` |
| [x] | Tài liệu học `documentation/` (11 chương, chạy từ A đến Z) | 10/12 |
| [x] | Chạy thử phần chỉ cần NumPy (golden, xuất `.mem`, chọn ngưỡng, Pi `fake`/`golden`) | 10/12 |
| [x] | Dữ liệu tiền Việt công khai (4 bộ GitHub + BlindTrix) → `.npz`, test khác nguồn | 12/12 |
| [x] | 8 họ kiến trúc; vòng sàng lọc 12 biến thể (`thi_nghiem.py`), chạy trên D1 và D2 | 12–13/12 |
| [x] | Code chế độ 2: `prepare_multi`, `make_composite`, `finder` (L8), `doc_tong` | 12/12 |
| [x] | Lộ trình phần cứng A–Z (`documentation/14`) | 12/12 |
| [x] | Vòng chung kết: QAT INT8/INT4, golden (E8, P5, M16 × 2 seed); ứng viên tạm M16_64c QAT INT4, dự phòng E8 QAT INT8 | 13/12 |
| [ ] | Chốt các điểm ở mục 8 | |
| [x] | Quay video đợt 1 (125 video: 54 tờ × vị trí + 5 nền) | 13/12 |
| [ ] | Ghi âm giọng đọc | |
| [ ] | Huấn luyện trên dữ liệu thật, chọn ngưỡng, QAT INT8/INT4 | cổng 27/12 |
| [ ] | Chế độ 2 trên ảnh thật nhiều tờ tự chụp | cổng 10/01 |
| [ ] | RTL: cả mạng (`money_core`: `conv_engine` + `fc_engine` + `argmax_margin`) khớp golden từng bit (13/12, yosys 73/80 DSP); còn H2b tăng tốc, SPI + `money_top`, tổng hợp Vivado XC7S25 | |
| [ ] | Chạy trên board, đo tốc độ, diện tích, công suất | 24/01 |
| [ ] | Nộp báo cáo cuối + báo cáo tổng hợp | 31/01 |
