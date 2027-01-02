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
- Hai mẫu của cùng mệnh giá dùng **chung một lớp**. Mạng có 13 lớp: nền, 9 mệnh giá VND, 3 mệnh giá JPY.

## 2. Nguồn dữ liệu đã tìm được

| Nguồn | Có gì | Giấy phép | Dùng được? |
|---|---|---|---|
| [Japon Yen - 1000](https://universe.roboflow.com/divisas/japon-yen-1000) (Roboflow, Divisas) | 200 ảnh, 1.000 yên, đăng 11/2022 nên là mẫu cũ | CC BY 4.0 | Được, ghi nguồn |
| [Japon Yen - 10000](https://universe.roboflow.com/divisas/japon-yen-10000) (Roboflow, Divisas) | 200 ảnh, 10.000 yên, khoảng 2022, mẫu cũ | CC BY 4.0 | Được, ghi nguồn |
| [Japon Yen - 1000](https://universe.roboflow.com/segunda-revision-2/japon-yen-1000-siuxg) (Roboflow, Segunda Revision 2) | 200 ảnh 1.000 yên, **có thể trùng** bộ Divisas | CC BY 4.0 | Phải lọc trùng trước |
| [yen](https://universe.roboflow.com/yens-room/yen-xan3t) (Roboflow, yens room) | 94 ảnh, lớp 1.000, 10.000 và `yen`, 10/2024 | CC BY 4.0 | Được, ghi nguồn |
| [money](https://universe.roboflow.com/yolov5-lktrd/money-ntlqm) (Roboflow, YOLOv5) | 205 ảnh, có lớp 1.000 yên | CC BY 4.0 | Được, phải xem ảnh trước |
| [BankNote-Net](https://github.com/microsoft/banknote-net) (Microsoft) | 17 loại tiền, **có JPY**, không có VND. Chỉ phát hành vector 256 số, **không có ảnh** | CDLA-Permissive-2.0 | Được, nhưng không huấn luyện mạng nhìn ảnh được; chỉ để trích dẫn |
| Bộ JCB, ĐH Hosei (Nhật) | 7.097 ảnh, 6 loại xu + tờ 1.000, 5.000, 10.000, chụp bằng kính camera rẻ tiền. Mẫu cũ | Không thấy công bố | **Đã gửi thư xin 02/01/2027**, chờ trả lời ([`THU_XIN_PHEP.md`](THU_XIN_PHEP.md)) |
| Ảnh trên trang Ngân hàng Nhật Bản | Ảnh 50 dpi cả hai mẫu | Muốn dùng ảnh phải hỏi trước | Không dùng để huấn luyện |
| Nhóm tự quay | | | **Không làm được**: nhóm không có tờ Yên |

Nhận xét: các bộ tải được cộng lại chưa tới 900 ảnh, chưa thấy bộ nào ghi rõ **có mẫu 2024**, và chưa tìm thấy bộ nào cho tờ 5.000. Vì vậy kết quả phần Yên phụ thuộc nhiều vào việc có xin được bộ JCB hay không.
Chưa mở từng ảnh của các bộ trên để kiểm tra; số ảnh và giấy phép lấy từ trang giới thiệu ngày 01/01/2027.

## 3. Kế hoạch: chỉ dùng ảnh có sẵn (sửa 02/01/2027)

**Nhóm không có tờ tiền Yên nào nên không tự quay được.** Phần Yên chỉ dùng ảnh tải về, và bộ JCB nếu được phép.

| Tình huống | Làm gì |
|---|---|
| Hosei cho dùng bộ JCB trước **12/01** | Huấn luyện mạng 13 lớp (nền + 9 VND + 1.000, 5.000, 10.000 yên) bằng JCB và các bộ Roboflow. Chấm điểm trên phần ảnh JCB để riêng |
| Không trả lời hoặc từ chối | Chỉ có ảnh 1.000 và 10.000 yên từ Roboflow. Làm thí nghiệm trên laptop với hai mệnh giá này, **không đưa vào bitstream nộp** |

**Giới hạn phải ghi rõ trong báo cáo, dù ở tình huống nào:**

- Chưa thử với tờ Yên thật trước camera Pi, nên điểm chỉ là điểm trên ảnh có sẵn.
- Ảnh tìm được nhiều khả năng đều là mẫu 2004. Tờ mẫu 2024, mẫu giám khảo dễ có trong ví nhất, có thể không đọc được.
- Không demo đọc tiền Yên trực tiếp nếu chưa từng thử tờ thật.

**Điều kiện để giữ lớp Yên trong bản cuối:** độ chính xác và tỉ lệ đọc nhầm của tiền Việt không được xấu đi so với mạng 10 lớp, chấm trên cùng tập test.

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
