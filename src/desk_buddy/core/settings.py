"""Persistent user customization settings for DeskBuddy."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
from typing import Any


VALID_SKINS = ("cat", "fox", "spirit", "bot")
VALID_THEMES = ("mint", "sakura", "lavender", "sky", "sunset")
VALID_ACCESSORIES = ("none", "headphones", "glasses", "bow", "halo")
VALID_MOVE_MODES = ("wander", "bottom_patrol", "sit")


@dataclass
class BuddySettings:
    """All customizable appearance, behavior, and timer settings."""

    skin: str = "cat"
    theme: str = "sakura"
    accessory: str = "headphones"
    scale: float = 1.0

    move_mode: str = "wander"
    walk_speed: float = 55.0
    bubbles_enabled: bool = True
    custom_quips: list[str] = field(default_factory=list)

    focus_minutes: int = 25
    short_break_minutes: int = 5
    long_break_minutes: int = 15
    hydration_minutes: int = 45
    cpu_threshold: float = 85.0
    mem_threshold: float = 90.0

    quick_note: str = ""

    def normalized(self) -> BuddySettings:
        """Clamp and validate fields to safe ranges."""
        self.skin = self.skin if self.skin in VALID_SKINS else "cat"
        self.theme = self.theme if self.theme in VALID_THEMES else "sakura"
        self.accessory = self.accessory if self.accessory in VALID_ACCESSORIES else "none"
        self.move_mode = self.move_mode if self.move_mode in VALID_MOVE_MODES else "wander"
        self.scale = max(0.75, min(1.5, float(self.scale)))
        self.walk_speed = max(20.0, min(150.0, float(self.walk_speed)))
        self.focus_minutes = max(1, min(120, int(self.focus_minutes)))
        self.short_break_minutes = max(1, min(60, int(self.short_break_minutes)))
        self.long_break_minutes = max(1, min(90, int(self.long_break_minutes)))
        self.hydration_minutes = max(0, min(240, int(self.hydration_minutes)))
        self.cpu_threshold = max(30.0, min(99.0, float(self.cpu_threshold)))
        self.mem_threshold = max(30.0, min(99.0, float(self.mem_threshold)))
        self.custom_quips = [str(q).strip() for q in self.custom_quips if str(q).strip()][:30]
        self.quick_note = str(self.quick_note)[:2000]
        return self


def default_settings_path() -> Path:
    return Path.home() / ".config" / "desk-buddy" / "settings.json"


class SettingsStore:
    """Loads and saves BuddySettings to JSON on disk."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or default_settings_path()

    def load(self) -> BuddySettings:
        """Load settings from disk, falling back to defaults on missing/corrupt files."""
        if not self.path.exists():
            return BuddySettings().normalized()
        try:
            raw: dict[str, Any] = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return BuddySettings().normalized()
        if not isinstance(raw, dict):
            return BuddySettings().normalized()

        defaults = asdict(BuddySettings())
        filtered = {k: raw[k] for k in defaults if k in raw}
        try:
            return BuddySettings(**filtered).normalized()
        except (TypeError, ValueError):
            return BuddySettings().normalized()

    def save(self, settings: BuddySettings) -> None:
        """Persist validated settings to disk."""
        settings.normalized()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(asdict(settings), indent=2) + "\n",
            encoding="utf-8",
        )
