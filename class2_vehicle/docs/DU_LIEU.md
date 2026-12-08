# Dữ liệu cho Class 2

Mọi dữ liệu nằm ở `data/class2/` của gốc repo. Thư mục `data/` đã có trong `.gitignore`. **Không đưa dataset lên GitHub**, vì repo công khai và giấy phép của nhiều bộ dữ liệu không cho phân phối lại.

## 1. Các nguồn dự kiến

| Nguồn | Góc camera | Lớp có sẵn | Cách lấy | Script |
|---|---|---|---|---|
| COCO 2017 | Chủ yếu ngang tầm mắt | car, motorcycle, bus, truck | Tải file nhãn (~240 MB); script tự tải đúng những ảnh có xe | `prepare_coco.py` |
| VisDrone2019-DET | **Trên cao** (drone), Trung Quốc | car, van, truck, bus, motor (+ người, xe đạp, xe ba bánh: bỏ) | Tải thẳng, không cần đăng ký: val 82 MB, train 1,55 GB | `prepare_boxes.py --format visdrone --tile 320` |
| UIT-VinaDeveS22 | Camera giao thông Việt Nam | motorcycle, car, van, truck, bus, fire truck, container, bicycle | Xin quyền truy cập qua tác giả liên hệ của bài báo (Khang Nguyen, UIT) | `prepare_boxes.py` |
| Bộ CCTV Đà Nẵng (2026), doi:10.32604/cmc.2026.078756 | Camera giao thông Việt Nam | Xem bài báo | Chưa kiểm tra cách tải | `prepare_boxes.py` |
| Ảnh nhóm tự chụp | Từ cầu vượt, tầng cao | Tự gán nhãn | Chụp hoặc quay video rồi trích khung | `prepare_boxes.py --format csv/yolo` |
| Dữ liệu giả | Cả hai | 4 lớp | Sinh bằng code | `make_synthetic.py` |

Các số liệu của từng bộ (số ảnh, số đối tượng, danh sách lớp) lấy từ trang giới thiệu hoặc bài báo của bộ đó. Nhóm cần kiểm tra lại khi tải về, trước khi đưa vào báo cáo.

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
| ô tô (`car`) | car, van, suv, taxi |
| xe máy (`motorbike`) | motorcycle, motorbike, moto |
| xe buýt (`bus`) | bus, minibus |
| xe tải (`truck`) | truck, container, fire truck, pickup |
| (bỏ) | mọi tên khác, ví dụ bicycle, person |

Thêm ánh xạ khi chạy: `--map "tricycle=truck,sedan=car"`.

## 3. Định dạng trung gian

Mọi nguồn được chuyển về cùng một định dạng `.npz` (chi tiết trong docstring của `model/labels.py`):

- Mỗi ảnh gốc được cắt thành các ô vuông phủ hết chiều dài. Ví dụ khung 16:9 cho ra 2 ô vuông chồng nhau một phần.
- Mỗi ô vuông được thu về 128×128. Xe thuộc về ô vuông chứa tâm của nó.
- Mỗi xe lưu tâm, kích thước hộp và lớp.
- Mỗi ảnh lưu góc camera và **nhóm**. Nhóm dùng để chia train/val/test: cùng video hoặc cùng camera thì cùng nhóm. Nhờ vậy các khung gần giống nhau không rơi vào cả train lẫn test.

Cách gom nhóm mặc định của `prepare_boxes.py`: lấy tên file và bỏ số khung ở cuối (`cam03_000123.jpg` → `cam03`). Nếu bộ dữ liệu đặt mỗi video trong một thư mục thì dùng `--group-by folder`.

## 4. Tự gán nhãn ảnh tự chụp

Chỉ cần đánh dấu **tâm xe** (một điểm mỗi xe), nhanh hơn nhiều so với vẽ hộp bao.

1. Quay video từ trên cao: cầu vượt, tầng 3 trở lên, hướng xuống đường. Quay nhiều chỗ khác nhau và vào nhiều giờ khác nhau.
2. Trích khung, mỗi giây một khung là đủ (khung liên tiếp gần giống nhau, lấy nhiều cũng không có thêm thông tin):

   ```bash
   ffmpeg -i cau_vuot_01.mp4 -vf fps=1 anh_tu_chup/cau01_%04d.jpg
   ```

3. Gán nhãn bằng một công cụ có kiểu nhãn điểm (ví dụ CVAT hoặc Label Studio), rồi xuất ra:
   - một file CSV có cột `image,x,y,class` (tên lớp `car`, `motorbike`, `bus`, `truck`), dùng `--format csv`;
   - hoặc YOLO / COCO nếu vẽ hộp bao, dùng `--format yolo` hoặc `--format coco`.
4. Chuyển dữ liệu:

   ```bash
   python model/prepare_boxes.py --format csv --images ~/anh_tu_chup --csv ~/anh_tu_chup/tam_xe.csv \
       --view top --name tu_chup --point-size 40
   ```

   `--point-size` là cạnh xe giả định (điểm ảnh của ảnh gốc) khi nhãn chỉ có điểm. Giá trị này chỉ dùng để quyết định xe có "quá nhỏ" hay không. Đặt gần cỡ một chiếc xe máy trong ảnh của bạn.

## 5. Giấy phép (cần kiểm tra trước khi dùng trong báo cáo)

- COCO: nhãn theo CC BY 4.0; ảnh thuộc điều khoản Flickr của từng ảnh.
- VisDrone: xem điều khoản sử dụng trên trang GitHub của VisDrone (github.com/VisDrone/VisDrone-Dataset) trước khi đưa vào báo cáo.
- UIT-VinaDeveS22 và bộ Đà Nẵng: theo điều khoản của tác giả. Hỏi rõ phạm vi sử dụng khi xin dữ liệu.
- Video demo: nên dùng video nhóm tự quay để tránh vấn đề bản quyền khi trình chiếu.
