# Video, cảnh demo và gán nhãn – Class 2

Tài liệu này ghi lại cách nhóm thu video đường phố Việt Nam, biến video thành dữ liệu có nhãn, và chia dữ liệu cho huấn luyện, tập test và demo. Nội dung tổng hợp từ các trao đổi ngày 08/12/2026.

## 1. "Cảnh demo" là gì và vì sao phải chốt trước

**Cảnh demo** là loại hình ảnh mà camera của Raspberry Pi sẽ nhìn thấy khi nhóm trình diễn hệ thống (thuyết trình 05/03/2027, báo cáo, video minh họa). Theo kế hoạch:

- Nhóm quay video đường phố Việt Nam **từ cầu vượt hoặc tầng cao, nhìn chếch xuống đường**.
- Lúc demo, chiếu video đó lên màn hình. Camera Pi quay liên tục màn hình, cắt vùng quan sát, gửi sang FPGA; Pi vẽ chấm vị trí và số xe theo thời gian thực. Chi tiết ở [`DEMO.md`](DEMO.md).

Mạng chỉ làm tốt trên loại ảnh giống ảnh nó đã học. Dữ liệu hiện có đều lệch so với cảnh demo:

| Đặc điểm | Cảnh demo | COCO | VisDrone |
|---|---|---|---|
| Vị trí camera | Cầu vượt / tầng 2–4, cao khoảng 5–15 m, chếch 30–60° | Người cầm máy, ngang tầm mắt | Drone, cao vài chục đến hàng trăm mét, gần như nhìn thẳng xuống |
| Cỡ xe trong ảnh 96×96 | Vừa phải, các xe gần cùng cỡ | Rất chênh lệch | Rất nhỏ, dày đặc |
| Loại xe | Xe máy chiếm đa số | Ô tô là chính | Có xe máy, đường Trung Quốc |

Vì vậy **F1 đo trên ảnh drone (khoảng 0,40 ngày 08/12) chưa nói lên mạng sẽ làm tốt đến đâu khi demo**. Con số dùng để quyết định ở cổng 21/12 phải đo trên một **tập test giống cảnh demo** (mục 4).

### Mô tả cảnh demo (nhóm điền và chốt)

> Camera cố định trên ______ (cầu vượt / tầng mấy), cao khoảng ___ m, chếch xuống khoảng ___°, nhìn đoạn đường ______ ban ngày. Mạng chỉ xét một vùng vuông trên mặt đường (`--roi`).

Mọi bước sau (chọn video, quay, gán nhãn, chấm điểm) đều theo đúng mô tả này.

## 2. Nguồn video

### Thứ tự ưu tiên cho dữ liệu

1. **Video Việt Nam từ trên cao, giống cảnh demo** (tự quay, video trên mạng): nguồn **chính**. UIT-VinaDeveS22, UIT-Drone21 và bộ CCTV Đà Nẵng chỉ là nguồn phụ nếu xin được (link tải của UIT đã mất, xem `DU_LIEU.md` mục 1.1).
2. **Camera giao thông nước khác có nhiều xe máy** (ví dụ Dhaka-AI, Bangladesh): bổ sung tốt.
3. **VisDrone** (drone, nhiều xe máy): bổ sung cho góc trên cao.
4. **COCO** (ngang tầm mắt): chỉ bổ sung.

Không bắt buộc dữ liệu huấn luyện phải ở Việt Nam. Thứ tự quan trọng là: **góc nhìn và độ cao camera** > **loại xe và mật độ** (nhiều xe máy, chen sát) > hình dáng xe theo nước. Riêng **tập test cho cổng 21/12 nên là video Việt Nam**, vì đó đúng là cảnh demo.

### Video có sẵn trên mạng

| Nguồn | Dùng được không | Ghi chú |
|---|---|---|
| Pexels, Pixabay, Mixkit | **Được** | Kho video miễn phí. Pexels cho dùng cả mục đích thương mại, không bắt buộc ghi nguồn (vẫn nên ghi). Từ khóa: "Vietnam traffic", "Hanoi traffic", "Saigon traffic", "motorbike traffic aerial" |
| Camera giao thông TP.HCM (cổng giaothong.hochiminhcity.gov.vn, ứng dụng TTGT TP.HCM) | Cần kiểm tra điều khoản | Đúng cảnh camera giao thông Việt Nam, rất hợp làm tập test. Chỉ lưu tay một lượng vừa phải, không dùng tool tải tự động hàng loạt. Hỏi thầy hoặc Sở nếu định dùng nhiều |
| YouTube, TikTok của người khác | **Không nên** | Tải về thường trái điều khoản nền tảng; video thuộc bản quyền người quay. Chỉ dùng khi chủ video cho phép hoặc video ghi giấy phép Creative Commons |

Chỉ chọn video **đúng mô tả cảnh demo**: camera cố định, nhìn chếch xuống đường. Tránh video lia máy, zoom, hoặc quay ngang tầm mắt. Ghi mỗi video đã chọn vào bảng ở mục 7, gồm đường dẫn và giấy phép. Ghi nguồn trên slide khi chiếu.

### Tự quay

| Mục | Hướng dẫn |
|---|---|
| Địa điểm | 2–3 cầu vượt đi bộ hoặc tầng 2–4 nhìn xuống đường, mỗi chỗ một hướng nhìn khác nhau |
| Độ cao, góc | Cao khoảng 5–15 m, chếch xuống 30–60°, thấy rõ mặt đường và xe |
| Thiết bị | Điện thoại đặt **cố định** (giá đỡ, kẹp lan can), quay ngang, độ phân giải 1080p là đủ |
| Thời lượng | Mỗi chỗ 3–5 phút; quay 2 khung giờ khác nhau (ví dụ sáng và chiều); có thể thêm một đoạn buổi tối |
| An toàn, riêng tư | Đứng đúng chỗ dành cho người đi bộ; không chĩa máy vào nhà dân hay quay cận mặt người |
| Đặt tên file | `<địa điểm>_<ngày>_<giờ>.mp4`, ví dụ `cauvuot_hangxanh_1212_0800.mp4` |

Video tự quay là tư liệu chính cho demo và báo cáo: nhóm chủ động được góc quay, không vướng bản quyền, và có thể quay thêm bất cứ lúc nào.

## 3. Chia video: huấn luyện, test, demo

Chia **theo video hoặc theo địa điểm, ngay từ đầu**. Không chia ngẫu nhiên từng khung, vì khung liên tiếp gần giống nhau và sẽ làm điểm test đẹp giả.

| Phần | Lấy từ | Dùng để |
|---|---|---|
| Huấn luyện | Phần lớn video (nhiều địa điểm) | Mạng học đúng loại cảnh demo |
| **Tập test** | **Một địa điểm riêng** (hoặc video riêng), khoảng 150 khung | Đo F1 cho cổng quyết định 21/12 |
| Demo | Một **đoạn riêng** không trích khung | Chiếu lúc trình diễn; mạng chưa từng thấy nên kết quả là thật |

## 4. Từ video đến dữ liệu có nhãn

**Bước 1 – Trích khung** (không cần ffmpeg). Đoạn để demo thì loại ra bằng `--start/--end`:

```bash
cd ~/projects/lsi-design-contest-2027/class2_vehicle
python model/extract_frames.py ~/video/cauvuot_hangxanh_1212_0800.mp4 \
    --out ../data/class2/video_frames/hangxanh --every 2 --end 240
```

Có thể cắt sẵn vùng quan sát bằng `--roi x0,y0,cạnh` (giống vùng Pi sẽ cắt) và thu nhỏ bằng `--size 512` cho nhẹ.

**Bước 2 – Gán nhãn tâm xe** bằng công cụ của repo (cửa sổ đồ họa chạy thẳng trong WSL trên Windows 11):

```bash
python model/label_points.py ../data/class2/video_frames/hangxanh
```

| Thao tác | Phím / chuột |
|---|---|
| Chọn loại xe | `1` ô tô, `2` xe máy, `3` xe buýt, `4` xe tải |
| Thêm xe | Chuột trái vào **giữa** xe |
| Xóa xe | Chuột phải gần xe đó |
| Hoàn tác | `z` |
| Ảnh sau / trước | `n` hoặc Space / `p` |
| Lưu và thoát | `q` |

- Nhãn lưu ở `tam_xe.csv` trong thư mục ảnh, tự lưu mỗi khi chuyển ảnh. Mở lại công cụ thì tiếp tục từ ảnh chưa có nhãn.
- Ước lượng công sức: 150 khung × khoảng 20 xe ≈ 3.000 lần bấm. Chia cho 3 người, mỗi người khoảng 30–40 phút.
- Quy ước: chấm vào giữa thân xe. Xe bị khuất quá nửa hoặc quá nhỏ để nhận ra thì bỏ qua. Xe máy chở hàng cồng kềnh vẫn tính là xe máy.

**Bước 3 – Chuyển sang định dạng của repo:**

```bash
# phần dùng để huấn luyện
python model/prepare_boxes.py --format csv --images ../data/class2/video_frames/hangxanh \
    --csv ../data/class2/video_frames/hangxanh/tam_xe.csv --view top --name vn_hangxanh --point-size 60
# tập test: tên BẮT ĐẦU bằng test_  ->  chỉ dùng để chấm, không bao giờ dùng để huấn luyện
python model/prepare_boxes.py --format csv --images ../data/class2/video_frames/ngaba \
    --csv ../data/class2/video_frames/ngaba/tam_xe.csv --view top --name test_ngaba --point-size 60
```

`--point-size` là cạnh xe giả định (điểm ảnh của khung đã trích), chỉ dùng để quyết định xe có quá nhỏ hay không. Đặt gần cỡ một chiếc xe máy trong ảnh.

## 5. Huấn luyện và đo trên tập test giống cảnh demo

```bash
python model/train.py --sources visdrone_val,visdrone_train,coco_val,coco_train,vn_hangxanh --epochs 30 --balance
python model/evaluate.py --run F8_96g --sources test_ngaba --write
```

Lệnh `evaluate.py --sources test_ngaba` chấm **toàn bộ** tập test giống cảnh demo. F1 của ô tô và xe máy ở bảng này là con số dùng cho cổng quyết định 21/12 (xem [`LO_TRINH.md`](LO_TRINH.md)).

## 6. Rủi ro: camera quay lại màn hình

Khi demo, camera Pi quay màn hình đang chiếu video, nên ảnh sẽ khác video gốc một chút: lóa sáng, sọc nhiễu (moiré), màu nhạt đi. Khi mượn được Pi:

1. Chĩa camera vào màn hình, chạy `pi/vehicle_counter.py --source camera --backend golden`.
2. So số xe đếm được với khi chạy thẳng file video (`--source video.mp4`).
3. Nếu tụt nhiều: quay thêm một ít khung "camera nhìn màn hình", gán nhãn và đưa vào huấn luyện; chỉnh độ sáng màn hình, góc camera.

## 7. Bảng nguồn video đã dùng (nhóm cập nhật)

| Tên file | Nguồn (đường dẫn hoặc "tự quay") | Giấy phép | Địa điểm | Dùng cho (train / test / demo) |
|---|---|---|---|---|
| | | | | |
