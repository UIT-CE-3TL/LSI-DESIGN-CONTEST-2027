# Biểu đồ – đọc tiền Việt Nam

> File này **tự sinh** bởi `python model/ve_bieu_do.py` – không sửa tay. Số liệu gốc ở `../model/results.md`, `so_sanh_kien_truc.md`, `chung_ket.md`.

## Độ đúng test khác nguồn của 12 kiến trúc

![Độ đúng test khác nguồn của 12 kiến trúc](../model/figures/bd_kien_truc.png)

Mỗi thanh là một kiến trúc (20 epoch, cùng seed, cùng tăng cường). Số MAC trong ngoặc. Hai màu là hai phiên bản dữ liệu (D1, D2): so cùng màu để xếp hạng kiến trúc; so hai màu của cùng kiến trúc để thấy tác dụng của dữ liệu.

## Độ đúng từng mệnh giá trên test (dữ liệu D2)

![Độ đúng từng mệnh giá trên test (dữ liệu D2)](../model/figures/bd_tung_lop.png)

Hàng = kiến trúc (xếp theo độ đúng test chung), cột = lớp. Ô nhạt = lớp khó. Ở 12/12, 5.000 và 10.000 khó nhất với mọi kiến trúc: dữ liệu tự quay phải có nhiều tờ hai loại này.

## Vòng chung kết: ba bản số nguyên của mỗi mạng (dữ liệu D2)

![Vòng chung kết: ba bản số nguyên của mỗi mạng (dữ liệu D2)](../model/figures/bd_chung_ket.png)

Mọi số là golden số nguyên (= kết quả FPGA). Trái: đúng trên test khác nguồn. Phải: rủi ro một lần nhìn ở ngưỡng chọn trên val. Hai hình riêng, không dùng chung trục.

## Số khung theo lớp và tập (dữ liệu D1)

![Số khung theo lớp và tập (dữ liệu D1)](../model/figures/bd_du_lieu.png)

Nguồn: pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102. Tập test là nguồn khác hẳn (không chung người, camera, phòng với train).

## Diện tích một làn mac9: int8 so với int4

![Diện tích một làn mac9: int8 so với int4](../model/figures/bd_rtl_mac9.png)

yosys synth_xilinx (7-series), 12/12/2026; số chính thức chờ Vivado. Khi không dùng DSP, int4 tốn ít hơn int8 khoảng 44%. Xanh dương = int8, cam = int4.
