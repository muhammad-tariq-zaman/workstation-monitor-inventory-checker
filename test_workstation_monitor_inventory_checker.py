import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from collections import Counter
from main import load_monitors, verdict


class TestWorkstationMonitorInventoryChecker(unittest.TestCase):
    def monitor(self, serial="S-1", connection="HDMI", status="connected"):
        return {"workstation": "WS-1", "monitor": "M", "serial": serial,
                "size": 24, "connection": connection, "status": status}

    def counts(self, *serials):
        return Counter(serials)

    def test_ok_monitor(self):
        label, detail = verdict(self.monitor(), self.counts("S-1"))
        self.assertEqual(label, "OK")
        self.assertIn("24-inch, HDMI", detail)

    def test_duplicate_serial(self):
        label, detail = verdict(self.monitor(serial="DL-1001"),
                                self.counts("DL-1001", "DL-1001"))
        self.assertEqual(label, "DUPLICATE")
        self.assertIn("2 workstations", detail)

    def test_missing_status(self):
        label, _ = verdict(self.monitor(status="missing"),
                           self.counts("S-1"))
        self.assertEqual(label, "MISSING")

    def test_vga_connection_warns(self):
        label, detail = verdict(self.monitor(connection="VGA"),
                                self.counts("S-1"))
        self.assertEqual(label, "WARN")
        self.assertIn("analogue VGA connection", detail)

    def test_empty_serial_warns(self):
        label, detail = verdict(self.monitor(serial=""),
                                self.counts())
        self.assertEqual(label, "WARN")
        self.assertIn("no serial number recorded", detail)

    def test_connection_compared_case_insensitively(self):
        label, _ = verdict(self.monitor(connection="vga"),
                           self.counts("S-1"))
        self.assertEqual(label, "WARN")

    def test_load_monitors_reads_sample(self):
        monitors, skipped = load_monitors(
            os.path.join(os.path.dirname(__file__), "sample-monitors.csv"))
        self.assertEqual(len(monitors), 7)
        self.assertEqual(skipped, 0)
        labels = [verdict(m, Counter(x["serial"] for x in monitors
                                     if x["serial"]))[0] for m in monitors]
        self.assertEqual(labels.count("DUPLICATE"), 2)
        self.assertEqual(labels.count("MISSING"), 1)
        self.assertEqual(labels.count("WARN"), 2)
        self.assertEqual(labels.count("OK"), 2)

    def test_non_numeric_size_skipped(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("workstation,monitor,serial,size_inches,connection,status\n"
                    "WS-1,M,S-1,big,HDMI,connected\n"
                    "WS-2,M,S-2,24,HDMI,connected\n")
            path = f.name
        monitors, skipped = load_monitors(path)
        self.assertEqual(len(monitors), 1)
        self.assertEqual(skipped, 1)
        os.unlink(path)


if __name__ == "__main__":
    unittest.main()
