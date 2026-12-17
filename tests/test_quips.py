import random
import unittest

from desk_buddy.core.quips import QuipCatalog


class TestQuipCatalog(unittest.TestCase):
    def test_non_repeating_picks_and_fallback(self) -> None:
        catalog = QuipCatalog(
            catalog={"poke": ("a", "b"), "idle": ("fallback",)},
            rng=random.Random(42),
        )
        first = catalog.pick("poke")
        second = catalog.pick("poke")
        self.assertNotEqual(first, second)
        self.assertEqual(catalog.pick("unknown_category"), "fallback")


if __name__ == "__main__":
    unittest.main()
