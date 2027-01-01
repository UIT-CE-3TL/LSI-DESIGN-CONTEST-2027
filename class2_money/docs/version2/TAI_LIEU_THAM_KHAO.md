# Tài liệu tham khảo và mốc so sánh (tìm ngày 01/01/2027)

Cột "Đã đọc" ghi trung thực mức độ đọc: **toàn văn / tóm tắt / trang giới thiệu**. Chưa đọc toàn văn thì chỉ trích ý có trong tóm tắt.

## 1. Tiền Việt Nam

| # | Tài liệu | Kết quả | Đã đọc | Dùng để |
|---|---|---|---|---|
| V1 | Nguyễn Phương Huy, Dương Thị Mai Thương, [*A Solution for Developing a Deep Learning Architecture to Recognize Vietnamese Currency in Smart Embedded Systems for the Blind*](https://link.springer.com/chapter/10.1007/978-3-032-03859-3_3), ICERA 2024, LNNS 1611, tr. 24–34, Springer 2025 | Cần toàn văn | Trang giới thiệu | Mốc gần nhất: cùng tiền Việt, cùng người khiếm thị, cùng hệ nhúng |
| V2 | Lê Quốc Việt, Trịnh Đức Cường, Nguyễn Trường Thịnh, [*Thiết kế hệ thống nhận dạng và trả tiền giấy Việt Nam sử dụng trong máy bán hàng tự động*](https://text.123docz.net/document/3017904-proceedings-vcm-2012-86-thiet-ke-he-thong-nhan-dang-va-tra-tien-giay-viet-nam-su-dung.htm), VCM 2012, tr. 628–635 | 180/200 lần đúng, 0 lần sai mệnh giá, chỉ thử tờ 5.000 và 20.000; khoảng 3,2 giây | Bản trích | Cách làm bằng cảm biến, không dùng ảnh |
| V3 | Nhóm TS. Đinh Thị Thu Hương, ĐH Quốc tế Sài Gòn, ứng dụng SgBE, [bài trên Tạp chí KH&CN Việt Nam 07/2026](https://vjst.vn/tri-tue-nhan-tao-mo-them-doi-mat-so-cho-nguoi-khiem-thi-87164.html) | 505 ảnh: đúng **92,67 %**, nhầm **3,76 %** | Bài báo chí | Mốc "đọc đúng / đọc nhầm" trên điện thoại. Chưa tìm thấy bài khoa học gốc |
| V4 | [*Kính thông minh dành cho người khiếm thị*](https://vjst.vn/kinh-thong-minh-danh-cho-nguoi-khiem-thi-74378.html), Tạp chí KH&CN Việt Nam | Đọc được mọi tờ nếu không gấp; không có số đo | Bài giới thiệu | Sản phẩm cùng mục đích |
| V5 | bao-vu, [*Vietnamese Banknote*](https://universe.roboflow.com/bao-vu/vietnamese-banknote), Roboflow 2026, CC BY 4.0 | 12.022 ảnh; mAP@50 99,5 % trên tập của chính họ | Trang giới thiệu | **Bộ dữ liệu có giấy phép, có thể thay hai bộ chưa có phép.** Phải lọc trùng với `hoang1910` trước |

## 2. Tiền Yên

Xem bảng ở [`TIEN_YEN.md`](TIEN_YEN.md) mục 4. Thêm: Tanaka, Takeda và cộng sự, [*Recognition of Paper Currencies by Hybrid Neural Network*](https://core.ac.uk/download/12525167.pdf), 1998 (toàn văn mở);
Takeda, Nishikage, [紙幣用ニューロテンプレートマッチング識別手法の開発](https://www.jstage.jst.go.jp/article/ieejeiss1987/121/1/121_1_196/_pdf), IEEJ (toàn văn mở, tiếng Nhật).

## 3. Nhiều loại tiền, cho người khiếm thị

| # | Tài liệu | Kết quả | Đã đọc |
|---|---|---|---|
| M1 | Oviedo và cộng sự (Microsoft), [*BankNote-Net*](https://arxiv.org/abs/2204.03738), 2022 | 17 loại tiền, 112 mệnh giá, khoảng 24,8 nghìn ảnh; MobileNetV2 | Tóm tắt |
| M2 | Park, Park, [*MBDM: Multinational Banknote Detecting Model*](https://doi.org/10.3390/math11061392), Mathematics 2023 (truy cập mở) | Won, USD, Euro, dinar: accuracy 0,8396, recall 0,9334, F1 0,8840 | Tóm tắt |
| M3 | Pham và cộng sự, [*Deep Learning-Based Fake-Banknote Detection for the Visually Impaired*](https://doi.org/10.1109/ACCESS.2020.2984019), IEEE Access 2020 | USD, Euro, won, dinar. **Không có tiền Việt** (có bài tổng quan 2023 ghi nhầm) | Tóm tắt |
| M4 | Nguyễn Phương Huy, Dương Thị Mai Thương, [*An Approach to Deploying Convolutional Neural Networks Based on FPGA Technology for Image Recognition*](https://link.springer.com/chapter/10.1007/978-3-031-80943-9_35), Springer 2025 | Cùng tác giả bài V1, đưa CNN lên FPGA. Cần toàn văn để biết có dùng ảnh tiền không | Trang giới thiệu |

## 4. Bảng so sánh để đưa vào báo cáo

| | Bài toán | Phần cứng | Chỉ số công bố | So trực tiếp được không |
|---|---|---|---|---|
| **Nhóm, version 1** | Phân loại 10 lớp VND | FPGA XC7S25, 0,108 W (ước tính) | Accuracy 83,3 % (b04), đọc nhầm 2,1 % sau bỏ phiếu | |
| SgBE (V3) | Đọc tiền VND | Điện thoại | Đúng 92,67 %, nhầm 3,76 % | Gần nhất, nhưng khác tập ảnh |
| Hosei (Bui 2022) | Phát hiện 9 lớp xu + tờ JPY | GPU | mAP 74,1 % (IoU 0,25) | Không, khác bài toán |
| MBDM (M2) | Phát hiện nhiều loại tiền | GPU | F1 0,884 | Không, khác tiền |

Hai kết quả trên hai tập ảnh khác nhau thì không nói được bên nào tốt hơn. Muốn so công bằng phải chạy trên cùng tập test.

## 5. Khoảng trống của đề tài

Trong lần tìm này **chưa thấy** công trình nào nhận dạng tiền Việt hoặc tiền Yên bằng CNN **trên FPGA**. Khi trình bày chỉ nói "theo tìm hiểu của nhóm, chưa thấy", không nói "chưa ai làm".
Từ khóa tìm tiếp: `Vietnamese banknote recognition`, `banknote recognition FPGA`, `紙幣 識別 視覚障害者`, `Japanese banknote recognition CNN`.
