import unittest
from pathlib import Path

from coverlib.book import load_book
from coverlib.prompts import build_cover_prompts

CLIP_MAX_TOKENS = 77

BOOKS_DIR = Path(__file__).resolve().parent.parent / "books"


class BookSpecsTest(unittest.TestCase):
    def test_every_book_spec_is_valid_and_slug_matches_folder(self) -> None:
        specs = sorted(p for p in BOOKS_DIR.glob("*/book.json") if not p.parent.name.startswith("_"))
        self.assertTrue(specs)
        for path in specs:
            with self.subTest(path=path.parent.name):
                self.assertEqual(load_book(path).slug, path.parent.name)

    def test_every_cover_prompt_fits_clip_token_limit(self) -> None:
        try:
            from transformers import CLIPTokenizer
            tokenizer = CLIPTokenizer.from_pretrained("openai/clip-vit-large-patch14", local_files_only=True)
        except Exception as error:  # tokenizer belum diunduh atau transformers tidak terpasang
            self.skipTest(f"tokenizer CLIP tidak tersedia: {error}")
        for path in sorted(p for p in BOOKS_DIR.glob("*/book.json") if not p.parent.name.startswith("_")):
            for item in build_cover_prompts(load_book(path), variants=1):
                with self.subTest(prompt=item.id):
                    self.assertLessEqual(len(tokenizer(item.prompt).input_ids), CLIP_MAX_TOKENS)

    def test_template_stays_a_valid_spec(self) -> None:
        load_book(BOOKS_DIR / "_template" / "book.json")


if __name__ == "__main__":
    unittest.main()
