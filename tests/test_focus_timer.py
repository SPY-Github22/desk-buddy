import unittest

from desk_buddy.core.focus_timer import FocusPhase, FocusTimer, TimerConfig


class TestFocusTimer(unittest.TestCase):
    def test_cycle_transitions_to_long_break(self) -> None:
        cfg = TimerConfig(
            focus_seconds=2,
            short_break_seconds=1,
            long_break_seconds=3,
            sessions_before_long_break=2,
        )
        timer = FocusTimer(cfg)
        timer.start()

        self.assertIsNone(timer.tick())  # 2 -> 1
        self.assertEqual(timer.tick(), FocusPhase.FOCUS)
        self.assertEqual(timer.phase, FocusPhase.SHORT_BREAK)
        self.assertEqual(timer.completed_focus_sessions, 1)

        self.assertEqual(timer.tick(), FocusPhase.SHORT_BREAK)
        self.assertEqual(timer.phase, FocusPhase.FOCUS)

        self.assertIsNone(timer.tick())
        self.assertEqual(timer.tick(), FocusPhase.FOCUS)
        self.assertEqual(timer.phase, FocusPhase.LONG_BREAK)
        self.assertEqual(timer.completed_focus_sessions, 2)
        self.assertEqual(timer.formatted_remaining(), "00:03")

    def test_pause_reset_and_skip(self) -> None:
        cfg = TimerConfig(focus_seconds=10, short_break_seconds=5)
        timer = FocusTimer(cfg)
        self.assertIsNone(timer.tick())  # not running

        timer.start()
        timer.tick()
        self.assertEqual(timer.remaining_seconds, 9)

        timer.pause()
        self.assertIsNone(timer.tick())
        self.assertEqual(timer.remaining_seconds, 9)

        timer.reset()
        self.assertFalse(timer.running)
        self.assertEqual(timer.remaining_seconds, 10)

        next_phase = timer.skip_phase()
        self.assertEqual(next_phase, FocusPhase.SHORT_BREAK)
        self.assertFalse(timer.running)


if __name__ == "__main__":
    unittest.main()
