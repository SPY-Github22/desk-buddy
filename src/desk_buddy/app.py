"""Entry point for DeskBuddy desktop companion."""

from __future__ import annotations

import argparse
from pathlib import Path
import signal
import sys

from PySide6.QtCore import QRect, QUrl
from PySide6.QtGui import QRegion
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtWidgets import QApplication

from .bridge import CompanionBridge
from .system import (
    CompanionDBusService,
    MPRISWatcher,
    NotificationClient,
    ProcMonitor,
    TrayController,
    install_kwin_above_rule,
    is_kwin_rule_installed,
    remove_kwin_above_rule,
)


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="DeskBuddy desktop companion")
    parser.add_argument(
        "--install-kwin-rule",
        action="store_true",
        help="Install KWin Keep-Above-Others rule for desk-buddy and exit",
    )
    parser.add_argument(
        "--remove-kwin-rule",
        action="store_true",
        help="Remove KWin Keep-Above-Others rule for desk-buddy and exit",
    )
    return parser.parse_args(argv)


def main() -> int:
    """Initialize Qt application, QML overlay, system tray, and monitors."""
    args = _parse_args(sys.argv[1:])
    if args.install_kwin_rule:
        return 0 if install_kwin_above_rule() else 1
    if args.remove_kwin_rule:
        return 0 if remove_kwin_above_rule() else 1

    app = QApplication(sys.argv)
    app.setApplicationName("desk-buddy")
    app.setApplicationDisplayName("DeskBuddy")
    app.setDesktopFileName("desk-buddy")
    app.setQuitOnLastWindowClosed(False)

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

    screen = app.primaryScreen()
    if screen is not None:
        geom = screen.geometry()
        window.setProperty("x", geom.x())
        window.setProperty("y", geom.y())
        window.setProperty("width", geom.width())
        window.setProperty("height", geom.height())
        bridge.setScreenBounds(float(geom.width()), float(geom.height()))

    def _update_mask() -> None:
        bx = int(round(bridge.buddyX))
        by = int(round(bridge.buddyY))
        region = QRegion(QRect(bx + 54, by + 80, 152, 166))
        if bridge.bubbleVisible:
            bubble_y = by + (242 if by < 0 else 2)
            region = region.united(QRect(bx + 8, bubble_y, 244, 82))
        if bridge.hovered or bridge.timerRunning:
            pill_y = by + (242 if not (bridge.bubbleVisible and by < 0) else 326)
            region = region.united(QRect(bx + 36, pill_y, 188, 46))
        window.setMask(region)

    bridge.maskUpdateRequested.connect(_update_mask)
    _update_mask()

    def _set_visible(visible: bool) -> None:
        window.setProperty("visible", visible)

    def _toggle_visible() -> bool:
        new_vis = not bool(window.property("visible"))
        _set_visible(new_vis)
        return new_vis

    def _toggle_pin() -> bool:
        if is_kwin_rule_installed():
            remove_kwin_above_rule()
            return False
        install_kwin_above_rule()
        return True

    bridge.visibilityRequested.connect(_set_visible)

    tray = TrayController(
        on_toggle_visible=_toggle_visible,
        on_toggle_focus=bridge.toggleFocus,
        on_skip_phase=bridge.skipPhase,
        on_toggle_mute=bridge.toggleMute,
        on_toggle_walk=bridge.toggleWalk,
        on_toggle_pin=_toggle_pin,
        initial_pin_state=is_kwin_rule_installed(),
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
