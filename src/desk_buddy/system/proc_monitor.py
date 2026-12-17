"""Lightweight /proc/stat and /proc/meminfo monitor with hysteresis."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

from PySide6.QtCore import QObject, QTimer, Signal


def parse_proc_stat(content: str) -> Tuple[int, int]:
    """Return (idle_ticks, total_ticks) from /proc/stat content."""
    for line in content.splitlines():
        if line.startswith("cpu "):
            parts = line.split()
            values = [int(x) for x in parts[1:] if x.isdigit()]
            if len(values) < 4:
                return 0, 0
            idle = values[3] + (values[4] if len(values) > 4 else 0)
            return idle, sum(values)
    return 0, 0


def parse_meminfo(content: str) -> float:
    """Return used memory percentage (0.0 - 100.0) from /proc/meminfo content."""
    total_kb = 0
    available_kb = 0
    free_kb = 0
    for line in content.splitlines():
        if ":" not in line:
            continue
        key, rest = line.split(":", 1)
        tokens = rest.strip().split()
        if not tokens or not tokens[0].isdigit():
            continue
        val = int(tokens[0])
        if key == "MemTotal":
            total_kb = val
        elif key == "MemAvailable":
            available_kb = val
        elif key == "MemFree":
            free_kb = val

    if total_kb <= 0:
        return 0.0
    avail = available_kb if available_kb > 0 else free_kb
    used_ratio = max(0.0, min(1.0, (total_kb - avail) / total_kb))
    return round(used_ratio * 100.0, 1)


def read_battery_percent(power_supply_dir: Path | None = None) -> int:
    """Return battery percentage (0-100) or -1 if no battery is present."""
    base = power_supply_dir or Path("/sys/class/power_supply")
    if not base.exists():
        return -1
    try:
        for entry in sorted(base.iterdir()):
            if not entry.name.startswith("BAT"):
                continue
            cap_file = entry / "capacity"
            if cap_file.exists():
                raw = cap_file.read_text(encoding="utf-8").strip()
                if raw.isdigit():
                    return max(0, min(100, int(raw)))
    except OSError:
        return -1
    return -1


@dataclass
class LoadThresholds:
    """Thresholds for triggering high-load companion reactions."""

    cpu_percent: float = 85.0
    mem_percent: float = 90.0
    consecutive_polls: int = 3


class ProcMonitor(QObject):
    """Polls /proc/stat, /proc/meminfo, and battery capacity on a timer."""

    load_updated = Signal(float, float, bool, int)  # cpu_pct, mem_pct, overloaded, battery_pct

    def __init__(
        self,
        interval_ms: int = 3000,
        thresholds: LoadThresholds | None = None,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._thresholds = thresholds or LoadThresholds()
        self._prev_idle = 0
        self._prev_total = 0
        self._high_streak = 0

        self._timer = QTimer(self)
        self._timer.setInterval(interval_ms)
        self._timer.timeout.connect(self.poll)

    def set_thresholds(self, cpu_percent: float, mem_percent: float) -> None:
        """Update overload thresholds dynamically."""
        self._thresholds = LoadThresholds(
            cpu_percent=cpu_percent,
            mem_percent=mem_percent,
            consecutive_polls=self._thresholds.consecutive_polls,
        )

    def start(self) -> None:
        """Prime baseline and begin periodic polling."""
        self._prime()
        self._timer.start()

    def stop(self) -> None:
        """Stop periodic polling."""
        self._timer.stop()

    def _prime(self) -> None:
        try:
            stat_text = Path("/proc/stat").read_text(encoding="utf-8")
            self._prev_idle, self._prev_total = parse_proc_stat(stat_text)
        except OSError:
            self._prev_idle, self._prev_total = 0, 0

    def poll(self) -> None:
        """Read current CPU and RAM usage and emit load_updated."""
        cpu_pct = 0.0
        mem_pct = 0.0
        try:
            stat_text = Path("/proc/stat").read_text(encoding="utf-8")
            idle, total = parse_proc_stat(stat_text)
            delta_total = total - self._prev_total
            delta_idle = idle - self._prev_idle
            if delta_total > 0 and self._prev_total > 0:
                cpu_pct = round(max(0.0, min(100.0, (1.0 - delta_idle / delta_total) * 100.0)), 1)
            self._prev_idle, self._prev_total = idle, total
        except OSError:
            cpu_pct = 0.0

        try:
            mem_text = Path("/proc/meminfo").read_text(encoding="utf-8")
            mem_pct = parse_meminfo(mem_text)
        except OSError:
            mem_pct = 0.0

        is_high = (
            cpu_pct >= self._thresholds.cpu_percent
            or mem_pct >= self._thresholds.mem_percent
        )
        self._high_streak = self._high_streak + 1 if is_high else 0
        overloaded = self._high_streak >= self._thresholds.consecutive_polls
        battery_pct = read_battery_percent()
        self.load_updated.emit(cpu_pct, mem_pct, overloaded, battery_pct)
