"""Giao thức SPI giữa Raspberry Pi 5 (master) và FPGA trên ZERO7 (slave) cho đề tài đọc tiền – BẢN ĐỀ XUẤT.

Dựa trên class2_vehicle/pi/spi_link.py; chi tiết và lý do ở docs/PHAN_CUNG.md mục 3. RTL spi_slave sẽ viết theo
đúng giao thức này; đổi giao thức thì sửa cả hai bên.

Chân (SPI0 của Pi, theo bảng chân ZERO7): MOSI GPIO10 -> A6, MISO GPIO9 -> A7, SCLK GPIO11 -> A8, CE0 GPIO8 -> D9.
Chế độ SPI 0, bit cao gửi trước, mỗi lệnh là MỘT giao dịch (CE0 kéo xuống suốt giao dịch).

    Lệnh          Pi gửi                                       FPGA trả (trên MISO, cùng lúc)
    0x10 RUN_M8   0x10, rồi S*S*3 byte ảnh màu theo hàng,      (bỏ qua)
                  mỗi điểm R, G, B; FPGA tính khi nhận đủ
    0x02 STATUS   0x02, 0x00                                   byte thứ 2: bit0 = 1 nếu đã tính xong
    0x03 RESULT   0x03, 0x00, rồi 9 byte 0x00                  từ byte thứ 3: 1 byte lớp, 4 byte margin (int32),
                                                               4 byte số chu kỳ clock (big-endian)
    0x04 LOGITS   0x04, 0x00, rồi 40 byte 0x00                 10 logit int32 big-endian (gỡ lỗi)

Driver spidev mặc định chỉ cho một giao dịch tối đa 4096 byte; ảnh 64x64 màu là 12.288 byte, nên phải thêm
"spidev.bufsiz=65536" vào cuối dòng trong /boot/firmware/cmdline.txt rồi khởi động lại (cần kiểm tra trên board).
"""

import time

import numpy as np

CMD_RUN_M8, CMD_STATUS, CMD_RESULT, CMD_LOGITS = 0x10, 0x02, 0x03, 0x04


def pack_frame(img):
    """Ảnh uint8 (S, S, 3) hoặc (S, S) -> bytes của lệnh RUN_M8 (theo hàng, mỗi điểm R, G, B)."""
    return bytes([CMD_RUN_M8]) + np.ascontiguousarray(img, dtype=np.uint8).tobytes()


def parse_result(raw):
    """Bytes trả về của lệnh RESULT -> (lớp, margin int, số chu kỳ)."""
    body = bytes(raw[2:])
    return body[0], int.from_bytes(body[1:5], "big", signed=True), int.from_bytes(body[5:9], "big")


class SpiLink:
    """Gửi ảnh và đọc (lớp, margin) qua /dev/spidev0.0."""

    def __init__(self, speed_hz=4_000_000, bus=0, device=0, timeout_s=0.5):
        # 4 MHz: spi_slave lấy mẫu SCLK bằng clk 20 MHz (cần clk ≥ 4 × SCLK); ảnh 12.289 byte mất khoảng 25 ms
        import spidev                                   # chỉ có trên Pi: sudo apt install python3-spidev
        self.spi = spidev.SpiDev()
        self.spi.open(bus, device)
        self.spi.mode = 0
        self.spi.max_speed_hz = speed_hz
        self.timeout_s = timeout_s

    def infer(self, img):
        """Gửi một ảnh, chờ FPGA tính xong. Trả về (lớp, margin số nguyên, số chu kỳ FPGA)."""
        self.spi.writebytes2(pack_frame(img))
        t0 = time.perf_counter()
        while not (self.spi.xfer2([CMD_STATUS, 0])[1] & 1):
            if time.perf_counter() - t0 > self.timeout_s:
                raise TimeoutError("FPGA không báo xong – kiểm tra bitstream, dây nối và jumper JP9/JP11")
        return parse_result(self.spi.xfer2([CMD_RESULT, 0] + [0] * 9))

    def close(self):
        self.spi.close()
