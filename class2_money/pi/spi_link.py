"""Giao thức SPI giữa Raspberry Pi (master) và FPGA trên ZERO7 (slave), bản H4.

Đối chiếu rtl/spi_slave.v và rtl/money_top.v. Mỗi lần chỉ gửi một ảnh.

Chân (SPI0 của Pi, theo bảng chân ZERO7): MOSI GPIO10 -> A6, MISO GPIO9 -> A7, SCLK GPIO11 -> A8, CE0 GPIO8 -> D9.
Chế độ SPI 0, bit cao gửi trước, mỗi lệnh là MỘT giao dịch (CE0 kéo xuống suốt giao dịch).

    Lệnh          Pi gửi                                       FPGA trả (trên MISO, cùng lúc)
    0x10 RUN_M8   0x10, rồi S*S*3 byte ảnh màu theo hàng,      (bỏ qua)
                  mỗi điểm R, G, B; FPGA tính khi nhận đủ
    0x02 STATUS   0x02, 0x00                                   byte thứ 2: bit0 = 1 nếu đã tính xong
    0x03 RESULT   0x03, 0x00, rồi 9 byte 0x00                  từ byte thứ 3: 1 byte lớp, 4 byte margin (uint32),
                                                               4 byte số chu kỳ clock (big-endian)
    0x04 LOGITS   0x04, 0x00, rồi 40 byte 0x00                 10 logit int32 big-endian (gỡ lỗi)

Driver spidev mặc định chỉ cho một giao dịch tối đa 4096 byte; ảnh 64x64 màu là 12.288 byte, nên phải thêm
"spidev.bufsiz=65536" vào cuối dòng trong /boot/firmware/cmdline.txt rồi khởi động lại (cần kiểm tra trên board).
"""

import time
from pathlib import Path

import numpy as np

CMD_RUN_M8, CMD_STATUS, CMD_RESULT, CMD_LOGITS = 0x10, 0x02, 0x03, 0x04


def pack_frame(img):
    """Bitstream M16 chỉ nhận ảnh RGB 64x64, mỗi điểm R, G, B."""
    if img.shape != (64, 64, 3) or img.dtype != np.uint8:
        raise ValueError("M16 cần ảnh RGB uint8 64x64x3")
    return bytes([CMD_RUN_M8]) + np.ascontiguousarray(img, dtype=np.uint8).tobytes()


def parse_result(raw):
    """Bytes trả về của lệnh RESULT -> (lớp, margin int, số chu kỳ)."""
    if len(raw) != 11 or raw[2] >= 10:
        raise OSError("RESULT sai độ dài hoặc mã lớp")
    body = bytes(raw[2:])
    cycles = int.from_bytes(body[5:9], "big")
    if not cycles:
        raise OSError("RESULT không có chu kỳ tính")
    return body[0], int.from_bytes(body[1:5], "big"), cycles


class SpiLink:
    """Gửi ảnh và đọc (lớp, margin) qua /dev/spidev0.0."""

    def __init__(self, speed_hz=4_000_000, bus=0, device=0, timeout_s=0.5):
        # 4 MHz: spi_slave lấy mẫu SCLK bằng clk 20 MHz (cần clk ≥ 4 × SCLK); ảnh 12.289 byte mất khoảng 25 ms
        import spidev                                   # chỉ có trên Pi: sudo apt install python3-spidev
        size_file = Path("/sys/module/spidev/parameters/bufsiz")
        if size_file.exists() and int(size_file.read_text()) < 12289:
            raise OSError("Cần spidev.bufsiz=65536 để gửi trọn ảnh trong một giao dịch")
        self.spi = spidev.SpiDev()
        self.spi.open(bus, device)
        self.spi.mode = 0
        self.spi.max_speed_hz = speed_hz
        self.timeout_s = timeout_s

    def infer(self, img):
        """Gửi một ảnh, chờ FPGA tính xong. Trả về (lớp, margin số nguyên, số chu kỳ FPGA)."""
        frame = pack_frame(img)
        self.last_ms = {}
        begin = time.perf_counter()
        self.spi.writebytes2(frame)
        sent = time.perf_counter()
        # H4 chỉ xóa done_flag sau byte cuối. 1 ngay lần đầu có thể là
        # ảnh cũ hoặc Pi bị tạm dừng quá lâu. Bỏ kết quả trong cả hai trường hợp.
        seen_low = False
        while True:
            status = self.spi.xfer2([CMD_STATUS, 0])
            if len(status) != 2 or status[1] not in (0, 1):
                raise OSError("STATUS SPI không hợp lệ")
            if time.perf_counter() - sent > self.timeout_s:
                raise TimeoutError("FPGA không báo xong trong thời gian chờ")
            if status[1]:
                if not seen_low:
                    raise OSError("STATUS=1 ngay sau RUN, bỏ kết quả có thể thuộc ảnh cũ")
                break
            seen_low = True
            time.sleep(0.0005)
        ready = time.perf_counter()
        result = parse_result(self.spi.xfer2([CMD_RESULT, 0] + [0] * 9))
        self.last_ms = dict(tx_ms=(sent-begin)*1000, wait_ms=(ready-sent)*1000,
                            rx_ms=(time.perf_counter()-ready)*1000)
        return result

    def close(self):
        self.spi.close()
