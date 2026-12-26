import unittest

from build_prompts import PALETTES, build_rows
from coverlib.prompts import STYLE, TRIGGER


class DatasetRowsTest(unittest.TestCase):
    def test_ids_are_unique_and_captions_start_with_trigger(self) -> None:
        rows = build_rows()
        self.assertEqual(len({r["id"] for r in rows}), len(rows))
        self.assertTrue(all(r["caption"].startswith(TRIGGER) for r in rows))

    def test_caption_names_palette_but_not_style(self) -> None:
        for row in build_rows():
            self.assertTrue(any(p in row["caption"] for p in PALETTES))
            self.assertNotIn(STYLE, row["caption"])

    def test_prompt_uses_shared_style_and_same_palette_as_caption(self) -> None:
        for row in build_rows():
            self.assertIn(STYLE, row["prompt"])
            palette = next(p for p in PALETTES if p in row["caption"])
            self.assertIn(palette, row["prompt"])

    def test_every_palette_is_used(self) -> None:
        captions = " ".join(r["caption"] for r in build_rows())
        for palette in PALETTES:
            self.assertIn(palette, captions)


if __name__ == "__main__":
    unittest.main()
