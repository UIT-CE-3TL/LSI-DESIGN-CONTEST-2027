# Class 2 – Thiết bị đọc tiền Việt Nam cho người khiếm thị trên ZERO7

Đề tài mới (đề xuất 10/12/2026) cho **Class 2 (ZERO7, Level 3)** của LSI Design Contest 2027:

- Một camera nhỏ gắn trên áo nhìn về phía trước. Người khiếm thị **giơ một tờ tiền** trước camera, thiết bị **đọc to mệnh giá** bằng tiếng Việt ("hai mươi nghìn đồng").
- **Trải nhiều tờ** trước camera, thiết bị đọc từng loại và tổng ("hai tờ năm mươi nghìn, một tờ mười nghìn, tổng một trăm mười nghìn đồng").
- Mạng CNN nhỏ chạy trên FPGA XC7S25. Raspberry Pi 5 lo camera, cắt ảnh, bỏ phiếu nhiều khung và phát âm thanh ghi sẵn.
- **An toàn trước hết:** đọc sai nguy hiểm hơn không đọc. Không chắc thì nói "chưa rõ, đưa lại gần".

> **Đọc đầu tiên: [`documentation/00_HUONG_DAN_TOAN_BO.md`](documentation/00_HUONG_DAN_TOAN_BO.md)**: toàn bộ dự án từ A đến Z trong một file (bài toán, dữ liệu, mô hình, lượng tử hóa, an toàn, RTL, Vivado, Pi, cách chạy lại, kết quả, hạn chế), có sơ đồ, bảng, hình.
>
> **Ghi chú 23/12/2026:** thư mục `class2_vehicle/` (hướng đếm xe) đã gỡ khỏi `main`. Các tài liệu viết trước ngày này còn nhắc `class2_vehicle/` hay mạng `F8` chỉ để ghi nguồn gốc ý tưởng; mọi code cần dùng đều nằm trong `class2_money/`.
>
> **Trạng thái (21/12/2026):** mô hình chốt `M16_64c_ck5_s2_w4f8` (INT4/INT8); RTL khớp golden từng bit 20/20 ảnh (cả qua SPI); Vivado route đạt timing 20 MHz (3.951 LUT, 33/45 RAMB36, 72/80 DSP); đã có bitstream, **chưa nạp board**. Đoạn dưới đây là giới thiệu viết ngày 10/12 (mạng `M8` lúc đó là đề xuất; mạng chốt là `M16`).

## Hai chế độ

| Chế độ | Người dùng làm gì | Thiết bị làm gì | Mạng trên FPGA |
|---|---|---|---|
| **1 (chính, làm trước)** | Giơ một tờ trước camera | Đọc mệnh giá một lần, rồi im lặng | Bộ phân loại `M8`: ảnh màu 64×64 → 9 mệnh giá + lớp "nền" |
| 2 (làm sau) | Trải các tờ ra, mỗi tờ lộ ít nhất khoảng nửa | Đọc từng loại và tổng, chỉ khi mọi tờ đều chắc | Bộ tìm tờ `L8` (lưới 12×12) + chính bộ phân loại `M8` cho từng tờ |

Hai mạng dùng **chung một lõi tính tích chập** trên FPGA, chỉ khác bảng trọng số. Chi tiết: [`docs/thiet_ke/model_spec.md`](docs/thiet_ke/model_spec.md), [`docs/thiet_ke/PHAN_CUNG.md`](docs/thiet_ke/PHAN_CUNG.md).

## Tài liệu

| Tài liệu | Đọc khi |
|---|---|
| [`documentation/README.md`](documentation/README.md) | **Tài liệu học** kiểu `class1_level2/documentation/`: 11 chương, code làm gì, chạy từ A đến Z |
| [`docs/thiet_ke/TONG_QUAN.md`](docs/thiet_ke/TONG_QUAN.md) | **Đọc đầu tiên.** Bài toán, kịch bản, ý nghĩa, hệ thống, an toàn, câu hỏi giám khảo dự kiến, các điểm nhóm cần chốt |
| [`docs/thiet_ke/DU_LIEU.md`](docs/thiet_ke/DU_LIEU.md) | Lớp nào, quay video thế nào, đặt tên file, chia train/val/test theo tờ và buổi quay, ảnh ghép cho chế độ 2 |
| [`docs/thiet_ke/model_spec.md`](docs/thiet_ke/model_spec.md) | Đặc tả mô hình: kiến trúc, số tham số, số MAC, so sánh các phương án cho chế độ 2, lượng tử hóa INT8/INT4 |
| [`docs/thiet_ke/PHAN_CUNG.md`](docs/thiet_ke/PHAN_CUNG.md) | Kiến trúc mạch trên FPGA, giao thức SPI, ngân sách tốc độ và diện tích, thí nghiệm INT4 |
| [`docs/thiet_ke/HUAN_LUYEN_DANH_GIA.md`](docs/thiet_ke/HUAN_LUYEN_DANH_GIA.md) | Cách huấn luyện (float, QAT INT8/INT4), cách chấm: độ chính xác, tỉ lệ đọc sai, bỏ phiếu nhiều khung |
| [`docs/thiet_ke/CAU_TRUC_CODE.md`](docs/thiet_ke/CAU_TRUC_CODE.md) | Code: mỗi file làm gì, lệnh chạy mẫu |
| [`docs/huong_dan/HUONG_DAN_MAY_BAN.md`](docs/huong_dan/HUONG_DAN_MAY_BAN.md) | Từng bước trên laptop (WSL), Windows (Vivado) và Raspberry Pi |
| [`docs/thiet_ke/DEMO.md`](docs/thiet_ke/DEMO.md) | Kịch bản demo, bố trí, phương án dự phòng, dàn ý 10 slide |
| [`docs/quan_ly/VIEC_CUA_BAN.md`](docs/quan_ly/VIEC_CUA_BAN.md) | **Checklist việc nhóm làm bằng tay**, chia mục nhỏ; Claude gửi từng mục trong chat |
| [`docs/quan_ly/PLAN.md`](docs/quan_ly/PLAN.md) | Kế hoạch theo tuần tới 31/01/2027 (chế độ 1 trước, chế độ 2 sau), cổng quyết định |
| [`docs/quan_ly/NHAT_KY.md`](docs/quan_ly/NHAT_KY.md) | Nhật ký quyết định và kết quả theo ngày |

## Thư mục

| Đường dẫn | Nội dung |
|---|---|
| `documentation/` | Tài liệu học; **`00_HUONG_DAN_TOAN_BO.md` đọc đầu tiên** |
| `docs/thiet_ke/` | Thiết kế: tổng quan, dữ liệu, đặc tả mô hình, phần cứng, huấn luyện và đánh giá, cấu trúc code, demo |
| `docs/huong_dan/` | Làm từng bước: trên máy (WSL, Vivado, Pi), quay video, lộ trình báo cáo |
| `docs/quan_ly/` | Kế hoạch, nhật ký theo ngày, checklist việc nhóm làm tay |
| `docs/ket_qua/` | Bảng tự sinh bởi script (không sửa tay) |
| `model/` | Python, chia thư mục theo việc: `chung/`, `du_lieu/`, `huan_luyen/`, `luong_tu/`, `danh_gia/`, `ve_hinh/`, `che_do_2/` (xem [`model/README.md`](model/README.md)) |
| `model/exports/` | Tham số số nguyên, `.mem`, ngưỡng; chỉ commit mô hình chốt `export_M16_64c_ck5_s2_w4f8/` |
| `model/ket_qua/` | Kết quả máy đọc (`.json`, log) của các vòng thí nghiệm |
| `figures/` | Hình: `so_do/` (sơ đồ, biểu đồ tổng hợp), `huan_luyen/` (đường học), `rui_ro/` (risk–coverage), `nham_lan/` (ma trận nhầm lẫn) |
| `pi/` | Chương trình Raspberry Pi: máy trạng thái Tắt/Chờ/Đọc, bỏ phiếu, âm thanh, SPI |
| `rtl/`, `tb/` | Verilog (`money_top`, `money_core`, …) và testbench (`bash tb/chay_tb.sh`) |
| `reports/` | Báo cáo Vivado chính thức (sau route) |

Dữ liệu nằm ở `data/class2_money/` của gốc repo (**không commit**: video, ảnh, checkpoint, file âm thanh nhóm tự ghi; riêng giọng AI ở `pi/giong_doc/` có commit). Lệnh của đề tài này chạy trong thư mục `class2_money/`.
