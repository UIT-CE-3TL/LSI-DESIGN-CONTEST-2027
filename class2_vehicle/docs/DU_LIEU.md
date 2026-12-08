# Dữ liệu cho Class 2

Mọi dữ liệu nằm ở `data/class2/` của gốc repo. Thư mục `data/` đã có trong `.gitignore`. **Không đưa dataset lên GitHub**, vì repo công khai và giấy phép của nhiều bộ dữ liệu không cho phân phối lại.

## 1. Các nguồn dự kiến

**Nguyên tắc chọn dữ liệu:** ảnh càng giống **cảnh demo** (camera cố định nhìn chếch xuống đường phố Việt Nam, nhiều xe máy) thì càng có giá trị. Không bắt buộc dữ liệu huấn luyện là ảnh Việt Nam, nhưng tập test dùng cho cổng 21/12 nên là video Việt Nam. Giải thích và cách thu video: [`VIDEO_VA_GAN_NHAN.md`](VIDEO_VA_GAN_NHAN.md).

| Nguồn | Góc camera | Lớp có sẵn | Cách lấy | Script |
|---|---|---|---|---|
| COCO 2017 | Chủ yếu ngang tầm mắt | car, motorcycle, bus, truck | Tải file nhãn (~240 MB); script tự tải đúng những ảnh có xe | `prepare_coco.py` |
| VisDrone2019-DET | **Trên cao** (drone), Trung Quốc | car, van, truck, bus, motor (+ người, xe đạp, xe ba bánh: bỏ) | Tải thẳng, không cần đăng ký: val 82 MB, train 1,55 GB | `prepare_boxes.py --format visdrone --tile 320` |
| **Bộ CCTV Đà Nẵng** (2026), doi:10.32604/cmc.2026.078756 | Camera CCTV cố định ở các nút giao, cao 6–10 m, nhìn chếch 30–45°; 23.364 ảnh | pedestrian, bicycle, motorcycle, car, bus, truck, traffic light | Theo bài báo: cấp cho nghiên cứu phi thương mại **khi gửi yêu cầu** tới tác giả liên hệ (thvu@ute.udn.vn). Email mẫu trong `EMAIL_MAU.md` | `prepare_boxes.py` (định dạng nhãn xem khi nhận) |
| **UVH-26** (Ấn Độ, 2025) | Camera Safe-City cố định ở Bengaluru, ảnh 1920×1080; nhiều xe hai bánh | 14 lớp: Hatchback, Sedan, SUV, MUV, Van → ô tô; Two-wheeler → xe máy; Bus, Mini-bus, Tempo-traveller → xe buýt; Truck, LCV → xe tải; Three-wheeler, Bicycle, Others: bỏ | **Công khai**, CC BY 4.0, Hugging Face `iisc-aim/UVH-26`, nhãn COCO JSON. Phần val: 5.297 ảnh, khoảng 18 GB; phần train lớn hơn nhiều | `prepare_boxes.py --format coco --tile 720 --every 2 --group-by image` |
| BMD-45 (Ấn Độ, 2026) | Camera Safe-City cố định, nhìn chếch, mật độ cao | Cùng 14 lớp như UVH-26 | Công khai, CC BY 4.0, Hugging Face `iisc-aim/BMD-45`, nhãn COCO JSON; tổng 153 GB, quá nặng cho laptop, để sau | Như UVH-26 |
| **Video tự quay / video trên mạng có giấy phép** | Từ cầu vượt, tầng cao (giống cảnh demo) | Tự gán nhãn tâm xe | `extract_frames.py` trích khung, `label_points.py` gán nhãn | `prepare_boxes.py --format csv`; tập test đặt tên `test_...` |
| Dhaka-AI (Bangladesh) | Camera giám sát đường phố, nhiều xe máy | 21 lớp, gồm car, bus, motorbike, truck, pickup, scooter... (xe ba bánh, xích lô: bỏ) | 3.953 ảnh, giấy phép CC0, khoảng 2 GB; chưa kiểm tra định dạng nhãn khi tải về | `prepare_boxes.py` (VOC hoặc COCO; tên lớp scooter, minivan... đã có trong `CLASS_MAP`) |
| MIO-TCD localization (Canada, Mỹ) | Camera giao thông | car, bus, truck các loại, motorcycle (ít) | 137.743 khung; nhãn dạng CSV riêng, cần viết thêm hàm đọc | Chưa hỗ trợ |
| Dữ liệu giả | Cả hai | 4 lớp | Sinh bằng code | `make_synthetic.py` |

Các số liệu của từng bộ (số ảnh, số đối tượng, danh sách lớp) lấy từ trang giới thiệu hoặc bài báo của bộ đó. Nhóm cần kiểm tra lại khi tải về, trước khi đưa vào báo cáo.

### 1.1. Vì sao chọn các nguồn trên (cập nhật 08/12/2026)

- **Camera cố định đặt cao, nhiều xe hai bánh** là kiểu ảnh giống cảnh demo nhất mà COCO (ngang tầm mắt) và VisDrone (drone, rất cao) đều thiếu. UVH-26 lấp đúng chỗ này và tải được ngay. Hạn chế: đường phố Ấn Độ có xe ba bánh, cảnh không giống hẳn Việt Nam; vì vậy tập test vẫn phải là video Việt Nam.
- **Bộ Đà Nẵng** giống cảnh demo nhất (Việt Nam, camera 6–10 m, nhìn chếch 30–45°). Gửi email xin; nếu không được thì UVH-26 thay thế.
- **Bỏ UIT-VinaDeveS22 và UIT-Drone21.** Mọi link tải trên trang UIT-Together trỏ vào kho GitHub `nguyenvd-uit/uit-together-dataset`, nay báo 404 (kiểm tra 08/12/2026); trang cập nhật lần cuối 19/09/2024. UIT-VinaDeveS22 cũng nhỏ (1.364 ảnh).
- Các bộ "Vietnam vehicle" trên Roboflow Universe nhỏ (vài trăm đến khoảng 1.600 ảnh) và không ghi góc camera: không ưu tiên.

### UVH-26: chọn ô cắt `--tile 720`

Ảnh 1920×1080, xe ở xa chỉ vài chục điểm ảnh. `--tile 720` cắt lưới 3×2 ô vuông (chồng nhau một phần) rồi thu về 128, nên xe xa vẫn đủ lớn. Đọc dòng thống kê cuối lệnh: nếu "xe quá nhỏ" trên 20% thì thử `--tile 540`. Ảnh không có mã camera, nên chia train/val/test theo **từng ảnh** (`--group-by image`): các ảnh của cùng một camera có thể rơi vào cả train lẫn test, nên F1 test trên UVH-26 hơi lạc quan. Không sao, vì cổng 21/12 chấm trên video Việt Nam.

### Ảnh chụp rất cao: cắt ô nhỏ trước khi thu nhỏ (`--tile`)

Ảnh drone của VisDrone rộng 1.360–2.000 điểm ảnh, mỗi ô tô chỉ vài chục điểm ảnh. Nếu thu cả khung về 128 thì hầu hết xe nhỏ hơn 4 điểm ảnh và bị bỏ qua. `--tile N` cắt ảnh thành lưới ô vuông cạnh N điểm ảnh gốc rồi mới thu nhỏ, giống việc Pi cắt vùng quan sát trước khi gửi ảnh. Thử trên VisDrone val (548 ảnh), số liệu ở ảnh vào 96:

| `--tile` | Số ô vuông | Xe quá nhỏ, bị bỏ qua | Xe trùng ô |
|---|---|---|---|
| 640 | 2.804 | 33,1% | 14,5% |
| 400 | 4.275 | 19,9% | 10,1% |
| 320 | 7.302 | 10,5% | 7,4% |

Đề xuất `--tile 320`. Với bộ train (6.471 ảnh), mỗi ảnh ra khoảng 13 ô vuông, nên thêm `--every 4` (lấy 1 trong 4 ảnh, rải đều các video) để file `.npz` và RAM khi huấn luyện vừa laptop.

VisDrone gom nhóm theo mã video (phần tên file trước dấu `_` đầu tiên), nên các khung của cùng một video không rơi vào cả train lẫn test.

## 2. Ánh xạ lớp

Mọi script dùng chung bảng `CLASS_MAP` trong `model/config.py`. So khớp không phân biệt hoa thường, và dấu `_`, `-` được coi như dấu cách.

| Lớp của mình | Tên nguồn được nhận |
|---|---|
| ô tô (`car`) | car, van, suv, taxi, minivan; hatchback, sedan, muv (UVH-26) |
| xe máy (`motorbike`) | motorcycle, motorbike, moto, scooter; two-wheeler (UVH-26) |
| xe buýt (`bus`) | bus, minibus; mini-bus, tempo-traveller (UVH-26) |
| xe tải (`truck`) | truck, container, fire truck, pickup; lcv (UVH-26) |
| (bỏ) | mọi tên khác, ví dụ bicycle, person, three-wheeler |

Thêm ánh xạ khi chạy: `--map "tricycle=truck,sedan=car"`.

## 3. Định dạng trung gian

Mọi nguồn được chuyển về cùng một định dạng `.npz` (chi tiết trong docstring của `model/labels.py`):

- Mỗi ảnh gốc được cắt thành các ô vuông phủ hết chiều dài. Ví dụ khung 16:9 cho ra 2 ô vuông chồng nhau một phần.
- Mỗi ô vuông được thu về 128×128. Xe thuộc về ô vuông chứa tâm của nó.
- Mỗi xe lưu tâm, kích thước hộp và lớp.
- Mỗi ảnh lưu góc camera và **nhóm**. Nhóm dùng để chia train/val/test: cùng video hoặc cùng camera thì cùng nhóm. Nhờ vậy các khung gần giống nhau không rơi vào cả train lẫn test.

Cách gom nhóm mặc định của `prepare_boxes.py`: lấy tên file và bỏ số khung ở cuối (`cam03_000123.jpg` → `cam03`). Nếu bộ dữ liệu đặt mỗi video trong một thư mục thì dùng `--group-by folder`.

## 4. Tự gán nhãn ảnh tự chụp

Hướng dẫn đầy đủ (cảnh demo, nguồn video, cách quay, chia train/test/demo): [`VIDEO_VA_GAN_NHAN.md`](VIDEO_VA_GAN_NHAN.md). Tóm tắt:

1. Trích khung, không cần ffmpeg: `python model/extract_frames.py <video> --out ../data/class2/video_frames/<tên> --every 2`.
2. Gán nhãn **tâm xe** (một cú bấm mỗi xe) bằng `python model/label_points.py ../data/class2/video_frames/<tên>`. Kết quả là `tam_xe.csv` (cột `image,x,y,class`).
   - Cũng dùng được CVAT hoặc Label Studio, xuất ra CSV cùng định dạng, hoặc YOLO / COCO nếu vẽ hộp bao.
3. Chuyển dữ liệu:

   ```bash
   python model/prepare_boxes.py --format csv --images ../data/class2/video_frames/<tên> \
       --csv ../data/class2/video_frames/<tên>/tam_xe.csv --view top --name vn_<tên> --point-size 60
   ```

   - `--point-size` là cạnh xe giả định (điểm ảnh của khung đã trích), chỉ dùng để quyết định xe có "quá nhỏ" hay không.
   - Tập test giống cảnh demo đặt tên **bắt đầu bằng `test_`** (ví dụ `--name test_ngaba`): `data.py` luôn đưa toàn bộ nguồn này vào tập test, không bao giờ dùng để huấn luyện.

## 5. Giấy phép (cần kiểm tra trước khi dùng trong báo cáo)

- COCO: nhãn theo CC BY 4.0; ảnh thuộc điều khoản Flickr của từng ảnh.
- VisDrone: xem điều khoản sử dụng trên trang GitHub của VisDrone (github.com/VisDrone/VisDrone-Dataset) trước khi đưa vào báo cáo.
- UVH-26, BMD-45: CC BY 4.0, ghi nguồn khi dùng trong báo cáo.
- Bộ Đà Nẵng: theo điều khoản của tác giả (nghiên cứu phi thương mại). Hỏi rõ phạm vi sử dụng khi xin dữ liệu.
- Video demo: nên dùng video nhóm tự quay để tránh vấn đề bản quyền khi trình chiếu.
