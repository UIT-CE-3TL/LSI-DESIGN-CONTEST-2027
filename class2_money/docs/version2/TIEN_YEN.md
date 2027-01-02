# Thêm tiền Yên: dữ liệu lấy ở đâu, có được dùng không

Ý của thầy. Lý do: cuộc thi ở Hokkaido, giám khảo có thể đưa chính tờ tiền trong ví ra thử. Nhật có sẵn sản phẩm cùng mục đích (mục 4), nên có mốc để so.

## 1. Đọc những tờ nào

| Mệnh giá | Mẫu 2024 (phát hành 03/07/2024) | Mẫu 2004 | Cỡ (mm) | Làm? |
|---|---|---|---|---|
| 1.000 | Kitasato Shibasaburō | Noguchi Hideyo | 76 × 150 | Có, cả hai mẫu |
| 5.000 | Tsuda Umeko | Higuchi Ichiyō | 76 × 156 | Có, cả hai mẫu |
| 10.000 | Shibusawa Eiichi | Fukuzawa Yukichi | 76 × 160 | Có, cả hai mẫu |
| 2.000 | không có mẫu mới | (mẫu 2000) | | Không, ít gặp |

- Mẫu 2004 vẫn còn giá trị sau khi có mẫu 2024 ([Bộ Tài chính Nhật](https://www.mof.go.jp/english/policy/currency/banknotes/20231212.html)), nên thiết bị phải đọc được cả hai.
- Cỡ và ngày phát hành: [Ngân hàng Nhật Bản](https://www.boj.or.jp/en/note_tfjgs/note/valid/issue.htm).
- Hai mẫu của cùng mệnh giá dùng **chung một lớp**.

**Tiền xu** (thêm 02/01/2027, Thắng yêu cầu đủ các mệnh giá thông dụng):

| Xu | Đặc điểm dễ nhận | Chỗ dễ nhầm |
|---|---|---|
| 1 yên | Nhôm, trắng xám, nhỏ nhất | |
| 5 yên | Vàng, **có lỗ** | 50 yên (cũng có lỗ) |
| 10 yên | Màu đồng nâu | |
| 50 yên | Trắng bạc, **có lỗ** | 5 yên |
| 100 yên | Trắng bạc, không lỗ | 500 yên |
| 500 yên | To nhất; mẫu mới từ 2021 có hai màu | 100 yên |

Mạng đầy đủ có **19 lớp**: nền, 9 VND, 3 tờ Yên, 6 xu Yên. Mã lớp đề xuất: 10–12 là tờ 1.000, 5.000, 10.000; 13–18 là xu 1, 5, 10, 50, 100, 500.

**Làm tờ trước, xu sau**, vì xu khó hơn với máy này:

- Ảnh vào mạng chỉ 64×64 điểm, xu nhỏ nên phải đưa sát camera mới đủ chi tiết.
- Mất kích thước thật: nhìn một ảnh không biết xu to hay nhỏ, nên 100 và 500 yên dễ lẫn.
- Dự án mở [YenYOLO](https://github.com/ch40xx/YenYOLO) (YOLOv8) tự ghi: mặt hoa hay bị đọc sai, 5 yên lẫn với 50 yên, dù mAP50 trên tập của họ là 0,995.

## 2. Nguồn dữ liệu đã tìm được

| Nguồn | Có gì | Giấy phép | Dùng được? |
|---|---|---|---|
| **japan** (Roboflow), 1,38k ảnh | Lớp 1, 5, 10, 50, 100, 500 và tờ 1.000, 2.000, 5.000, 10.000 | Chưa xem được | Thắng tìm 02/01 **không thấy** trên Roboflow |
| [**japanese-yen-test-3**](https://universe.roboflow.com/test-e1k2n/japanese-yen-test-3) (Roboflow, Test), 1.489 ảnh | **Chỉ có xu**: 6 loại × 2 mặt = 12 lớp (`_u` là mặt sau). Có xu 500 hai màu (mẫu mới) | **CC BY 4.0** (Thắng xem 02/01) | **Được**, ghi nguồn. Ảnh có vẻ là xu cắt ra dán lên nền xám rồi làm méo, nên số xu gốc có thể ít hơn nhiều |
| [japanese-yen-test-2](https://universe.roboflow.com/test-e1k2n/japanese-yen-test-2) (cùng tác giả), 1.489 ảnh | 12 lớp như trên | CC BY 4.0 | Nhiều khả năng trùng `test-3`. Chỉ lấy `test-3`, kiểm trùng khi tải |
| **jpdtwd** (Roboflow, twdjpd2406), 3.338 ảnh | Đủ 6 xu và tờ 1.000, 5.000, 10.000 yên, lẫn tiền Đài Loan | Chưa xem được | Ưu tiên 2, chưa rõ bao nhiêu ảnh là tiền Yên |
| [doller](https://universe.roboflow.com/ive-fxcgp/doller-ikrdw) (Roboflow, IVE), 102 ảnh | Trang hiện ghi 6 lớp, 4 lớp nhìn thấy đều là đô la Hồng Kông | Public Domain | **Bỏ**: quá ít ảnh, không thấy lớp Yên |
| Japan Yen - 1000 (Roboflow, Ampliaciones), 200 ảnh | Tờ 1.000 yên, ảnh bìa là mẫu 2004 | Chưa xem | Nhiều khả năng là bản chép của bộ Divisas (cùng tên, cùng 200 ảnh) |
| Japan-Coin-Money (Roboflow, Bui Van Thu), 108 ảnh; coin(Japan), 53 ảnh | Lớp chỉ ghi `coin`, `500` | Chưa xem | **Bỏ**: không có nhãn mệnh giá |
| **Japan cash detection** (Roboflow, aasda), 393 ảnh | Đủ 6 xu và tờ 1.000, 2.000, 5.000, 10.000 | Chưa xem được | Thắng tìm 02/01 **không thấy** trên Roboflow |
| [CV Japanese Coins](https://universe.roboflow.com/cv-final-project/cv-japanese-coins) (Roboflow, CV Final Project), 245 ảnh | 6 loại xu, nhiều xu trong một ảnh | Chưa xem được | Ưu tiên 1: ảnh chụp nền thật, hợp làm tập test xu |
| [COIN](https://universe.roboflow.com/yolov5-lktrd/coin-k1mo2) (Roboflow, YOLOv5), 3,31k ảnh | Xu nhiều nước, có xu 10 yên | Chưa xem được | Chưa rõ số ảnh Yên |
| [japan 100 yen](https://universe.roboflow.com/yolov5-lktrd/japan-100-yen) (Roboflow, YOLOv5), 100 ảnh | Xu 100 yên | Chưa xem được | Nhỏ |
| [Currency Detector](https://universe.roboflow.com/machine-learning-b9zv0/currency-detector-cb86z) (Roboflow), 1,16k ảnh | Nhiều nước, có tờ 1.000 và 10.000 yên | Chưa xem được | Chưa rõ số ảnh Yên |
| [Pendeteksi Uang Koin](https://universe.roboflow.com/diaz-usna/pendeteksi-uang-koin) (Roboflow), 75 ảnh | 6 loại xu Yên, lẫn xu nước khác | Chưa xem được | Quá nhỏ |
| [Japanese-Coin-Classifier](https://github.com/a-mohsen/Japanese-Coin-Classifier) (GitHub), 1.737 ảnh trong danh sách | 6 xu, mỗi loại khoảng 290 ảnh **đã nhân lên** từ ảnh Google Images | Không ghi giấy phép, ảnh gốc của nhiều chủ | **Không dùng** |
| [Japon Yen - 1000](https://universe.roboflow.com/divisas/japon-yen-1000) (Roboflow, Divisas) | 200 ảnh, 1.000 yên, đăng 11/2022 nên là mẫu cũ | CC BY 4.0 | Được, ghi nguồn |
| [Japon Yen - 10000](https://universe.roboflow.com/divisas/japon-yen-10000) (Roboflow, Divisas) | 200 ảnh, 10.000 yên, khoảng 2022, mẫu cũ | CC BY 4.0 | Được, ghi nguồn |
| [Japon Yen - 1000](https://universe.roboflow.com/segunda-revision-2/japon-yen-1000-siuxg) (Roboflow, Segunda Revision 2) | 200 ảnh 1.000 yên, **có thể trùng** bộ Divisas | CC BY 4.0 | Phải lọc trùng trước |
| [yen](https://universe.roboflow.com/yens-room/yen-xan3t) (Roboflow, yens room) | 94 ảnh, lớp 1.000, 10.000 và `yen`, 10/2024 | CC BY 4.0 | Được, ghi nguồn |
| [money](https://universe.roboflow.com/yolov5-lktrd/money-ntlqm) (Roboflow, YOLOv5) | 205 ảnh, có lớp 1.000 yên | CC BY 4.0 | Được, phải xem ảnh trước |
| [BankNote-Net](https://github.com/microsoft/banknote-net) (Microsoft) | 17 loại tiền, **có JPY**, không có VND. Chỉ phát hành vector 256 số, **không có ảnh** | CDLA-Permissive-2.0 | Được, nhưng không huấn luyện mạng nhìn ảnh được; chỉ để trích dẫn |
| Bộ JCB, ĐH Hosei (Nhật) | 7.097 ảnh, 6 loại xu + tờ 1.000, 5.000, 10.000, chụp bằng kính camera rẻ tiền. Mẫu cũ | Không thấy công bố | **Đã gửi thư xin 02/01/2027**, chờ trả lời ([`THU_XIN_PHEP.md`](THU_XIN_PHEP.md)) |
| **DMC-DB1**, ĐH Dongguk (Hàn Quốc), [bài Sensors 17(7), 1595, 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5539635/) | **1.462 ảnh tờ Yên**, 28 lớp; mỗi mệnh giá tách 4 chiều, nên khoảng 7 mệnh giá hoặc mẫu (suy ra, bài không liệt kê). Quét bằng máy đếm tiền, trước 2017 nên không có mẫu 2024 | Bài ghi là công khai. [Trang của lab](http://dm.dgu.edu/link.html) vẫn mở được (02/01/2027) nhưng chỉ còn mục 106 đến 40, không còn bộ này. Các bộ khác trên trang chỉ cho dùng phi thương mại | **Đã gửi thư xin 02/01/2027**, chờ trả lời; thư ở [`THU_XIN_PHEP.md`](THU_XIN_PHEP.md) mục 4. Ảnh quét phẳng, không phải ảnh camera |
| [SNRdataset](https://github.com/ejeong93/SNRdataset) (GitHub) | 20.135 ảnh tờ 1.000, 2.000, 5.000, 10.000 yên | MIT | **Không dùng được**: ảnh xám 160×45, chỉ cắt dòng số sê-ri, không thấy mặt tờ tiền |
| Ảnh trên trang Ngân hàng Nhật Bản | Ảnh 50 dpi cả hai mẫu | Muốn dùng ảnh phải hỏi trước | Không dùng để huấn luyện |
| Nhóm tự quay | | | **Không làm được**: nhóm không có tờ Yên |

Lượt tìm 02/01 trên GitHub, Kaggle, Hugging Face, trang tiếng Nhật: không thấy bộ ảnh tờ Yên nào khác có đủ 1.000, 5.000, 10.000 chụp bằng camera và tải được ngay.

### Đã đủ chưa? (đánh giá 02/01/2027)

**Chưa thể nói là đủ.** Các bộ mới tìm ra có vẻ phủ hết mệnh giá thông dụng, nhưng giấy phép, số ảnh từng lớp và mẫu tờ tiền chưa xem được. Số ảnh và tên lớp ở trên lấy từ trang tìm kiếm và ảnh chụp màn hình.

| Nhóm | Trước 02/01 | Sau khi tìm thêm | Còn thiếu để gọi là đủ |
|---|---|---|---|
| Tờ 1.000, 10.000 | Dưới 900 ảnh | Thêm 3 bộ có hai lớp này | Xác nhận có **mẫu 2024** |
| Tờ 5.000 | **0 ảnh** | **Vẫn 0 ảnh tải được**: 2 bộ không mở được, `jpdtwd` chưa xem | Bộ JCB, bộ DMC-DB1, hoặc có tờ thật để quay |
| Tờ 2.000 | 0 | 2 bộ có lớp này | Không làm, ít gặp |
| 6 loại xu | Chỉ có JCB, chưa được phép | Ít nhất 4 bộ có đủ 6 loại | Đếm số ảnh, lọc trùng, xem đủ hai mặt |

**Ngưỡng đủ (đề xuất):** mỗi lớp ≥ 300 ảnh gốc khác nhau sau khi lọc trùng, từ ≥ 2 nguồn; trong đó một nguồn để riêng làm tập test. Tờ tiền phải có cả mẫu 2004 và 2024.

Bộ của Roboflow hay có ảnh đã nhân lên (xoay, đổi sáng), nên phải đếm **ảnh gốc** chứ không đếm số file.

## 3. Kế hoạch: chỉ dùng ảnh có sẵn (sửa 02/01/2027)

**Nhóm không có tờ tiền hay xu Yên nào nên không tự quay được.**

| Tình huống ngày **12/01** | Làm gì |
|---|---|
| Tờ và xu đều đạt ngưỡng đủ | Huấn luyện mạng 19 lớp |
| Chỉ tờ đạt | Mạng 13 lớp (nền, 9 VND, 3 tờ Yên) |
| Cả hai không đạt | Giữ 10 lớp. Phần Yên chỉ là thí nghiệm trên laptop, **không đưa vào bitstream nộp** |

Bộ JCB của ĐH Hosei nếu được phép thì dùng thêm, nhưng kế hoạch không còn phụ thuộc hoàn toàn vào nó.

**Giới hạn phải ghi rõ trong báo cáo, dù ở tình huống nào:**

- Chưa thử với tiền Yên thật trước camera Pi, nên điểm chỉ là điểm trên ảnh có sẵn.
- Nếu không tìm được ảnh mẫu 2024 thì phải nói rõ là chỉ đọc mẫu 2004. Tờ mẫu 2024 là tờ giám khảo dễ có trong ví nhất.
- Không demo đọc tiền Yên trực tiếp nếu chưa từng thử tiền thật.

**Điều kiện để giữ lớp Yên trong bản cuối:** độ chính xác và tỉ lệ đọc nhầm của tiền Việt không được xấu đi so với mạng 10 lớp, chấm trên cùng tập test; tờ Yên đạt ≥ 90 %, xu đạt ≥ 85 % trên nguồn để riêng.

Nếu sau này mượn được tờ thật thì quay bằng camera Pi, cùng cách với buổi b05, đặt tên `jpy1000m24_t01_b06_thang_codinh` (m24 = mẫu 2024, m04 = mẫu 2004).

## 4. Mốc so sánh từ Nhật

| Công trình / sản phẩm | Cách làm | Kết quả công bố |
|---|---|---|
| [Bui và cộng sự, ĐH Hosei, 2022](https://doi.org/10.15002/00025360) | Hai mạng YOLOv4 (ảnh màu + ảnh độ sâu), 9 lớp | mAP 74,1 % ở IoU 0,25; riêng tờ: 1.000 = 49,4 %, 5.000 = 71,2 %, 10.000 = 79,1 %. Không ghi tốc độ |
| Bui, Ho, Peng, Zhou, [VizWiz Workshop, CVPR 2020](https://vizwiz.org/workshops/2020-workshop/) | Bản đầu của công trình trên | mAP 78,86 %, recall 85 % (theo tóm tắt) |
| [Takeda và Omatu, 1995](https://scite.ai/reports/high-speed-paper-currency-recognition-m3Qe52), IEEE Trans. Neural Networks 6(1), 73–77 | Mạng nơ-ron nhỏ cho tiền Yên và USD trong máy đếm tiền | Cần đọc toàn văn |
| [言う吉くん](https://apps.apple.com/jp/app/id760451884) (Cục In ấn Quốc gia Nhật) | Ứng dụng điện thoại miễn phí, đọc mệnh giá bằng giọng nói | Không công bố độ chính xác |
| [GLORY QN-20](https://corporate.glory-global.com/groupinfo/news/detail/id=561), 2014 | Máy cầm tay cho người khiếm thị, áp một góc tờ tiền lên máy | Không công bố độ chính xác |

## 5. Quy định về hình ảnh tiền (nhóm không phải luật sư, hỏi thầy khi cần)

| | Nhật | Việt Nam |
|---|---|---|
| Quy định chính | Cấm sản xuất, bán vật **dễ nhầm với tiền thật**; xét theo mức giống, kích thước, chất liệu, có chữ "見本" (mẫu) hay không ([Bộ Tài chính Nhật](https://www.mof.go.jp/faq/currency/07af.htm), [BOJ](https://www.boj.or.jp/en/note_tfjgs/note/security/gizo0410a.htm)) | Nghị định 87/2023/NĐ-CP, điều 17 và 18. Bản sao phải đạt **một trong các điều kiện**: không quá 1/3 mặt tờ; một mặt với kích thước < 75 % hoặc > 150 % tờ thật; hai mặt < 50 % hoặc > 200 %; bản điện tử đưa lên mạng tối đa **72 dpi** ở cỡ tờ thật ([tóm tắt](https://baotintuc.vn/van-ban-moi/quy-dinh-moi-ve-dieu-kien-tieu-chuan-sao-chup-tien-viet-nam-20231212202350469.htm)) |
| Nhóm nên làm | Không in tờ Yên cỡ thật. Không tải ảnh BOJ về dùng khi chưa hỏi | Ảnh tiền trong slide, báo cáo, GitHub: tờ 500.000 (152 mm) rộng **tối đa khoảng 430 điểm ảnh**. Không in cỡ thật. Không đăng bộ ảnh huấn luyện |

Việc phải làm: rà lại các ảnh tờ tiền trong slide đang công khai trên GitHub theo cột Việt Nam, và hỏi thầy.
