import unittest

from coverlib.book import parse_book
from coverlib.prompts import COVER_STYLE, MAX_VARIANTS, STYLE, TRIGGER, build_cover_prompts

BOOK = parse_book({
    "slug": "benian", "title": "BENIAN", "genre": "horror", "mood": "eerie",
    "palette": "teal night palette", "setting": "coffee plantation",
    "scenes": ["a stilt hut", "a ghost woman", "a lantern on a path"],
})


class BuildCoverPromptsTest(unittest.TestCase):
    def test_count_is_scenes_times_compositions_times_variants(self) -> None:
        prompts = build_cover_prompts(BOOK, variants=2)
        self.assertEqual(len(prompts), 3 * 2 * 2)

    def test_ids_and_seeds_are_unique_and_deterministic(self) -> None:
        first = build_cover_prompts(BOOK, variants=2)
        second = build_cover_prompts(BOOK, variants=2)
        self.assertEqual(first, second)
        self.assertEqual(len({p.id for p in first}), len(first))
        self.assertEqual(len({p.seed for p in first}), len(first))

    def test_prompt_starts_with_trigger_and_carries_book_theme(self) -> None:
        prompt = build_cover_prompts(BOOK, variants=1)[0].prompt
        self.assertTrue(prompt.startswith(TRIGGER))
        for part in ("a stilt hut", "coffee plantation", "teal night palette"):
            self.assertIn(part, prompt)

    def test_prompt_uses_compact_style_without_genre_or_mood(self) -> None:
        prompt = build_cover_prompts(BOOK, variants=1)[0].prompt
        self.assertNotIn(STYLE, prompt)
        self.assertIn(COVER_STYLE, prompt)
        for part in ("horror", "eerie"):
            self.assertNotIn(part, prompt)

    def test_negative_blocks_nudity(self) -> None:
        self.assertIn("nude", build_cover_prompts(BOOK, variants=1)[0].negative)

    def test_different_books_get_different_seeds_namespace(self) -> None:
        other = parse_book({**{
            "slug": "other", "title": "X", "genre": "g", "mood": "m",
            "palette": "p", "setting": "s", "scenes": ["a stilt hut"]}})
        self.assertNotEqual(build_cover_prompts(BOOK, 1)[0].seed, build_cover_prompts(other, 1)[0].seed)

    def test_variants_are_bounded(self) -> None:
        for variants in (0, MAX_VARIANTS + 1):
            with self.assertRaises(ValueError):
                build_cover_prompts(BOOK, variants=variants)


if __name__ == "__main__":
    unittest.main()
