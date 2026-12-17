"""Scripted personality quips and productivity nudges."""

from __future__ import annotations

from collections import deque
import random
from typing import Mapping, Sequence


DEFAULT_QUIPS: Mapping[str, Sequence[str]] = {
    "startup": (
        "Online and ready! Drag me anywhere on your desk.",
        "DeskBuddy reporting in. Let's have a good session!",
    ),
    "poke": (
        "Boop! Need a quick focus sprint?",
        "Hey! Remember to unclench your jaw and drop your shoulders.",
        "Still here, cheering you on!",
        "Poke received. Hydration check!",
    ),
    "pet": (
        "*happy purr* Keep up the great work.",
        "Aww, thanks! You've got this.",
        "Cozy vibes restored.",
    ),
    "focus_start": (
        "Focus mode engaged. Deep work time!",
        "Heads down, distraction shields up.",
        "Timer rolling — one task at a time.",
    ),
    "focus_done": (
        "Sprint complete! Stand up and stretch for a minute.",
        "Nice work! Grab some water and rest your eyes.",
    ),
    "break_done": (
        "Break's over — ready for the next round?",
        "Refreshed? Let's ease back into flow.",
    ),
    "music_playing": (
        "Ooh, good groove! Vibing with your playlist.",
        "Music detected — rhythm boost active.",
    ),
    "high_cpu": (
        "Whoa, fans are spinning up! Heavy build or browser tabs?",
        "System load is spicy right now — hang in there!",
    ),
    "sleeping": (
        "Zzz... Reactions muted. Ping me from the tray anytime.",
    ),
    "idle": (
        "Quiet desk, clear mind.",
        "Hover or click me anytime for a focus timer.",
    ),
}


class QuipCatalog:
    """Selects non-repeating scripted quips per event category."""

    def __init__(
        self,
        catalog: Mapping[str, Sequence[str]] | None = None,
        rng: random.Random | None = None,
    ) -> None:
        self._catalog = catalog or DEFAULT_QUIPS
        self._rng = rng or random.Random()
        self._recent: dict[str, deque[str]] = {}

    def pick(self, category: str) -> str:
        """Pick a line for category without repeating the most recent choice."""
        options = list(self._catalog.get(category) or self._catalog["idle"])
        if len(options) == 1:
            return options[0]

        recent = self._recent.setdefault(category, deque(maxlen=max(1, len(options) - 1)))
        candidates = [line for line in options if line not in recent] or options
        choice = self._rng.choice(candidates)
        recent.append(choice)
        return choice
