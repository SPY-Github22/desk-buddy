"""System tray icon/menu and D-Bus control endpoint (org.deskbuddy.Companion)."""

from __future__ import annotations

from typing import Callable

from PySide6.QtCore import QObject, Qt, Slot
from PySide6.QtDBus import QDBusConnection
from PySide6.QtGui import QAction, QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QMenu, QSystemTrayIcon


def _build_tray_icon() -> QIcon:
    """Generate a crisp procedural tray icon with zero external asset files."""
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setBrush(QColor("#5EEAD4"))
    painter.setPen(QColor("#0F766E"))
    painter.drawEllipse(6, 10, 52, 46)
    painter.setBrush(QColor("#0F172A"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawEllipse(20, 26, 7, 9)
    painter.drawEllipse(37, 26, 7, 9)
    painter.end()
    return QIcon(pixmap)


class TrayController(QObject):
    """Manages the QSystemTrayIcon and quick-control context menu."""

    def __init__(
        self,
        on_toggle_visible: Callable[[], None],
        on_toggle_focus: Callable[[], None],
        on_skip_phase: Callable[[], None],
        on_toggle_mute: Callable[[], bool],
        on_toggle_walk: Callable[[], bool],
        on_toggle_pin: Callable[[], bool],
        on_open_settings: Callable[[], None],
        on_toggle_drawer: Callable[[], None],
        initial_pin_state: bool,
        on_quit: Callable[[], None],
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._tray = QSystemTrayIcon(_build_tray_icon(), self)
        self._tray.setToolTip("DeskBuddy")

        menu = QMenu()
        self._show_action = QAction("Show / Hide Companion", menu)
        self._show_action.triggered.connect(on_toggle_visible)

        self._drawer_action = QAction("Quick Utility Panel", menu)
        self._drawer_action.triggered.connect(on_toggle_drawer)

        self._settings_action = QAction("Customize...", menu)
        self._settings_action.triggered.connect(on_open_settings)

        self._focus_action = QAction("Start / Pause Focus", menu)
        self._focus_action.triggered.connect(on_toggle_focus)

        self._skip_action = QAction("Skip Timer Phase", menu)
        self._skip_action.triggered.connect(on_skip_phase)

        self._mute_action = QAction("Mute Reactions (Sleep)", menu)
        self._mute_action.setCheckable(True)

        def _handle_mute() -> None:
            muted = on_toggle_mute()
            self._mute_action.setChecked(muted)

        self._mute_action.triggered.connect(_handle_mute)

        self._walk_action = QAction("Walk Around", menu)
        self._walk_action.setCheckable(True)
        self._walk_action.setChecked(True)

        def _handle_walk() -> None:
            walking = on_toggle_walk()
            self._walk_action.setChecked(walking)

        self._walk_action.triggered.connect(_handle_walk)

        self._pin_action = QAction("Pin Above All Windows", menu)
        self._pin_action.setCheckable(True)
        self._pin_action.setChecked(initial_pin_state)

        def _handle_pin() -> None:
            pinned = on_toggle_pin()
            self._pin_action.setChecked(pinned)

        self._pin_action.triggered.connect(_handle_pin)

        self._quit_action = QAction("Quit DeskBuddy", menu)
        self._quit_action.triggered.connect(on_quit)

        menu.addAction(self._show_action)
        menu.addAction(self._drawer_action)
        menu.addAction(self._settings_action)
        menu.addAction(self._walk_action)
        menu.addAction(self._pin_action)
        menu.addSeparator()
        menu.addAction(self._focus_action)
        menu.addAction(self._skip_action)
        menu.addAction(self._mute_action)
        menu.addSeparator()
        menu.addAction(self._quit_action)

        self._tray.setContextMenu(menu)
        self._tray.activated.connect(self._on_activated(on_toggle_visible))
        self._tray.show()

    @staticmethod
    def _on_activated(on_toggle_visible: Callable[[], None]) -> Callable[[QSystemTrayIcon.ActivationReason], None]:
        def _handler(reason: QSystemTrayIcon.ActivationReason) -> None:
            if reason == QSystemTrayIcon.ActivationReason.Trigger:
                on_toggle_visible()
        return _handler

    def show_message(self, title: str, body: str) -> None:
        """Fallback notification via system tray."""
        self._tray.showMessage(title, body, QSystemTrayIcon.MessageIcon.Information, 4000)

    def sync_muted(self, muted: bool) -> None:
        """Synchronize mute checkbox state."""
        self._mute_action.setChecked(muted)


class CompanionDBusService(QObject):
    """Exports org.deskbuddy.Companion on session D-Bus for global hotkey binding."""

    SERVICE_NAME = "org.deskbuddy.Companion"
    OBJECT_PATH = "/Companion"

    def __init__(
        self,
        on_toggle_visible: Callable[[], bool],
        on_set_visible: Callable[[bool], None],
        on_toggle_focus: Callable[[], bool],
        on_status: Callable[[], str],
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._on_toggle_visible = on_toggle_visible
        self._on_set_visible = on_set_visible
        self._on_toggle_focus = on_toggle_focus
        self._on_status = on_status

    def register(self) -> bool:
        """Register D-Bus service and object on the session bus."""
        bus = QDBusConnection.sessionBus()
        if not bus.isConnected():
            return False
        bus.registerService(self.SERVICE_NAME)
        return bus.registerObject(
            self.OBJECT_PATH,
            self,
            QDBusConnection.RegisterOption.ExportAllSlots,
        )

    @Slot(result=bool)
    def toggle(self) -> bool:
        """Toggle companion visibility; returns new visibility."""
        return self._on_toggle_visible()

    @Slot()
    def show(self) -> None:
        """Show companion overlay."""
        self._on_set_visible(True)

    @Slot()
    def hide(self) -> None:
        """Hide companion overlay."""
        self._on_set_visible(False)

    @Slot(result=bool)
    def toggle_focus(self) -> bool:
        """Start or pause the focus timer."""
        return self._on_toggle_focus()

    @Slot(result=str)
    def status(self) -> str:
        """Return current mood and timer summary."""
        return self._on_status()
