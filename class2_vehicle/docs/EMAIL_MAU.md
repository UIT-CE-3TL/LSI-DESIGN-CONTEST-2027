# Email mẫu – Class 2

Hai email soạn sẵn. Trước khi gửi, sửa các chỗ trong ngoặc vuông `[...]`.

| # | Gửi tới | Mục đích |
|---|---|---|
| 1 | Thầy Trần Hoàng Vũ (Hoang Vu Tran), ĐH Sư phạm Kỹ thuật – ĐH Đà Nẵng, **thvu@ute.udn.vn** (tác giả liên hệ, doi:10.32604/cmc.2026.078756) | Xin bộ dữ liệu CCTV Đà Nẵng. Không chờ hồi âm; nếu không được thì dùng UVH-26 |
| 2 | BTC LSI Design Contest, support@LSI-contest.com | Hỏi về Class 2, cách dự thi, chấm điểm, demo, jumper JP9/JP11 |

Đã bỏ email xin dữ liệu UIT-VinaDeveS22 / UIT-Drone21: link tải của UIT đã mất (`DU_LIEU.md` mục 1.1).

---

## Email 1 – Xin bộ CCTV Đà Nẵng

Bài báo ghi dữ liệu được cấp cho **nghiên cứu phi thương mại** khi gửi yêu cầu tới tác giả liên hệ, nên email nói rõ điều này.

**Gửi:** thvu@ute.udn.vn
**Tiêu đề:** Xin phép sử dụng bộ dữ liệu camera giao thông Đà Nẵng cho cuộc thi LSI Design Contest 2027

Kính gửi Thầy Trần Hoàng Vũ,

Em là Huỳnh Phạm Ngọc Thắng, sinh viên Khoa Kỹ thuật Máy tính, Trường ĐH Công nghệ Thông tin – ĐHQG-HCM. Nhóm em đang chuẩn bị dự thi LSI Design Contest in Hokkaido 2027 (https://www.lsi-contest.com/index_e.html) với đề tài đếm xe theo thời gian thực trên FPGA.

Nhóm em rất quan tâm đến bộ dữ liệu camera giao thông Đà Nẵng trong bài báo của Thầy trên tạp chí CMC (doi:10.32604/cmc.2026.078756). Thầy có thể cho nhóm em xin dữ liệu để dùng cho mục đích nghiên cứu phi thương mại (học tập và dự thi) được không ạ? Nhóm em cam kết không chia sẻ lại dữ liệu và sẽ trích dẫn bài báo của Thầy.

Em cảm ơn Thầy ạ.

Trân trọng,
Huỳnh Phạm Ngọc Thắng
Trường ĐH Công nghệ Thông tin – ĐHQG-HCM
[Số điện thoại]

---

## Email 2 – Hỏi BTC (song ngữ)

**Gửi bản tiếng Anh.** Bản tiếng Việt bên dưới dùng để cả nhóm và thầy Khải đọc, kiểm tra nội dung trước khi gửi; không gửi kèm.

Ghi chú:
- Nhóm **chưa đăng ký hay nộp gì** cho bất kỳ class nào. Trang chủ cuộc thi không có mẫu đăng ký riêng: đội dự thi bằng cách nộp báo cáo cuối và báo cáo tổng hợp trước 31/01/2027. Câu 1 hỏi lại để chắc chắn.
- Gửi từ email trường, CC thầy Khải (khaild@uit.edu.vn).
- Trang chủ cuộc thi có nhắc tới workspace Slack của cuộc thi; nếu nhóm đã vào Slack, có thể hỏi thêm ở đó.

### Bản tiếng Anh (gửi đi)

**To:** support@LSI-contest.com
**Cc:** khaild@uit.edu.vn
**Subject:** Questions about a Class 2 (ZERO7) entry – University of Information Technology, VNU-HCM

Dear LSI Design Contest Organizing Committee,

We are a team of three undergraduate students from the University of Information Technology (UIT), VNU-HCM, Vietnam (advisor: Assoc. Prof. Lam Duc Khai). We are preparing an entry for Class 2 (ZERO7) of the 30th LSI Design Contest in Hokkaido, and we would like to ask a few questions before finalizing our design.

1. **Entry.** From the contest website, we understand that there is no separate registration form, and that a team enters by submitting the final report and the synthesis report for the XC7S25CSGA225-1 by 31 January 2027. Is this correct, or should we notify you earlier of our class and team members?
2. **Topic.** We plan to implement a real-time vehicle counting and localization system on ZERO7. A small CNN on the XC7S25 outputs a 12×12 grid in which each cell indicates whether it contains the center of a car, a motorbike, a bus or a truck. The Raspberry Pi 5 captures camera frames, sends them to the FPGA over SPI, and displays the vehicle counts. Is this topic acceptable for Class 2?
3. **Evaluation.** How are Class 2 entries evaluated (for example: accuracy, processing speed, area, originality, live demonstration)? On the presentation day, will we need to run our system on data provided by the committee, or may we use our own traffic videos?
4. **Demonstration in the hybrid format.** If we present online, is a pre-recorded video of the system running on the board acceptable, or is a live demonstration required?
5. **ZERO7 jumpers JP9 / JP11.** These jumpers are marked "CUT" on the SPI lines shared with the QSPI flash. Could you explain their default state, and what we need to do to use SPI0 of the Raspberry Pi to communicate with the FPGA?

Thank you very much for your time. We look forward to your reply.

Best regards,
Huynh Pham Ngoc Thang, Duong Gia Thinh, Tong Tuan Thinh
University of Information Technology, VNU-HCM, Vietnam
[Email]

### Bản tiếng Việt (để đọc, không gửi)

**Gửi:** support@LSI-contest.com
**CC:** khaild@uit.edu.vn
**Tiêu đề:** Câu hỏi về việc dự thi Class 2 (ZERO7) – Trường ĐH Công nghệ Thông tin, ĐHQG-HCM

Kính gửi Ban tổ chức LSI Design Contest,

Chúng em là nhóm ba sinh viên đại học của Trường ĐH Công nghệ Thông tin (UIT), ĐHQG-HCM, Việt Nam (giảng viên hướng dẫn: PGS.TS. Lâm Đức Khải). Nhóm đang chuẩn bị dự thi Class 2 (ZERO7) của LSI Design Contest lần thứ 30 tại Hokkaido, và xin hỏi một số điều trước khi chốt thiết kế.

1. **Cách dự thi.** Theo trang web cuộc thi, nhóm hiểu là không có mẫu đăng ký riêng, và đội dự thi bằng cách nộp báo cáo cuối cùng cùng báo cáo tổng hợp cho chip XC7S25CSGA225-1 trước ngày 31/01/2027. Hiểu như vậy có đúng không, hay nhóm cần báo trước cho BTC về class và thành viên?
2. **Đề tài.** Nhóm dự định làm hệ thống đếm và định vị xe theo thời gian thực trên ZERO7. Một mạng CNN nhỏ trên XC7S25 cho ra lưới 12×12, mỗi ô cho biết ô đó có chứa tâm của một ô tô, xe máy, xe buýt hay xe tải hay không. Raspberry Pi 5 lấy khung hình từ camera, gửi sang FPGA qua SPI, rồi hiển thị số xe. Đề tài này có hợp lệ cho Class 2 không?
3. **Chấm điểm.** Class 2 được chấm theo những tiêu chí nào (ví dụ: độ chính xác, tốc độ xử lý, diện tích, tính độc đáo, demo trực tiếp)? Vào ngày thuyết trình, nhóm có phải chạy hệ thống trên dữ liệu do BTC cung cấp không, hay được dùng video giao thông của nhóm?
4. **Demo khi thi theo hình thức hybrid.** Nếu nhóm thuyết trình trực tuyến, video quay sẵn cảnh hệ thống chạy trên board có được chấp nhận không, hay bắt buộc demo trực tiếp?
5. **Jumper JP9 / JP11 của ZERO7.** Hai jumper này được đánh dấu "CUT" trên đường SPI dùng chung với flash QSPI. BTC có thể giải thích trạng thái mặc định của chúng, và nhóm cần làm gì để dùng SPI0 của Raspberry Pi giao tiếp với FPGA không?

Chân thành cảm ơn BTC đã dành thời gian. Nhóm mong nhận được phản hồi.

Trân trọng,
Huỳnh Phạm Ngọc Thắng, Dương Gia Thịnh, Tống Tuấn Thịnh
Trường ĐH Công nghệ Thông tin, ĐHQG-HCM, Việt Nam
[Email]
