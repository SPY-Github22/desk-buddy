"""Core domain logic for DeskBuddy (state machine, focus timer, quips)."""

from .focus_timer import FocusPhase, FocusTimer
from .quips import QuipCatalog
from .state_machine import CompanionContext, Mood, MoodStateMachine

__all__ = [
    "CompanionContext",
    "FocusPhase",
    "FocusTimer",
    "Mood",
    "MoodStateMachine",
    "QuipCatalog",
]
