"""Desktop notification client via org.freedesktop.Notifications."""

from __future__ import annotations

from typing import Callable

from PySide6.QtDBus import QDBusConnection, QDBusInterface, QDBusMessage


class NotificationClient:
    """Sends desktop notifications via D-Bus with a tray fallback."""

    def __init__(self, fallback: Callable[[str, str], None] | None = None) -> None:
        self._fallback = fallback

    def send(self, title: str, body: str, timeout_ms: int = 4500) -> bool:
        """Send a notification; returns True if D-Bus accepted it."""
        bus = QDBusConnection.sessionBus()
        if bus.isConnected():
            iface = QDBusInterface(
                "org.freedesktop.Notifications",
                "/org/freedesktop/Notifications",
                "org.freedesktop.Notifications",
                bus,
            )
            if iface.isValid():
                reply = iface.call(
                    "Notify",
                    "DeskBuddy",
                    0,
                    "face-smile",
                    title,
                    body,
                    [],
                    {},
                    timeout_ms,
                )
                if reply.type() != QDBusMessage.MessageType.ErrorMessage:
                    return True

        if self._fallback is not None:
            self._fallback(title, body)
        return False
