"""Giao thức SPI giữa Raspberry Pi 5 (master) và FPGA trên ZERO7 (slave) – BẢN ĐỀ XUẤT.

RTL spi_slave sẽ được viết theo đúng giao thức này; nếu đổi giao thức thì sửa cả hai bên.

Chân (SPI0 của Pi, theo bảng chân ZERO7): MOSI GPIO10 -> A6, MISO GPIO9 -> A7, SCLK GPIO11 -> A8, CE0 GPIO8 -> D9.
Chế độ SPI 0 (CPOL=0, CPHA=0), bit cao gửi trước. Mỗi lệnh là MỘT giao dịch (CE0 kéo xuống suốt giao dịch).

    Lệnh        Pi gửi                                   FPGA trả (trên MISO, cùng lúc)
    0x01 FRAME  0x01, rồi S*S byte ảnh xám theo hàng     (bỏ qua)
                (hàng 0 cột 0 trước); FPGA bắt đầu tính khi nhận đủ byte cuối
    0x02 STATUS 0x02, 0x00                               byte thứ 2: bit0 = 1 nếu đã tính xong khung
    0x03 RESULT 0x03, 0x00, rồi G*G + 4 byte 0x00         từ byte thứ 3: G*G mã lớp (0..4) theo hàng,
                                                         rồi 4 byte số chu kỳ clock đã tính (big-endian)

Lưu ý: driver spidev mặc định chỉ cho một giao dịch tối đa 4096 byte. Ảnh 96x96 là 9.216 byte, nên phải
tăng giới hạn: thêm "spidev.bufsiz=65536" vào cuối dòng trong /boot/firmware/cmdline.txt rồi khởi động lại
(xem docs/HUONG_DAN_MAY_BAN.md). Cần kiểm tra lại trên board thật.
"""

import time

import numpy as np

CMD_FRAME, CMD_STATUS, CMD_RESULT = 0x01, 0x02, 0x03


def pack_frame(img_gray):
    """Ảnh xám uint8 (S, S) -> bytes của lệnh FRAME."""
    return bytes([CMD_FRAME]) + np.ascontiguousarray(img_gray, dtype=np.uint8).tobytes()


def parse_result(raw, grid):
    """Bytes trả về của lệnh RESULT -> (lưới mã lớp (G, G), số chu kỳ)."""
    body = bytes(raw[2:])
    cmap = np.frombuffer(body[:grid * grid], dtype=np.uint8).reshape(grid, grid).astype(np.int64)
    cycles = int.from_bytes(body[grid * grid:grid * grid + 4], "big")
    return cmap, cycles


class SpiLink:
    """Gửi ảnh và đọc kết quả qua /dev/spidev0.0."""

    def __init__(self, grid, speed_hz=5_000_000, bus=0, device=0, timeout_s=0.5):
        import spidev                                   # chỉ có trên Pi: sudo apt install python3-spidev
        self.spi = spidev.SpiDev()
        self.spi.open(bus, device)
        self.spi.mode = 0
        self.spi.max_speed_hz = speed_hz
        self.grid, self.timeout_s = grid, timeout_s

    def infer(self, img_gray):
        """Gửi một khung, chờ FPGA tính xong, đọc lưới mã lớp. Trả về (lưới, số chu kỳ FPGA)."""
        self.spi.writebytes2(pack_frame(img_gray))
        t0 = time.perf_counter()
        while not (self.spi.xfer2([CMD_STATUS, 0])[1] & 1):
            if time.perf_counter() - t0 > self.timeout_s:
                raise TimeoutError("FPGA không báo xong – kiểm tra bitstream, dây nối và jumper JP9/JP11")
        raw = self.spi.xfer2([CMD_RESULT, 0] + [0] * (self.grid * self.grid + 4))
        return parse_result(raw, self.grid)

    def close(self):
        self.spi.close()
