"""Autonomous bounded desktop wandering controller."""

from __future__ import annotations

import math
import random
import time
from typing import Callable


class DesktopWalker:
    """Computes smooth 2D wandering targets and movement within screen bounds."""

    def __init__(
        self,
        x: float = 120.0,
        y: float = 120.0,
        speed_px_per_sec: float = 55.0,
        clock: Callable[[], float] = time.monotonic,
        rng: random.Random | None = None,
    ) -> None:
        self.x = x
        self.y = y
        self.target_x = x
        self.target_y = y
        self.facing_right = True
        self.is_walking = False
        self.enabled = True
        self.paused = False
        self.move_mode = "wander"  # "wander" | "bottom_patrol" | "sit"

        self._speed = speed_px_per_sec
        self._clock = clock
        self._rng = rng or random.Random()
        self._min_x = 0.0
        self._min_y = 0.0
        self._max_x = 1280.0
        self._max_y = 720.0
        self._next_move_at = self._clock() + 2.0

    def set_bounds(self, min_x: float, min_y: float, max_x: float, max_y: float) -> None:
        """Update allowed movement bounds and clamp current position."""
        self._min_x = min_x
        self._min_y = min_y
        self._max_x = max(min_x, max_x)
        self._max_y = max(min_y, max_y)
        self.x = self._clamp(self.x, self._min_x, self._max_x)
        self.y = self._clamp(self.y, self._min_y, self._max_y)
        self.target_x = self._clamp(self.target_x, self._min_x, self._max_x)
        self.target_y = self._clamp(self.target_y, self._min_y, self._max_y)

    def set_position(self, x: float, y: float, pause_seconds: float = 3.0) -> None:
        """Manually move mascot (e.g. via drag) and pause autonomous walking briefly."""
        new_x = self._clamp(x, self._min_x, self._max_x)
        if abs(new_x - self.x) > 0.5:
            self.facing_right = new_x >= self.x
        self.x = new_x
        self.y = self._clamp(y, self._min_y, self._max_y)
        self.target_x = self.x
        self.target_y = self.y
        self.is_walking = False
        self._next_move_at = self._clock() + pause_seconds

    def set_enabled(self, enabled: bool) -> None:
        """Enable or disable autonomous wandering."""
        self.enabled = enabled
        if not enabled:
            self.is_walking = False

    def set_move_mode(self, mode: str) -> None:
        """Set movement mode ('wander', 'bottom_patrol', or 'sit')."""
        self.move_mode = mode if mode in ("wander", "bottom_patrol", "sit") else "wander"
        self.enabled = self.move_mode != "sit"
        if not self.enabled:
            self.is_walking = False
        elif self.move_mode == "bottom_patrol":
            self.y = self._max_y
            self.target_y = self._max_y

    def set_speed(self, speed_px_per_sec: float) -> None:
        """Update walking speed in pixels per second."""
        self._speed = max(20.0, min(150.0, float(speed_px_per_sec)))

    def set_paused(self, paused: bool) -> None:
        """Temporarily pause wandering (e.g. while dragging or sleeping)."""
        self.paused = paused
        if paused:
            self.is_walking = False

    def step(self, dt_seconds: float) -> bool:
        """Advance walker by dt_seconds. Returns True if position or walking state changed."""
        if not self.enabled or self.paused or dt_seconds <= 0:
            if self.is_walking:
                self.is_walking = False
                return True
            return False

        now = self._clock()
        if not self.is_walking:
            if now < self._next_move_at:
                return False
            self._pick_next_target()
            return True

        dx = self.target_x - self.x
        dy = self.target_y - self.y
        dist = math.hypot(dx, dy)
        step_dist = self._speed * dt_seconds

        if dist <= step_dist or dist < 1.0:
            self.x = self.target_x
            self.y = self.target_y
            self.is_walking = False
            self._next_move_at = now + self._rng.uniform(2.5, 5.5)
            return True

        if abs(dx) > 0.5:
            self.facing_right = dx > 0
        self.x += (dx / dist) * step_dist
        self.y += (dy / dist) * step_dist
        return True

    def _pick_next_target(self) -> None:
        span_x = max(0.0, self._max_x - self._min_x)
        span_y = max(0.0, self._max_y - self._min_y)
        if span_x < 10.0 and span_y < 10.0:
            self._next_move_at = self._clock() + 3.0
            return

        if self.move_mode == "bottom_patrol":
            delta_x = self._rng.uniform(-340.0, 340.0)
            tx = self._clamp(self.x + delta_x, self._min_x, self._max_x)
            if abs(tx - self.x) < 25.0:
                tx = self._rng.uniform(self._min_x, self._max_x)
            ty = self._max_y
        else:
            delta_x = self._rng.uniform(-260.0, 260.0)
            delta_y = self._rng.uniform(-110.0, 110.0)
            tx = self._clamp(self.x + delta_x, self._min_x, self._max_x)
            ty = self._clamp(self.y + delta_y, self._min_y, self._max_y)
            if math.hypot(tx - self.x, ty - self.y) < 25.0:
                tx = self._rng.uniform(self._min_x, self._max_x)
                ty = self._rng.uniform(self._min_y, self._max_y)

        self.target_x = tx
        self.target_y = ty
        if abs(tx - self.x) > 0.5:
            self.facing_right = tx > self.x
        self.is_walking = True

    @staticmethod
    def _clamp(value: float, low: float, high: float) -> float:
        return max(low, min(high, value))
