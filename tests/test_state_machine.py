import unittest

from desk_buddy.core.state_machine import Mood, MoodStateMachine


class FakeClock:
    def __init__(self, start: float = 100.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class TestMoodStateMachine(unittest.TestCase):
    def test_priority_order_and_transient_decay(self) -> None:
        clock = FakeClock()
        sm = MoodStateMachine(clock=clock, reaction_duration_s=3.0)
        self.assertEqual(sm.mood, Mood.IDLE)

        sm.update_context(walking=True)
        self.assertEqual(sm.mood, Mood.WALKING)

        sm.update_context(music_playing=True)
        self.assertEqual(sm.mood, Mood.JAMMING)

        sm.update_context(system_overloaded=True)
        self.assertEqual(sm.mood, Mood.OVERLOADED)

        sm.update_context(focus_running=True, focus_phase="focus")
        self.assertEqual(sm.mood, Mood.FOCUSING)

        accepted, mood = sm.trigger_poke()
        self.assertTrue(accepted)
        self.assertEqual(mood, Mood.HAPPY)

        clock.advance(3.1)
        self.assertEqual(sm.mood, Mood.FOCUSING)

    def test_cooldown_blocks_rapid_spam(self) -> None:
        clock = FakeClock()
        sm = MoodStateMachine(clock=clock, poke_cooldown_s=0.5, pet_cooldown_s=1.0)

        self.assertTrue(sm.trigger_poke()[0])
        clock.advance(0.1)
        self.assertFalse(sm.trigger_poke()[0])
        self.assertEqual(sm.poke_count, 1)

        clock.advance(0.5)
        self.assertTrue(sm.trigger_poke()[0])
        self.assertEqual(sm.poke_count, 2)

        self.assertTrue(sm.trigger_pet()[0])
        self.assertEqual(sm.mood, Mood.PETTED)
        self.assertFalse(sm.trigger_pet()[0])

    def test_muted_overrides_everything(self) -> None:
        clock = FakeClock()
        sm = MoodStateMachine(clock=clock)
        sm.update_context(muted=True, focus_running=True, system_overloaded=True)
        self.assertEqual(sm.mood, Mood.SLEEPING)

        accepted, mood = sm.trigger_poke()
        self.assertFalse(accepted)
        self.assertEqual(mood, Mood.SLEEPING)


if __name__ == "__main__":
    unittest.main()
