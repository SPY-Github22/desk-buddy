"""Entry point for DeskBuddy desktop companion."""

from __future__ import annotations

from pathlib import Path
import signal
import sys

from PySide6.QtCore import QUrl
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtWidgets import QApplication

from .bridge import CompanionBridge
from .system import (
    CompanionDBusService,
    MPRISWatcher,
    NotificationClient,
    ProcMonitor,
    TrayController,
)


def main() -> int:
    """Initialize Qt application, QML overlay, system tray, and monitors."""
    app = QApplication(sys.argv)
    app.setApplicationName("desk-buddy")
    app.setApplicationDisplayName("DeskBuddy")
    app.setDesktopFileName("desk-buddy")
    app.setQuitOnLastWindowClosed(False)

    # Allow Ctrl+C in terminal to quit cleanly
    signal.signal(signal.SIGINT, signal.SIG_DFL)

    tray_ref: list[TrayController] = []

    def _tray_fallback(title: str, body: str) -> None:
        if tray_ref:
            tray_ref[0].show_message(title, body)

    notifier = NotificationClient(fallback=_tray_fallback)
    bridge = CompanionBridge(notifier=notifier)

    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("buddy", bridge)

    qml_path = Path(__file__).resolve().parent / "qml" / "Main.qml"
    engine.load(QUrl.fromLocalFile(str(qml_path)))
    if not engine.rootObjects():
        return 1

    window = engine.rootObjects()[0]

    def _set_visible(visible: bool) -> None:
        window.setProperty("visible", visible)

    def _toggle_visible() -> bool:
        new_vis = not bool(window.property("visible"))
        _set_visible(new_vis)
        return new_vis

    bridge.visibilityRequested.connect(_set_visible)

    tray = TrayController(
        on_toggle_visible=_toggle_visible,
        on_toggle_focus=bridge.toggleFocus,
        on_skip_phase=bridge.skipPhase,
        on_toggle_mute=bridge.toggleMute,
        on_quit=app.quit,
    )
    tray_ref.append(tray)

    dbus_service = CompanionDBusService(
        on_toggle_visible=_toggle_visible,
        on_set_visible=_set_visible,
        on_toggle_focus=bridge.toggleFocus,
        on_status=bridge.status_summary,
    )
    dbus_service.register()

    proc_monitor = ProcMonitor()
    proc_monitor.load_updated.connect(bridge.on_load_updated)
    proc_monitor.start()

    mpris_watcher = MPRISWatcher()
    mpris_watcher.playback_changed.connect(bridge.on_playback_changed)
    mpris_watcher.start()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
