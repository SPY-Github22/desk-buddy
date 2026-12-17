from pathlib import Path
import tempfile
import unittest

from desk_buddy.system.proc_monitor import parse_meminfo, parse_proc_stat, read_battery_percent


class TestProcParsers(unittest.TestCase):
    def test_parse_proc_stat_valid_and_malformed(self) -> None:
        sample = "cpu  100 20 30 400 50 0 0 0 0 0\ncpu0 50 10 15 200 25 0 0 0 0 0\n"
        idle, total = parse_proc_stat(sample)
        self.assertEqual(idle, 450)
        self.assertEqual(total, 600)

        self.assertEqual(parse_proc_stat(""), (0, 0))
        self.assertEqual(parse_proc_stat("cpu  1 2\n"), (0, 0))

    def test_parse_meminfo_boundaries(self) -> None:
        sample = "MemTotal:       1000000 kB\nMemFree:         100000 kB\nMemAvailable:    250000 kB\n"
        self.assertEqual(parse_meminfo(sample), 75.0)

        zero_total = "MemTotal: 0 kB\nMemAvailable: 100 kB\n"
        self.assertEqual(parse_meminfo(zero_total), 0.0)
        self.assertEqual(parse_meminfo(""), 0.0)

    def test_read_battery_percent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            self.assertEqual(read_battery_percent(base), -1)
            bat = base / "BAT0"
            bat.mkdir()
            (bat / "capacity").write_text("87\n", encoding="utf-8")
            self.assertEqual(read_battery_percent(base), 87)


if __name__ == "__main__":
    unittest.main()
