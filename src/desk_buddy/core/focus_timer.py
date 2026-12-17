"""Pomodoro focus and break timer logic."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class FocusPhase(str, Enum):
    """Phases of a Pomodoro cycle."""

    FOCUS = "focus"
    SHORT_BREAK = "short_break"
    LONG_BREAK = "long_break"


@dataclass(frozen=True)
class TimerConfig:
    """Durations in seconds for each Pomodoro phase."""

    focus_seconds: int = 25 * 60
    short_break_seconds: int = 5 * 60
    long_break_seconds: int = 15 * 60
    sessions_before_long_break: int = 4


class FocusTimer:
    """Pure-Python Pomodoro timer state machine (ticked externally every 1s)."""

    def __init__(self, config: TimerConfig | None = None) -> None:
        self.config = config or TimerConfig()
        self.phase: FocusPhase = FocusPhase.FOCUS
        self.remaining_seconds: int = self.config.focus_seconds
        self.running: bool = False
        self.completed_focus_sessions: int = 0

    def duration_for(self, phase: FocusPhase) -> int:
        """Return configured duration in seconds for the given phase."""
        if phase == FocusPhase.FOCUS:
            return self.config.focus_seconds
        if phase == FocusPhase.SHORT_BREAK:
            return self.config.short_break_seconds
        return self.config.long_break_seconds

    def start(self) -> None:
        """Start or resume the timer."""
        self.running = True

    def pause(self) -> None:
        """Pause the timer without resetting remaining seconds."""
        self.running = False

    def toggle(self) -> bool:
        """Toggle running state; returns the new running state."""
        self.running = not self.running
        return self.running

    def reset(self) -> None:
        """Stop the timer and reset the current phase's remaining seconds."""
        self.running = False
        self.remaining_seconds = self.duration_for(self.phase)

    def tick(self) -> FocusPhase | None:
        """Advance by one second. Returns the completed phase if a transition occurred."""
        if not self.running:
            return None

        if self.remaining_seconds > 1:
            self.remaining_seconds -= 1
            return None

        completed = self.phase
        self._advance_phase(completed)
        return completed

    def skip_phase(self) -> FocusPhase:
        """Immediately advance to the next phase and pause."""
        completed = self.phase
        self._advance_phase(completed)
        self.running = False
        return self.phase

    def _advance_phase(self, completed: FocusPhase) -> None:
        if completed == FocusPhase.FOCUS:
            self.completed_focus_sessions += 1
            if (
                self.config.sessions_before_long_break > 0
                and self.completed_focus_sessions % self.config.sessions_before_long_break == 0
            ):
                self.phase = FocusPhase.LONG_BREAK
            else:
                self.phase = FocusPhase.SHORT_BREAK
        else:
            self.phase = FocusPhase.FOCUS
        self.remaining_seconds = self.duration_for(self.phase)

    def formatted_remaining(self) -> str:
        """Return MM:SS representation of remaining_seconds."""
        mins, secs = divmod(max(0, self.remaining_seconds), 60)
        return f"{mins:02d}:{secs:02d}"
