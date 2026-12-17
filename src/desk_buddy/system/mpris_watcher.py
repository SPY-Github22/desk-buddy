"""MPRIS2 D-Bus watcher for reacting to active media playback."""

from __future__ import annotations

from PySide6.QtCore import QObject, QTimer, Signal
from PySide6.QtDBus import QDBusConnection, QDBusInterface, QDBusMessage


class MPRISWatcher(QObject):
    """Polls session D-Bus for org.mpris.MediaPlayer2.* playback state."""

    playback_changed = Signal(bool, str)  # is_playing, track_label

    def __init__(self, interval_ms: int = 3000, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._last_playing: bool | None = None
        self._last_track: str = ""
        self._active_service: str = ""
        self._timer = QTimer(self)
        self._timer.setInterval(interval_ms)
        self._timer.timeout.connect(self.poll)

    def start(self) -> None:
        """Start polling MPRIS2 players."""
        self.poll()
        self._timer.start()

    def stop(self) -> None:
        """Stop polling MPRIS2 players."""
        self._timer.stop()

    def poll(self) -> None:
        """Inspect active MPRIS2 services on the session bus."""
        bus = QDBusConnection.sessionBus()
        if not bus.isConnected():
            self._emit_if_changed(False, "")
            return

        iface = bus.interface()
        if iface is None:
            self._emit_if_changed(False, "")
            return

        names_reply = iface.registeredServiceNames()
        if not names_reply.isValid():
            self._emit_if_changed(False, "")
            return

        players = [n for n in names_reply.value() if n.startswith("org.mpris.MediaPlayer2.")]
        first_valid = players[0] if players else ""
        for service in players:
            playing, label = self._read_player(bus, service)
            if playing:
                self._active_service = service
                self._emit_if_changed(True, label)
                return

        self._active_service = first_valid
        self._emit_if_changed(False, "")

    def send_command(self, method: str) -> bool:
        """Invoke PlayPause, Next, or Previous on the active MPRIS2 player."""
        if method not in ("PlayPause", "Next", "Previous"):
            return False
        bus = QDBusConnection.sessionBus()
        if not bus.isConnected() or not self._active_service:
            return False
        iface = QDBusInterface(
            self._active_service,
            "/org/mpris/MediaPlayer2",
            "org.mpris.MediaPlayer2.Player",
            bus,
        )
        if not iface.isValid():
            return False
        reply = iface.call(method)
        ok = reply.type() != QDBusMessage.MessageType.ErrorMessage
        if ok:
            self.poll()
        return ok

    @staticmethod
    def _read_player(bus: QDBusConnection, service: str) -> tuple[bool, str]:
        props = QDBusInterface(
            service,
            "/org/mpris/MediaPlayer2",
            "org.freedesktop.DBus.Properties",
            bus,
        )
        if not props.isValid():
            return False, ""

        status_msg = props.call("Get", "org.mpris.MediaPlayer2.Player", "PlaybackStatus")
        if status_msg.type() == QDBusMessage.MessageType.ErrorMessage or not status_msg.arguments():
            return False, ""

        status = str(status_msg.arguments()[0])
        if status != "Playing":
            return False, ""

        meta_msg = props.call("Get", "org.mpris.MediaPlayer2.Player", "Metadata")
        title = ""
        artist = ""
        if meta_msg.type() != QDBusMessage.MessageType.ErrorMessage and meta_msg.arguments():
            meta = meta_msg.arguments()[0]
            if isinstance(meta, dict):
                title = str(meta.get("xesam:title", "") or "")
                artists = meta.get("xesam:artist", [])
                if isinstance(artists, (list, tuple)) and artists:
                    artist = str(artists[0])
                elif isinstance(artists, str):
                    artist = artists

        label = f"{artist} — {title}" if artist and title else (title or "Playing music")
        return True, label[:70]

    def _emit_if_changed(self, is_playing: bool, track_label: str) -> None:
        if is_playing != self._last_playing or track_label != self._last_track:
            self._last_playing = is_playing
            self._last_track = track_label
            self.playback_changed.emit(is_playing, track_label)
