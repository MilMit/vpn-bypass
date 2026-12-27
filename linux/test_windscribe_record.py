import unittest
from windscribe_record import record_lines, restore_record, preview_hex, close_client
from unittest.mock import patch
import signal

class RecordTests(unittest.TestCase):
    def test_exact(self):
        data = b"[General]\nname=ok\nlocationData2=@ByteArray(foo)\nlocationData20=unrelated\n[other]\nlocationData2=keep\n"
        matches = record_lines(data)
        self.assertEqual(len(matches), 1)
        a, b, line = matches[0]
        self.assertEqual(data[:a] + data[b:], b"[General]\nname=ok\nlocationData20=unrelated\n[other]\nlocationData2=keep\n")
        self.assertEqual(record_lines(restore_record(data[:a] + data[b:], line))[0][2], line)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            record_lines(b"[General]\nlocationData2=x\nlocationData2=y\n")

    def test_crlf(self):
        data = b"[General]\r\nx=y\r\n"
        restored = restore_record(data, b"locationData2=x\r\n")
        self.assertEqual(restored, b"[General]\r\nlocationData2=x\r\nx=y\r\n")

    def test_missing_group(self):
        data = b"[other]\na=b\n"
        self.assertTrue(record_lines(restore_record(data, b"locationData2=x\n")))

class NewOptionsTests(unittest.TestCase):
    def test_hex_limited(self):
        line = b"locationData2=" + b"A"*100 + b"\n"
        result = preview_hex(line)
        self.assertIn("41 41", result)
        self.assertIn("100 stored bytes", result)
        self.assertLess(len(result), 150)

    @patch("windscribe_record.running", return_value=False)
    @patch("windscribe_record.os.kill")
    @patch("windscribe_record.client_processes", return_value=[4321])
    def test_close_graceful(self, pids, kill, running):
        close_client()
        kill.assert_called_once_with(4321, signal.SIGTERM)

    @patch("windscribe_record.running", return_value=True)
    @patch("windscribe_record.os.kill")
    @patch("windscribe_record.client_processes", return_value=[4321])
    def test_close_timeout(self, pids, kill, running):
        with self.assertRaises(ValueError):
            close_client(timeout=0)

if __name__ == "__main__":
    unittest.main()
