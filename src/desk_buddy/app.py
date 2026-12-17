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
    proc_monitor = ProcMonitor()
    mpris_watcher = MPRISWatcher()
    bridge = CompanionBridge(
        notifier=notifier,
        mpris=mpris_watcher,
        proc_monitor=proc_monitor,
    )

    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("buddy", bridge)

    qml_dir = Path(__file__).resolve().parent / "qml"
    engine.load(QUrl.fromLocalFile(str(qml_dir / "Main.qml")))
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
        s = bridge.buddyScale
        mascot_w = int(round(160 * s))
        mascot_h = int(round(176 * s))
        mascot_x = bx + (bridge.STAGE_WIDTH - mascot_w) // 2
        mascot_y = by + 82
        region = QRegion(QRect(mascot_x, mascot_y, mascot_w, mascot_h))

        if bridge.bubbleVisible:
            bubble_y = by + (mascot_y - by + mascot_h + 4 if by < 0 else 2)
            region = region.united(QRect(bx + 12, bubble_y, 256, 82))
        if bridge.hovered or bridge.timerRunning:
            pill_y = by + 82 + mascot_h + 4
            region = region.united(QRect(bx + 36, pill_y, 208, 46))
        if bridge.drawerVisible:
            drawer_y = by + 82 + mascot_h + 52
            region = region.united(QRect(bx + 10, drawer_y, 260, 175))
        window.setMask(region)

    bridge.maskUpdateRequested.connect(_update_mask)
    _update_mask()

    settings_window_ref: list[object] = []

    def _open_settings() -> None:
        if settings_window_ref:
            win = settings_window_ref[0]
            win.setProperty("visible", True)
            win.requestActivate()
            return
        engine.load(QUrl.fromLocalFile(str(qml_dir / "SettingsDialog.qml")))
        if len(engine.rootObjects()) > 1:
            win = engine.rootObjects()[-1]
            settings_window_ref.append(win)
            win.setProperty("visible", True)

    bridge.settingsOpenRequested.connect(_open_settings)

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
        on_open_settings=_open_settings,
        on_toggle_drawer=bridge.toggleDrawer,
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

    proc_monitor.load_updated.connect(bridge.on_load_updated)
    proc_monitor.start()

    mpris_watcher.playback_changed.connect(bridge.on_playback_changed)
    mpris_watcher.start()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
