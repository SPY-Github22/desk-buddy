from pathlib import Path
import tempfile
import unittest

from desk_buddy.core.settings import BuddySettings, SettingsStore


class TestSettingsStore(unittest.TestCase):
    def test_round_trip_and_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "settings.json"
            store = SettingsStore(path)

            defaults = store.load()
            self.assertEqual(defaults.skin, "cat")
            self.assertEqual(defaults.scale, 1.0)

            custom = BuddySettings(
                skin="invalid_skin",
                theme="lavender",
                accessory="halo",
                scale=9.9,
                focus_minutes=0,
                quick_note="buy coffee",
            )
            store.save(custom)
            loaded = store.load()
            self.assertEqual(loaded.skin, "cat")
            self.assertEqual(loaded.theme, "lavender")
            self.assertEqual(loaded.accessory, "halo")
            self.assertEqual(loaded.scale, 1.5)
            self.assertEqual(loaded.focus_minutes, 1)
            self.assertEqual(loaded.quick_note, "buy coffee")

    def test_corrupt_json_falls_back_to_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "settings.json"
            path.write_text("{not valid json", encoding="utf-8")
            loaded = SettingsStore(path).load()
            self.assertEqual(loaded.skin, "cat")
            self.assertEqual(loaded.move_mode, "wander")


if __name__ == "__main__":
    unittest.main()
