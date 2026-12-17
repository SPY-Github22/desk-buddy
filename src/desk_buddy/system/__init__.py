"""OS, D-Bus, and KDE Plasma 6 integration modules."""

from .kwin_rule import install_kwin_above_rule, is_kwin_rule_installed, remove_kwin_above_rule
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
    "install_kwin_above_rule",
    "is_kwin_rule_installed",
    "parse_meminfo",
    "parse_proc_stat",
    "remove_kwin_above_rule",
]
