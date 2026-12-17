import random
import unittest

from desk_buddy.core.walker import DesktopWalker


class FakeClock:
    def __init__(self, start: float = 10.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class TestDesktopWalker(unittest.TestCase):
    def test_bounds_clamping_and_walking_step(self) -> None:
        clock = FakeClock()
        walker = DesktopWalker(
            x=100.0,
            y=100.0,
            speed_px_per_sec=100.0,
            clock=clock,
            rng=random.Random(7),
        )
        walker.set_bounds(0.0, 0.0, 400.0, 300.0)
        self.assertFalse(walker.step(0.1))  # waiting before initial move

        clock.advance(2.5)
        self.assertTrue(walker.step(0.1))  # picks target
        self.assertTrue(walker.is_walking)

        for _ in range(100):
            walker.step(0.1)
            self.assertGreaterEqual(walker.x, 0.0)
            self.assertLessEqual(walker.x, 400.0)
            self.assertGreaterEqual(walker.y, 0.0)
            self.assertLessEqual(walker.y, 300.0)

    def test_manual_position_and_pause(self) -> None:
        clock = FakeClock()
        walker = DesktopWalker(x=50.0, y=50.0, clock=clock, rng=random.Random(3))
        walker.set_bounds(0.0, 0.0, 300.0, 300.0)
        walker.set_position(999.0, -20.0, pause_seconds=4.0)
        self.assertEqual(walker.x, 300.0)
        self.assertEqual(walker.y, 0.0)
        self.assertFalse(walker.is_walking)

        walker.set_paused(True)
        clock.advance(10.0)
        self.assertFalse(walker.step(0.1))
        self.assertFalse(walker.is_walking)

    def test_bottom_patrol_and_sit_modes(self) -> None:
        clock = FakeClock()
        walker = DesktopWalker(x=50.0, y=50.0, clock=clock, rng=random.Random(5))
        walker.set_bounds(0.0, 0.0, 400.0, 300.0)
        walker.set_move_mode("bottom_patrol")
        self.assertEqual(walker.y, 300.0)

        clock.advance(3.0)
        walker.step(0.1)
        self.assertEqual(walker.target_y, 300.0)

        walker.set_move_mode("sit")
        self.assertFalse(walker.enabled)
        self.assertFalse(walker.is_walking)


if __name__ == "__main__":
    unittest.main()
