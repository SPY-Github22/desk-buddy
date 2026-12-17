"""Qt/QML bridge connecting DeskBuddy core logic to the QML6 overlay."""

from __future__ import annotations

from PySide6.QtCore import Property, QObject, QTimer, Signal, Slot

from .core import FocusPhase, FocusTimer, Mood, MoodStateMachine, QuipCatalog
from .system import NotificationClient


class CompanionBridge(QObject):
    """Exposes companion mood, focus timer, and actions to QML."""

    moodChanged = Signal()
    quipChanged = Signal()
    bubbleVisibleChanged = Signal()
    timerChanged = Signal()
    statsChanged = Signal()
    mutedChanged = Signal()
    visibilityRequested = Signal(bool)

    def __init__(
        self,
        notifier: NotificationClient | None = None,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._sm = MoodStateMachine()
        self._timer = FocusTimer()
        self._quips = QuipCatalog()
        self._notifier = notifier or NotificationClient()

        self._mood: str = self._sm.mood.value
        self._quip_text: str = ""
        self._bubble_visible: bool = False
        self._music_track: str = ""
        self._cpu_percent: float = 0.0
        self._mem_percent: float = 0.0
        self._muted: bool = False

        self._tick_timer = QTimer(self)
        self._tick_timer.setInterval(1000)
        self._tick_timer.timeout.connect(self._on_second_tick)
        self._tick_timer.start()

        self._bubble_timer = QTimer(self)
        self._bubble_timer.setSingleShot(True)
        self._bubble_timer.setInterval(4500)
        self._bubble_timer.timeout.connect(self.dismissBubble)

        self._reaction_timer = QTimer(self)
        self._reaction_timer.setSingleShot(True)
        self._reaction_timer.setInterval(3100)
        self._reaction_timer.timeout.connect(self._sync_mood)

        self.show_quip(self._quips.pick("startup"))

    # --- Properties ---
    @Property(str, notify=moodChanged)
    def mood(self) -> str:
        return self._mood

    @Property(str, notify=quipChanged)
    def quipText(self) -> str:
        return self._quip_text

    @Property(bool, notify=bubbleVisibleChanged)
    def bubbleVisible(self) -> bool:
        return self._bubble_visible

    @Property(str, notify=timerChanged)
    def timerText(self) -> str:
        return self._timer.formatted_remaining()

    @Property(bool, notify=timerChanged)
    def timerRunning(self) -> bool:
        return self._timer.running

    @Property(str, notify=timerChanged)
    def focusPhase(self) -> str:
        return self._timer.phase.value

    @Property(str, notify=statsChanged)
    def musicTrack(self) -> str:
        return self._music_track

    @Property(float, notify=statsChanged)
    def cpuPercent(self) -> float:
        return self._cpu_percent

    @Property(float, notify=statsChanged)
    def memPercent(self) -> float:
        return self._mem_percent

    @Property(bool, notify=mutedChanged)
    def muted(self) -> bool:
        return self._muted

    # --- QML Slots ---
    @Slot()
    def poke(self) -> None:
        accepted, _ = self._sm.trigger_poke()
        if not accepted:
            return
        self._reaction_timer.start()
        self._sync_mood()
        self.show_quip(self._quips.pick("poke"))

    @Slot()
    def pet(self) -> None:
        accepted, _ = self._sm.trigger_pet()
        if not accepted:
            return
        self._reaction_timer.start()
        self._sync_mood()
        self.show_quip(self._quips.pick("pet"))

    @Slot(result=bool)
    def toggleFocus(self) -> bool:
        running = self._timer.toggle()
        self._sm.update_context(
            focus_running=running,
            focus_phase=self._timer.phase.value,
        )
        self.timerChanged.emit()
        self._sync_mood()
        if running and not self._muted:
            self.show_quip(self._quips.pick("focus_start"))
        return running

    @Slot()
    def resetFocus(self) -> None:
        self._timer.reset()
        self._sm.update_context(
            focus_running=False,
            focus_phase=self._timer.phase.value,
        )
        self.timerChanged.emit()
        self._sync_mood()

    @Slot()
    def skipPhase(self) -> None:
        next_phase = self._timer.skip_phase()
        self._sm.update_context(
            focus_running=False,
            focus_phase=next_phase.value,
        )
        self.timerChanged.emit()
        self._sync_mood()

    @Slot()
    def dismissBubble(self) -> None:
        if self._bubble_visible:
            self._bubble_visible = False
            self.bubbleVisibleChanged.emit()

    @Slot()
    def hideOverlay(self) -> None:
        self.visibilityRequested.emit(False)

    @Slot(result=bool)
    def toggleMute(self) -> bool:
        self._muted = not self._muted
        self._sm.update_context(muted=self._muted)
        self.mutedChanged.emit()
        self._sync_mood()
        if self._muted:
            self.show_quip(self._quips.pick("sleeping"), force=True)
        else:
            self.show_quip(self._quips.pick("idle"))
        return self._muted

    # --- System Monitor Handlers ---
    @Slot(float, float, bool)
    def on_load_updated(self, cpu_pct: float, mem_pct: float, overloaded: bool) -> None:
        was_overloaded = self._mood == Mood.OVERLOADED.value
        self._cpu_percent = cpu_pct
        self._mem_percent = mem_pct
        self._sm.update_context(system_overloaded=overloaded)
        self.statsChanged.emit()
        self._sync_mood()
        if overloaded and not was_overloaded and not self._muted:
            self.show_quip(self._quips.pick("high_cpu"))

    @Slot(bool, str)
    def on_playback_changed(self, is_playing: bool, track_label: str) -> None:
        self._music_track = track_label if is_playing else ""
        self._sm.update_context(music_playing=is_playing)
        self.statsChanged.emit()
        self._sync_mood()
        if is_playing and not self._muted:
            text = f"♪ {track_label}" if track_label else self._quips.pick("music_playing")
            self.show_quip(text)

    def status_summary(self) -> str:
        """Return a concise status string for D-Bus status()."""
        return (
            f"mood={self._mood} timer={self._timer.formatted_remaining()} "
            f"running={self._timer.running} phase={self._timer.phase.value}"
        )

    # --- Internal Helpers ---
    def show_quip(self, text: str, force: bool = False) -> None:
        if self._muted and not force:
            return
        self._quip_text = text
        self.quipChanged.emit()
        if not self._bubble_visible:
            self._bubble_visible = True
            self.bubbleVisibleChanged.emit()
        self._bubble_timer.start()

    def _on_second_tick(self) -> None:
        if not self._timer.running:
            return
        completed = self._timer.tick()
        self._sm.update_context(
            focus_running=self._timer.running,
            focus_phase=self._timer.phase.value,
        )
        self.timerChanged.emit()
        self._sync_mood()

        if completed is not None:
            if completed == FocusPhase.FOCUS:
                msg = self._quips.pick("focus_done")
                self._notifier.send("Focus Session Complete", msg)
            else:
                msg = self._quips.pick("break_done")
                self._notifier.send("Break Complete", msg)
            self.show_quip(msg)

    def _sync_mood(self) -> None:
        new_mood = self._sm.mood.value
        if new_mood != self._mood:
            self._mood = new_mood
            self.moodChanged.emit()
