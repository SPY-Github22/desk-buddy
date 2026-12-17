"""Qt/QML bridge connecting DeskBuddy core logic, settings, and utilities to QML6."""

from __future__ import annotations

from PySide6.QtCore import Property, QObject, QTimer, Signal, Slot

from .core import (
    BuddySettings,
    DesktopWalker,
    FocusPhase,
    FocusTimer,
    Mood,
    MoodStateMachine,
    QuipCatalog,
    SettingsStore,
    TimerConfig,
)
from .system import MPRISWatcher, NotificationClient, ProcMonitor


class CompanionBridge(QObject):
    """Exposes companion state, customization, media/system HUD, and actions to QML."""

    moodChanged = Signal()
    quipChanged = Signal()
    bubbleVisibleChanged = Signal()
    timerChanged = Signal()
    statsChanged = Signal()
    mutedChanged = Signal()
    positionChanged = Signal()
    walkStateChanged = Signal()
    hoveredChanged = Signal()
    appearanceChanged = Signal()
    drawerVisibleChanged = Signal()
    settingsOpenRequested = Signal()
    maskUpdateRequested = Signal()
    visibilityRequested = Signal(bool)

    STAGE_WIDTH = 280
    STAGE_HEIGHT = 340

    def __init__(
        self,
        notifier: NotificationClient | None = None,
        store: SettingsStore | None = None,
        mpris: MPRISWatcher | None = None,
        proc_monitor: ProcMonitor | None = None,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._store = store or SettingsStore()
        self._settings: BuddySettings = self._store.load()
        self._notifier = notifier or NotificationClient()
        self._mpris = mpris
        self._proc_monitor = proc_monitor

        self._sm = MoodStateMachine()
        self._timer = FocusTimer(self._timer_config_from_settings())
        self._quips = self._build_quip_catalog()
        self._walker = DesktopWalker(
            x=240.0,
            y=220.0,
            speed_px_per_sec=self._settings.walk_speed,
        )
        self._walker.set_move_mode(self._settings.move_mode)

        self._mood: str = self._sm.mood.value
        self._quip_text: str = ""
        self._bubble_visible: bool = False
        self._drawer_visible: bool = False
        self._music_track: str = ""
        self._music_playing: bool = False
        self._cpu_percent: float = 0.0
        self._mem_percent: float = 0.0
        self._battery_percent: int = -1
        self._muted: bool = False
        self._hovered: bool = False
        self._dragging: bool = False
        self._hydration_elapsed_s: int = 0

        if self._proc_monitor is not None:
            self._proc_monitor.set_thresholds(
                self._settings.cpu_threshold,
                self._settings.mem_threshold,
            )

        self._tick_timer = QTimer(self)
        self._tick_timer.setInterval(1000)
        self._tick_timer.timeout.connect(self._on_second_tick)
        self._tick_timer.start()

        self._walk_timer = QTimer(self)
        self._walk_timer.setInterval(33)
        self._walk_timer.timeout.connect(self._on_walk_step)
        self._walk_timer.start()

        self._bubble_timer = QTimer(self)
        self._bubble_timer.setSingleShot(True)
        self._bubble_timer.setInterval(4500)
        self._bubble_timer.timeout.connect(self.dismissBubble)

        self._reaction_timer = QTimer(self)
        self._reaction_timer.setSingleShot(True)
        self._reaction_timer.setInterval(3100)
        self._reaction_timer.timeout.connect(self._sync_mood)

        self.show_quip(self._quips.pick("startup"))

    # --- Core & Appearance Properties ---
    @Property(str, notify=moodChanged)
    def mood(self) -> str:
        return self._mood

    @Property(str, notify=quipChanged)
    def quipText(self) -> str:
        return self._quip_text

    @Property(bool, notify=bubbleVisibleChanged)
    def bubbleVisible(self) -> bool:
        return self._bubble_visible

    @Property(bool, notify=drawerVisibleChanged)
    def drawerVisible(self) -> bool:
        return self._drawer_visible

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

    @Property(bool, notify=statsChanged)
    def musicPlaying(self) -> bool:
        return self._music_playing

    @Property(float, notify=statsChanged)
    def cpuPercent(self) -> float:
        return self._cpu_percent

    @Property(float, notify=statsChanged)
    def memPercent(self) -> float:
        return self._mem_percent

    @Property(int, notify=statsChanged)
    def batteryPercent(self) -> int:
        return self._battery_percent

    @Property(bool, notify=mutedChanged)
    def muted(self) -> bool:
        return self._muted

    @Property(float, notify=positionChanged)
    def buddyX(self) -> float:
        return self._walker.x

    @Property(float, notify=positionChanged)
    def buddyY(self) -> float:
        return self._walker.y

    @Property(bool, notify=positionChanged)
    def facingRight(self) -> bool:
        return self._walker.facing_right

    @Property(bool, notify=walkStateChanged)
    def walkEnabled(self) -> bool:
        return self._walker.enabled

    @Property(bool, notify=hoveredChanged)
    def hovered(self) -> bool:
        return self._hovered

    # --- Settings Properties ---
    @Property(str, notify=appearanceChanged)
    def skin(self) -> str:
        return self._settings.skin

    @Property(str, notify=appearanceChanged)
    def theme(self) -> str:
        return self._settings.theme

    @Property(str, notify=appearanceChanged)
    def accessory(self) -> str:
        return self._settings.accessory

    @Property(float, notify=appearanceChanged)
    def buddyScale(self) -> float:
        return self._settings.scale

    @Property(str, notify=appearanceChanged)
    def moveMode(self) -> str:
        return self._settings.move_mode

    @Property(float, notify=appearanceChanged)
    def walkSpeed(self) -> float:
        return self._settings.walk_speed

    @Property(bool, notify=appearanceChanged)
    def bubblesEnabled(self) -> bool:
        return self._settings.bubbles_enabled

    @Property(str, notify=appearanceChanged)
    def customQuipsText(self) -> str:
        return "\n".join(self._settings.custom_quips)

    @Property(int, notify=appearanceChanged)
    def focusMinutes(self) -> int:
        return self._settings.focus_minutes

    @Property(int, notify=appearanceChanged)
    def shortBreakMinutes(self) -> int:
        return self._settings.short_break_minutes

    @Property(int, notify=appearanceChanged)
    def longBreakMinutes(self) -> int:
        return self._settings.long_break_minutes

    @Property(int, notify=appearanceChanged)
    def hydrationMinutes(self) -> int:
        return self._settings.hydration_minutes

    @Property(float, notify=appearanceChanged)
    def cpuThreshold(self) -> float:
        return self._settings.cpu_threshold

    @Property(float, notify=appearanceChanged)
    def memThreshold(self) -> float:
        return self._settings.mem_threshold

    @Property(str, notify=appearanceChanged)
    def quickNote(self) -> str:
        return self._settings.quick_note

    # --- QML Slots ---
    @Slot(float, float)
    def setScreenBounds(self, width: float, height: float) -> None:
        min_x = -60.0
        min_y = -84.0
        max_x = max(min_x, width - 220.0)
        max_y = max(min_y, height - 255.0)
        self._walker.set_bounds(min_x, min_y, max_x, max_y)
        self.positionChanged.emit()
        self.maskUpdateRequested.emit()

    @Slot(float, float)
    def moveTo(self, x: float, y: float) -> None:
        self._walker.set_position(x, y, pause_seconds=3.5)
        self._sm.update_context(walking=False)
        self._sync_mood()
        self.positionChanged.emit()
        self.maskUpdateRequested.emit()

    @Slot(bool)
    def setDragActive(self, active: bool) -> None:
        self._dragging = active
        self._update_walk_pause()

    @Slot(bool)
    def setHovered(self, hovered: bool) -> None:
        if self._hovered != hovered:
            self._hovered = hovered
            self.hoveredChanged.emit()
            self.maskUpdateRequested.emit()
            self._update_walk_pause()

    @Slot(result=bool)
    def toggleWalk(self) -> bool:
        if self._settings.move_mode == "sit":
            self._settings.move_mode = "wander"
            self._walker.set_move_mode("wander")
        else:
            self._walker.set_enabled(not self._walker.enabled)
            self._settings.move_mode = "wander" if self._walker.enabled else "sit"
        self._store.save(self._settings)
        self._sm.update_context(walking=self._walker.is_walking)
        self.walkStateChanged.emit()
        self.appearanceChanged.emit()
        self._sync_mood()
        return self._walker.enabled

    @Slot()
    def toggleDrawer(self) -> None:
        self._drawer_visible = not self._drawer_visible
        self._update_walk_pause()
        self.drawerVisibleChanged.emit()
        self.maskUpdateRequested.emit()

    @Slot()
    def openSettings(self) -> None:
        self.settingsOpenRequested.emit()

    @Slot(
        str, str, str, float, str, float, bool, str,
        int, int, int, int, float, float,
    )
    def applySettings(
        self,
        skin: str,
        theme: str,
        accessory: str,
        scale: float,
        move_mode: str,
        walk_speed: float,
        bubbles_enabled: bool,
        custom_quips_text: str,
        focus_minutes: int,
        short_break_minutes: int,
        long_break_minutes: int,
        hydration_minutes: int,
        cpu_threshold: float,
        mem_threshold: float,
    ) -> None:
        custom_list = [line.strip() for line in custom_quips_text.splitlines() if line.strip()]
        self._settings = BuddySettings(
            skin=skin,
            theme=theme,
            accessory=accessory,
            scale=scale,
            move_mode=move_mode,
            walk_speed=walk_speed,
            bubbles_enabled=bubbles_enabled,
            custom_quips=custom_list,
            focus_minutes=focus_minutes,
            short_break_minutes=short_break_minutes,
            long_break_minutes=long_break_minutes,
            hydration_minutes=hydration_minutes,
            cpu_threshold=cpu_threshold,
            mem_threshold=mem_threshold,
            quick_note=self._settings.quick_note,
        ).normalized()
        self._store.save(self._settings)

        self._walker.set_move_mode(self._settings.move_mode)
        self._walker.set_speed(self._settings.walk_speed)
        self._quips = self._build_quip_catalog()
        if not self._settings.bubbles_enabled:
            self.dismissBubble()

        self._timer.config = self._timer_config_from_settings()
        if not self._timer.running:
            self._timer.reset()
            self.timerChanged.emit()

        if self._proc_monitor is not None:
            self._proc_monitor.set_thresholds(
                self._settings.cpu_threshold,
                self._settings.mem_threshold,
            )

        self.walkStateChanged.emit()
        self.appearanceChanged.emit()
        self.positionChanged.emit()
        self.maskUpdateRequested.emit()
        self._sync_mood()

    @Slot(str)
    def saveQuickNote(self, note: str) -> None:
        if note != self._settings.quick_note:
            self._settings.quick_note = note[:2000]
            self._store.save(self._settings)

    @Slot(str)
    def mediaCommand(self, command: str) -> None:
        if self._mpris is not None:
            self._mpris.send_command(command)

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
        self._update_walk_pause()
        self.timerChanged.emit()
        self.maskUpdateRequested.emit()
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
        self._update_walk_pause()
        self.timerChanged.emit()
        self.maskUpdateRequested.emit()
        self._sync_mood()

    @Slot()
    def skipPhase(self) -> None:
        next_phase = self._timer.skip_phase()
        self._sm.update_context(
            focus_running=False,
            focus_phase=next_phase.value,
        )
        self._update_walk_pause()
        self.timerChanged.emit()
        self.maskUpdateRequested.emit()
        self._sync_mood()

    @Slot()
    def dismissBubble(self) -> None:
        if self._bubble_visible:
            self._bubble_visible = False
            self.bubbleVisibleChanged.emit()
            self.maskUpdateRequested.emit()

    @Slot()
    def hideOverlay(self) -> None:
        self.visibilityRequested.emit(False)

    @Slot(result=bool)
    def toggleMute(self) -> bool:
        self._muted = not self._muted
        self._sm.update_context(muted=self._muted)
        self._update_walk_pause()
        self.mutedChanged.emit()
        self._sync_mood()
        if self._muted:
            self.show_quip(self._quips.pick("sleeping"), force=True)
        else:
            self.show_quip(self._quips.pick("idle"))
        return self._muted

    # --- System Monitor Handlers ---
    @Slot(float, float, bool, int)
    def on_load_updated(
        self, cpu_pct: float, mem_pct: float, overloaded: bool, battery_pct: int
    ) -> None:
        was_overloaded = self._mood == Mood.OVERLOADED.value
        self._cpu_percent = cpu_pct
        self._mem_percent = mem_pct
        self._battery_percent = battery_pct
        self._sm.update_context(system_overloaded=overloaded)
        self.statsChanged.emit()
        self._sync_mood()
        if overloaded and not was_overloaded and not self._muted:
            self.show_quip(self._quips.pick("high_cpu"))

    @Slot(bool, str)
    def on_playback_changed(self, is_playing: bool, track_label: str) -> None:
        self._music_playing = is_playing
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
    def _timer_config_from_settings(self) -> TimerConfig:
        return TimerConfig(
            focus_seconds=self._settings.focus_minutes * 60,
            short_break_seconds=self._settings.short_break_minutes * 60,
            long_break_seconds=self._settings.long_break_minutes * 60,
        )

    def _build_quip_catalog(self) -> QuipCatalog:
        if not self._settings.custom_quips:
            return QuipCatalog()
        from .core.quips import DEFAULT_QUIPS

        merged = dict(DEFAULT_QUIPS)
        merged["poke"] = tuple(self._settings.custom_quips)
        merged["idle"] = tuple(self._settings.custom_quips)
        return QuipCatalog(catalog=merged)

    def show_quip(self, text: str, force: bool = False) -> None:
        if (self._muted or not self._settings.bubbles_enabled) and not force:
            return
        self._quip_text = text
        self.quipChanged.emit()
        if not self._bubble_visible:
            self._bubble_visible = True
            self.bubbleVisibleChanged.emit()
            self.maskUpdateRequested.emit()
        self._bubble_timer.start()

    def _update_walk_pause(self) -> None:
        should_pause = (
            self._dragging
            or self._hovered
            or self._drawer_visible
            or self._muted
            or self._timer.running
        )
        self._walker.set_paused(should_pause)
        if should_pause:
            self._sm.update_context(walking=False)
            self._sync_mood()

    def _on_walk_step(self) -> None:
        changed = self._walker.step(0.033)
        if not changed:
            return
        self._sm.update_context(walking=self._walker.is_walking)
        self.positionChanged.emit()
        self.maskUpdateRequested.emit()
        self._sync_mood()

    def _on_second_tick(self) -> None:
        if self._settings.hydration_minutes > 0 and not self._muted:
            self._hydration_elapsed_s += 1
            if self._hydration_elapsed_s >= self._settings.hydration_minutes * 60:
                self._hydration_elapsed_s = 0
                msg = "Hydration & posture check! Grab a sip of water."
                self._notifier.send("DeskBuddy Wellness Nudge", msg)
                self.show_quip(msg)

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
