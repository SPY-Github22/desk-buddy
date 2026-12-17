"""OS, D-Bus, and KDE Plasma 6 integration modules."""

from .mpris_watcher import MPRISWatcher
from .notifications import NotificationClient
from .proc_monitor import ProcMonitor, parse_meminfo, parse_proc_stat
from .tray_and_dbus import CompanionDBusService, TrayController

__all__ = [
    "CompanionDBusService",
    "MPRISWatcher",
    "NotificationClient",
    "ProcMonitor",
    "TrayController",
    "parse_meminfo",
    "parse_proc_stat",
]
