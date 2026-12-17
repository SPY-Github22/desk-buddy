"""Deterministic mood state machine for DeskBuddy."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import time
from typing import Callable


class Mood(str, Enum):
    """Supported companion visual and behavioral states."""

    IDLE = "idle"
    WALKING = "walking"
    HAPPY = "happy"
    PETTED = "petted"
    FOCUSING = "focusing"
    BREAK_TIME = "break_time"
    JAMMING = "jamming"
    OVERLOADED = "overloaded"
    SLEEPING = "sleeping"


@dataclass
class CompanionContext:
    """Snapshot of external signals driving mood resolution."""

    muted: bool = False
    focus_running: bool = False
    focus_phase: str = "focus"  # "focus" | "short_break" | "long_break"
    music_playing: bool = False
    system_overloaded: bool = False
    walking: bool = False


class MoodStateMachine:
    """Resolves companion mood from context signals and transient user interactions."""

    def __init__(
        self,
        clock: Callable[[], float] = time.monotonic,
        reaction_duration_s: float = 3.0,
        poke_cooldown_s: float = 0.4,
        pet_cooldown_s: float = 0.8,
    ) -> None:
        self._clock = clock
        self._reaction_duration_s = reaction_duration_s
        self._poke_cooldown_s = poke_cooldown_s
        self._pet_cooldown_s = pet_cooldown_s

        self._context = CompanionContext()
        self._transient_mood: Mood | None = None
        self._transient_until: float = 0.0
        self._last_poke_at: float = -1e9
        self._last_pet_at: float = -1e9

        self.poke_count: int = 0
        self.pet_count: int = 0

    @property
    def mood(self) -> Mood:
        """Compute the current active mood with deterministic priority."""
        if self._context.muted:
            return Mood.SLEEPING

        now = self._clock()
        if self._transient_mood is not None:
            if now < self._transient_until:
                return self._transient_mood
            self._transient_mood = None

        if self._context.focus_running:
            if self._context.focus_phase in ("short_break", "long_break"):
                return Mood.BREAK_TIME
            return Mood.FOCUSING

        if self._context.system_overloaded:
            return Mood.OVERLOADED

        if self._context.music_playing:
            return Mood.JAMMING

        if self._context.walking:
            return Mood.WALKING

        return Mood.IDLE

    def update_context(self, **changes: object) -> Mood:
        """Update one or more context fields and return the resulting mood."""
        for key, value in changes.items():
            if not hasattr(self._context, key):
                raise AttributeError(f"Unknown context field: {key}")
            setattr(self._context, key, value)
        return self.mood

    def trigger_poke(self) -> tuple[bool, Mood]:
        """Register a click/poke interaction; returns (accepted, current_mood)."""
        if self._context.muted:
            return False, Mood.SLEEPING

        now = self._clock()
        if now - self._last_poke_at < self._poke_cooldown_s:
            return False, self.mood

        self._last_poke_at = now
        self.poke_count += 1
        self._transient_mood = Mood.HAPPY
        self._transient_until = now + self._reaction_duration_s
        return True, self.mood

    def trigger_pet(self) -> tuple[bool, Mood]:
        """Register a hover/pet interaction; returns (accepted, current_mood)."""
        if self._context.muted:
            return False, Mood.SLEEPING

        now = self._clock()
        if now - self._last_pet_at < self._pet_cooldown_s:
            return False, self.mood

        self._last_pet_at = now
        self.pet_count += 1
        self._transient_mood = Mood.PETTED
        self._transient_until = now + self._reaction_duration_s
        return True, self.mood

    def clear_transient(self) -> Mood:
        """Clear any active transient reaction immediately."""
        self._transient_mood = None
        self._transient_until = 0.0
        return self.mood
