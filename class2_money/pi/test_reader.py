"""Kiểm thử offline: python -m unittest discover -s pi -p test_reader.py -v"""
import csv
import io
import subprocess
import sys
import tempfile
import unittest
import wave
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np

import am_thanh
import analyze_log
import benchmark
import money_reader
from spi_link import SpiLink, pack_frame, parse_result

IMG = np.zeros((64, 64, 3), dtype=np.uint8)
RESULT = [0, 0, 9, 254, 220, 18, 52, 0, 18, 52, 86]


class Protocol(unittest.TestCase):
    def setUp(self):
        self.link = SpiLink.__new__(SpiLink)
        self.link.spi = Mock()
        self.link.timeout_s = 0.5

    def test_rgb(self):
        img = IMG.copy()
        img[0, 0] = [17, 23, 45]
        self.assertEqual(pack_frame(img)[:4], bytes([16, 17, 23, 45]))
        self.assertEqual(len(pack_frame(img)), 12289)
        for invalid in (img[0], img[..., 0], img.astype(float)):
            with self.assertRaises(ValueError):
                pack_frame(invalid)

    def test_ready_and_unsigned(self):
        self.link.spi.xfer2.side_effect = [[0, 0], [0, 1], RESULT]
        self.assertEqual(self.link.infer(IMG), (9, 0xfedc1234, 0x123456))
        self.assertEqual(self.link.spi.xfer2.call_args.args[0], [3] + [0]*10)
        self.assertEqual(set(self.link.last_ms), {"tx_ms", "rx_ms", "wait_ms"})

    def test_reject_previous_result_and_bad_status(self):
        for reply in ([0, 1], [0, 255], [0], [0, 2]):
            self.link.spi.reset_mock()
            self.link.spi.xfer2.return_value = reply
            with self.assertRaises(OSError):
                self.link.infer(IMG)
            self.link.spi.xfer2.assert_called_once_with([2, 0])

    def test_timeout(self):
        self.link.spi.xfer2.return_value = [0, 0]
        self.link.timeout_s = 0
        with self.assertRaises(TimeoutError):
            self.link.infer(IMG)

    def test_invalid_result(self):
        for bad in (RESULT[:-1], [0, 0, 10] + RESULT[3:], [0]*11):
            with self.assertRaises(OSError):
                parse_result(bad)


class Sound(unittest.TestCase):
    def test_12_phrases(self):
        loa = am_thanh.Loa(am_thanh.GIONG_AI_DIR)
        self.assertEqual(len(am_thanh.CAU_NGUYEN), 12)
        for sentence in am_thanh.CAU_NGUYEN:
            with self.subTest(sentence=sentence):
                data = loa.wav_bytes(loa.can([sentence]))
                with wave.open(io.BytesIO(data)) as f:
                    self.assertEqual(f.getparams()[:3], (1, 2, 22050))
                    pcm = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2")
                    self.assertGreater(np.ptp(pcm.astype(int)), 0)

    @patch("am_thanh.subprocess.run")
    def test_player(self, run):
        loa = am_thanh.Loa(am_thanh.GIONG_AI_DIR, device="test")
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            loa.noi(am_thanh.doc_so.cau_mot_to(20000))
            self.assertEqual(loa.last_status, "played")
            self.assertEqual(run.call_args.args[0], ["aplay", "-q", "-D", "test"])
            self.assertTrue(run.call_args.kwargs["input"].startswith(b"RIFF"))
            run.side_effect = subprocess.CalledProcessError(1, "aplay")
            loa.noi(["thiết bị tắt"])
            self.assertEqual(loa.last_status, "error")
            loa.enabled = False
            loa.noi(["thiết bị tắt"])
            self.assertEqual(loa.last_status, "disabled")
            self.assertEqual(run.call_count, 2)

    def test_missing_or_corrupt(self):
        with tempfile.TemporaryDirectory() as folder:
            loa = am_thanh.Loa(folder)
            with self.assertRaises(FileNotFoundError):
                loa.wav_bytes(["thiết bị tắt"])
            (Path(folder)/"tat.wav").write_bytes(b"broken")
            with self.assertRaises((EOFError, wave.Error)):
                loa.wav_bytes(["thiết bị tắt"])

    def test_partial_custom_folder(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(am_thanh, "DEFAULT_DIR", Path(folder)):
            loa = am_thanh.Loa()
            words = am_thanh.doc_so.cau_mot_to(1000)
            self.assertEqual(loa.can(words), ["một nghìn đồng"])
            for w in words:
                loa.file_cua(w).touch()
            self.assertEqual(loa.can(words), words)


class Measurement(unittest.TestCase):
    def test_model(self):
        infer = benchmark.cpu_runner()
        for sample in benchmark.vectors(20):
            row = benchmark.measure("cpu", infer, sample, 1)
            self.assertEqual(row["match"], 1, row)
            self.assertNotIn("cycles", row)

    def test_comparison(self):
        sample = (0, IMG, 9, 9, 15)
        cpu = benchmark.measure("cpu", lambda _: (9, 15, None), sample, 1)
        link = Mock(last_ms=dict(tx_ms=1, wait_ms=2, rx_ms=1))
        spi = benchmark.measure("spi", lambda _: (9, 15, 40000), sample, 1, link)
        self.assertEqual(spi["core_ms"], 2)
        self.assertIn("CPU / SPI", benchmark.report([cpu, spi], 4))
        spi["match"] = 0
        self.assertNotIn("CPU / SPI", benchmark.report([cpu, spi], 4))

    def test_reader_and_safety(self):
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder)/"trial.csv"
            args = ["money_reader.py", "--source", "images", "--backend", "fake",
                    "--log", str(log), "--label", "1000", "--fps", "10", "--no-sound"]
            frames = [IMG] + [255-IMG]*45
            with patch.object(sys, "argv", args), patch.object(money_reader, "frames", return_value=frames), \
                    redirect_stdout(io.StringIO()):
                money_reader.main()
            t = analyze_log.trial(log)
            self.assertEqual(t["spoken_vnd"], "1000 2000")
            self.assertEqual(t["result"], "wrong")
            self.assertEqual(t["played"], 0)
            self.assertGreater(t["calls"], 0)
            with log.open(encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            for r in rows:
                r["label_vnd"] = "0"
            with log.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            bg = analyze_log.trial(log)
            self.assertEqual(bg["result"], "false_alarm")
            self.assertIn("1/1", analyze_log.summarize([t, bg]))


if __name__ == "__main__":
    unittest.main()
