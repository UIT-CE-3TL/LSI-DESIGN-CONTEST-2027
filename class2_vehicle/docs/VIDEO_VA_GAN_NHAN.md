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

1. **Video Việt Nam từ trên cao, giống cảnh demo** (tự quay, video trên mạng; bộ CCTV Đà Nẵng nếu xin được): nguồn **chính**.
2. **Camera giao thông cố định nước khác có nhiều xe hai bánh** (UVH-26 của Ấn Độ, tải công khai; Dhaka-AI của Bangladesh): bổ sung tốt.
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

Quy trình: **trích khung → gán nhãn sơ bộ bằng YOLO → người sửa lại → chuyển sang `.npz`**. Cảnh đông có 50–100 xe mỗi khung, nên bấm tay từ đầu rất lâu. YOLO (mạng phát hiện vật thể có sẵn, huấn luyện trên COCO) đánh dấu trước; người chỉ thêm xe bị sót, xóa chỗ sai và đổi loại xe.

**Cài một lần** (trong venv):

```bash
pip install ultralytics
pip uninstall -y opencv-python-headless
pip install --force-reinstall --no-deps opencv-python
```

Dòng 2–3 thay OpenCV bản không có cửa sổ bằng bản có cửa sổ, vì `label_points.py` cần mở cửa sổ ảnh (WSL trên Windows 11 hiện được cửa sổ Linux nhờ WSLg).

**Bước 1 – Trích khung** (không cần ffmpeg). Đoạn để demo thì loại ra bằng `--start/--end`:

```bash
cd ~/projects/lsi-design-contest-2027/class2_vehicle
python model/extract_frames.py ~/video/cauvuot_hangxanh_1212_0800.mp4 \
    --out ../data/class2/video_frames/hangxanh --every 2 --end 240
```

Có thể cắt sẵn vùng quan sát bằng `--roi x0,y0,cạnh` (giống vùng Pi sẽ cắt) và thu nhỏ bằng `--size 512` cho nhẹ.

**Bước 2 – Gán nhãn sơ bộ:**

```bash
python model/prelabel.py ../data/class2/video_frames/hangxanh
```

- Lần chạy đầu tự tải trọng số `yolo11m.pt` (khoảng 39 MB) vào `model/checkpoints/` (thư mục không commit).
- Kết quả ghi vào `tam_xe.csv` trong thư mục ảnh, kèm kích thước hộp YOLO thấy (cột `w`, `h`).
- Script chỉ gán cho ảnh chưa có nhãn, nên chạy lại không ghi đè phần đã sửa tay.
- YOLO hay sót xe máy nhỏ ở xa và hay nhầm xe tải nhỏ với ô tô. Đó là việc của bước 3.
- Chậm quá thì thêm `--model yolo11s.pt` (nhanh hơn, sót nhiều hơn).

**Bước 3 – Người sửa lại** bằng công cụ của repo:

```bash
python model/label_points.py ../data/class2/video_frames/hangxanh
```

| Thao tác | Phím / chuột |
|---|---|
| Chọn loại xe | `1` ô tô, `2` xe máy, `3` xe buýt, `4` xe tải |
| Thêm xe bị sót | Chuột trái vào **giữa** xe |
| Xóa chỗ sai | Chuột phải gần điểm đó, hoặc rê chuột tới gần rồi bấm `x` |
| Đổi loại xe | Chọn loại bằng phím số, rồi **Shift + chuột trái** (hoặc chuột giữa) gần điểm đó; hoặc rê chuột tới gần rồi bấm `c` |
| Hoàn tác | `z` |
| Xong ảnh này, sang ảnh sau | `n` hoặc Space (ảnh được đánh dấu **ĐÃ XEM**) |
| Ảnh trước | `p` |
| Lưu và thoát | `q` |

- Nhãn lưu ở `tam_xe.csv`, danh sách ảnh đã xem ở `tam_xe_da_xem.txt`, tự lưu mỗi khi chuyển ảnh. Mở lại công cụ thì tiếp tục từ ảnh **chưa xem** đầu tiên.
- `prepare_boxes.py` **chỉ dùng ảnh đã xem**. Nhãn sơ bộ chưa sửa không lọt vào dữ liệu; tập `test_` thì bắt buộc như vậy.
- Quy ước chung:
  - chấm vào giữa thân xe;
  - xe bị khuất quá nửa, hoặc quá nhỏ để nhận ra, thì bỏ qua;
  - đánh dấu cả xe đang đỗ, vì từ một khung hình mạng không phân biệt được xe đỗ hay xe chạy;
  - xe máy chở hàng cồng kềnh vẫn tính là xe máy.
- Xe nhỏ hơn khoảng 30 điểm ảnh trong khung 1920×1080 bị coi là quá nhỏ khi chuyển với `--tile 720`, nên không cần thêm hay xóa chấm cho những xe này (chỉ xóa chấm đặt vào chỗ không phải xe).
- Quy ước loại xe (khớp với cách repo ánh xạ nhãn COCO, VisDrone, UVH-26):

  | Loại | Gồm những xe nào |
  |---|---|
  | Ô tô (`1`) | Sedan, hatchback, SUV, xe 7 chỗ, taxi, xe van chở người cỡ nhỏ (dưới 16 chỗ) |
  | Xe buýt (`3`) | Xe buýt, xe khách 16 chỗ trở lên (kể cả loại Ford Transit 16 chỗ), xe đưa đón |
  | Xe tải (`4`) | Xe có **thùng chở hàng**: xe tải mọi cỡ, xe ben, container, xe bồn, xe bán tải (pickup) |

  Mẹo: có thùng chở hàng là xe tải; chở nhiều người là xe buýt; còn lại là ô tô. YOLO hay gọi nhầm SUV, xe 7 chỗ là xe tải: đổi lại thành ô tô bằng phím `c`. Không chắc thì để nguyên.

**Bước 4 – Chuyển sang định dạng của repo:**

```bash
# phần dùng để huấn luyện
python model/prepare_boxes.py --format csv --images ../data/class2/video_frames/hangxanh \
    --csv ../data/class2/video_frames/hangxanh/tam_xe.csv --view top --name vn_hangxanh --point-size 60
# tập test: tên BẮT ĐẦU bằng test_  ->  chỉ dùng để chấm, không bao giờ dùng để huấn luyện
python model/prepare_boxes.py --format csv --images ../data/class2/video_frames/ngaba \
    --csv ../data/class2/video_frames/ngaba/tam_xe.csv --view top --name test_ngaba --point-size 60
```

- `--point-size` là cạnh xe giả định (điểm ảnh của khung đã trích) cho các điểm bấm tay. Điểm do YOLO đánh dấu thì dùng luôn kích thước hộp YOLO. Kích thước chỉ dùng để quyết định xe có quá nhỏ hay không. Đặt gần cỡ một chiếc xe máy trong ảnh.
- Khung 1920×1080 quay từ trên cao: thêm `--tile 720` (giống UVH-26), để xe ở xa không bị thu nhỏ quá mức.

### Làm với 21 video Pexels (mục 7)

```bash
cd ~/projects/lsi-design-contest-2027/class2_vehicle
V=../data/class2/videos_web
F=../data/class2/video_frames
# tập test tạm thời: 3 video của tác giả "Media"
for id in 20617306 18276038 18109497; do
  python model/extract_frames.py $V/$id/*.mp4 --out $F/test_pexels_media --every 3 --prefix pexels$id
done
# phần huấn luyện: 18 video còn lại
for d in $V/*/; do
  id=$(basename $d)
  case $id in 20617306|18276038|18109497) continue;; esac
  python model/extract_frames.py $d*.mp4 --out $F/pexels --every 2 --prefix pexels$id
done
python model/prelabel.py $F/test_pexels_media
python model/prelabel.py $F/pexels
```

- Khoảng 37 khung test và 200 khung huấn luyện. `prelabel.py` chạy trên CPU, mỗi khung vài giây.
- Sửa **tập test trước và sửa kỹ**, vì điểm test quyết định cổng 21/12: `python model/label_points.py $F/test_pexels_media`. Phần huấn luyện chia cho cả nhóm.
- Chuyển: `--name test_pexels_media` cho tập test, `--name pexels_web` cho phần huấn luyện, cả hai thêm `--view top --tile 720`.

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

## 7. Video Pexels đã chọn (08/12/2026)

Claude lọc khoảng 100 video trên Pexels (từ khóa: vietnam traffic, saigon traffic, hanoi traffic, ho chi minh city traffic, vietnam street aerial, motorbike traffic top view), giữ 21 video quay **từ trên cao**, có xe nhìn rõ. Tổng khoảng 8 phút 24 giây. Danh sách đường dẫn tải (bản 1080p) nằm trong [`video_pexels.txt`](video_pexels.txt).

- Giấy phép Pexels: dùng miễn phí, kể cả chỉnh sửa, không bắt buộc ghi nguồn (vẫn nên ghi tên tác giả trong báo cáo).
- Địa điểm lấy theo tiêu đề video. Dòng ghi "chưa rõ địa điểm" thì xem lại trước khi dùng làm tập test.
- Nhiều video cùng một tác giả thường quay cùng một nơi. Khi chia train/test, để mọi video của **một tác giả** ở cùng một phía.
- Đề xuất tập test tạm thời (trước khi có video tự quay): 3 video của tác giả "Media" (dòng 8–10, góc tòa nhà cao nhìn chếch, ban ngày, khoảng 1 phút 50 giây), đặt tên nguồn `test_pexels_media`. Các video còn lại dùng để huấn luyện.

| # | Pexels ID (trang video) | Tác giả | Giây | Góc nhìn | Ghi chú |
|---|---|---|---|---|---|
| 1 | [36135625](https://www.pexels.com/video/busy-city-intersection-with-motorbikes-at-night-36135625/) | J-Steve | 14 | Từ trên cao, nhìn chếch | Nút giao đông xe máy, ban đêm |
| 2 | [36135626](https://www.pexels.com/video/bustling-night-traffic-in-busy-asian-city-36135626/) | J-Steve | 9 | Từ trên cao, nhìn chếch | Cùng địa điểm với dòng trên, ban đêm |
| 3 | [39119259](https://www.pexels.com/video/bustling-urban-traffic-at-busy-intersection-39119259/) | Phát | 11 | Từ trên cao, nhìn chếch | Vòng xoay, ô tô + taxi + xe máy, ban ngày |
| 4 | [39221451](https://www.pexels.com/video/dense-urban-traffic-jam-with-motorbikes-and-cars-39221451/) | Phát | 7 | Từ trên cao, nhìn chếch | Kẹt xe, có xe buýt |
| 5 | [31873137](https://www.pexels.com/video/bustling-street-scene-in-hanoi-vietnam-31873137/) | Nimit | 46 | Từ trên cao, nhìn chếch | Tiêu đề ghi Hà Nội |
| 6 | [32805344](https://www.pexels.com/video/busy-urban-intersection-with-motorbikes-and-pedestrians-32805344/) | pipop | 46 | Từ trên cao, nhìn chếch | Video dọc; chưa rõ địa điểm |
| 7 | [37718390](https://www.pexels.com/video/motorcycle-parade-on-urban-street-from-above-37718390/) | Tay | 11 | Từ trên cao | Video dọc; đoàn xe máy (có thể là diễu hành) |
| 8 | [20617306](https://www.pexels.com/video/a-city-street-with-cars-and-buildings-in-the-background-20617306/) | Media | 56 | Tòa nhà cao, nhìn chếch | Ban ngày |
| 9 | [18276038](https://www.pexels.com/video/a-view-of-a-busy-city-street-with-motorcycles-and-cars-18276038/) | Media | 35 | Tòa nhà cao, nhìn chếch | Ô tô + xe máy, ban ngày |
| 10 | [18109497](https://www.pexels.com/video/a-city-street-with-cars-and-buildings-in-the-background-18109497/) | Media | 18 | Tòa nhà cao, nhìn chếch | Ban ngày |
| 11 | [30609022](https://www.pexels.com/video/aerial-view-of-busy-urban-traffic-intersection-30609022/) | aksinfo7 | 21 | Nhìn thẳng xuống, thấp | Ô tô + xe máy rõ nét |
| 12 | [32598233](https://www.pexels.com/video/bustling-city-street-with-traffic-and-motorbikes-32598233/) | TBD | 17 | Nhìn thẳng xuống, thấp | Video dọc |
| 13 | [34952484](https://www.pexels.com/video/bustling-street-scene-with-vehicles-and-people-34952484/) | Saulo | 40 | Nhìn thẳng xuống, thấp | Video dọc; có xe ba bánh, có thể không ở Việt Nam |
| 14 | [31934337](https://www.pexels.com/video/bustling-night-traffic-in-vibrant-city-street-31934337/) | Tường | 21 | Từ trên cao, nhìn chếch | Ban đêm |
| 15 | [31877640](https://www.pexels.com/video/aerial-view-of-motorbikes-on-scenic-bridge-31877640/) | Hữu | 17 | Drone, thấp | Video dọc; xe máy trên cầu |
| 16 | [32971512](https://www.pexels.com/video/aerial-view-of-busy-traffic-in-ho-chi-minh-city-32971512/) | Duy | 40 | Drone | Tiêu đề ghi TP.HCM; có xe buýt |
| 17 | [32971513](https://www.pexels.com/video/aerial-view-of-busy-highway-in-vietnam-32971513/) | Duy | 23 | Drone | Đường cao tốc, có xe tải |
| 18 | [32971514](https://www.pexels.com/video/aerial-view-of-busy-traffic-in-vietnam-32971514/) | Duy | 26 | Drone | Hàng xe buýt, xe tải |
| 19 | [30317171](https://www.pexels.com/video/aerial-view-of-ba-r-a-city-traffic-circle-30317171/) | Toàn | 19 | Drone, nhìn thẳng xuống | Vòng xoay Bà Rịa |
| 20 | [35527312](https://www.pexels.com/video/aerial-view-of-saigon-intersection-35527312/) | Duy | 12 | Drone | Nút giao ở Sài Gòn |
| 21 | [32999014](https://www.pexels.com/video/aerial-view-of-bustling-urban-intersection-32999014/) | Duy | 15 | Drone | Nút giao |

Tải cả danh sách (trong Ubuntu, khoảng 1 GB; mỗi video vào một thư mục con theo Pexels ID):

```bash
cd ~/projects/lsi-design-contest-2027
wget -c -x -nH --cut-dirs=1 --user-agent="Mozilla/5.0" -i class2_vehicle/docs/video_pexels.txt -P data/class2/videos_web
```

Nếu `wget` báo lỗi 403, mở trang video, bấm **Free download**, chọn bản 1920×1080, rồi chép file vào `data/class2/videos_web/<Pexels ID>/`.

## 8. Bảng nguồn video đã dùng (nhóm cập nhật)

| Tên file | Nguồn (đường dẫn hoặc "tự quay") | Giấy phép | Địa điểm | Dùng cho (train / test / demo) |
|---|---|---|---|---|
| | | | | |
