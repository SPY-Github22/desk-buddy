"""Core domain logic for DeskBuddy (state machine, focus timer, quips)."""

from .focus_timer import FocusPhase, FocusTimer, TimerConfig
from .quips import QuipCatalog
from .settings import BuddySettings, SettingsStore
from .state_machine import CompanionContext, Mood, MoodStateMachine
from .walker import DesktopWalker

__all__ = [
    "BuddySettings",
    "CompanionContext",
    "DesktopWalker",
    "FocusPhase",
    "FocusTimer",
    "Mood",
    "MoodStateMachine",
    "QuipCatalog",
    "SettingsStore",
    "TimerConfig",
]
