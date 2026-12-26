import unittest
from pathlib import Path

from coverlib.book import load_book

BOOKS_DIR = Path(__file__).resolve().parent.parent / "books"


class BookSpecsTest(unittest.TestCase):
    def test_every_book_spec_is_valid_and_slug_matches_folder(self) -> None:
        specs = sorted(p for p in BOOKS_DIR.glob("*/book.json") if not p.parent.name.startswith("_"))
        self.assertTrue(specs)
        for path in specs:
            with self.subTest(path=path.parent.name):
                self.assertEqual(load_book(path).slug, path.parent.name)

    def test_template_stays_a_valid_spec(self) -> None:
        load_book(BOOKS_DIR / "_template" / "book.json")


if __name__ == "__main__":
    unittest.main()
