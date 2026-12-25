import unittest

from coverlib.book import Book, BookSpecError, parse_book

VALID = {
    "slug": "benian", "title": "BENIAN", "subtitle": "Penunggu Kebun Kopi", "author": "Salma",
    "genre": "horror", "mood": "eerie", "palette": "muted teal night palette",
    "setting": "coffee plantation in a jungle", "scenes": ["a stilt hut at night", "a pale ghost woman"],
}


class ParseBookTest(unittest.TestCase):
    def test_valid_spec_is_parsed(self) -> None:
        book = parse_book(VALID)
        self.assertIsInstance(book, Book)
        self.assertEqual(book.slug, "benian")
        self.assertEqual(book.scenes, ("a stilt hut at night", "a pale ghost woman"))

    def test_optional_fields_default_to_empty(self) -> None:
        data = {k: v for k, v in VALID.items() if k not in ("subtitle", "author")}
        book = parse_book(data)
        self.assertEqual((book.subtitle, book.author), ("", ""))

    def test_missing_required_field_fails(self) -> None:
        data = {k: v for k, v in VALID.items() if k != "palette"}
        with self.assertRaisesRegex(BookSpecError, "palette"):
            parse_book(data)

    def test_slug_must_be_path_safe(self) -> None:
        for slug in ("../etc", "Has Space", "UPPER", ""):
            with self.assertRaises(BookSpecError, msg=slug):
                parse_book({**VALID, "slug": slug})

    def test_scenes_are_bounded_and_non_empty(self) -> None:
        for scenes in ([], ["ok"] * 13, ["  "], "not a list", [1]):
            with self.assertRaises(BookSpecError, msg=str(scenes)):
                parse_book({**VALID, "scenes": scenes})

    def test_non_object_fails(self) -> None:
        with self.assertRaises(BookSpecError):
            parse_book([])


if __name__ == "__main__":
    unittest.main()
