import unittest
from pathlib import Path

from PIL import Image

from coverlib.book import parse_book
from coverlib.compose import compose_cover, layout_title

FONT = Path(__file__).resolve().parent.parent / "fonts" / "Cinzel.ttf"


def fake_measure(text: str, size: int) -> float:
    return len(text) * size * 0.6


class LayoutTitleTest(unittest.TestCase):
    def test_short_title_stays_on_one_line_at_max_size(self) -> None:
        lines, size = layout_title("BENIAN", fake_measure, max_width=1000, max_size=200, min_size=80)
        self.assertEqual(lines, ["BENIAN"])
        self.assertEqual(size, 200)

    def test_long_title_wraps_into_two_balanced_lines(self) -> None:
        lines, size = layout_title("THE MANUSCRIPT OF CYRENE", fake_measure, 1000, 200, 80)
        self.assertEqual(len(lines), 2)
        self.assertGreaterEqual(size, 80)
        self.assertTrue(all(fake_measure(line, size) <= 1000 for line in lines))

    def test_unbreakable_long_title_shrinks_below_min_but_fits(self) -> None:
        lines, size = layout_title("SUPERCALIFRAGILISTICEXPIALIDOCIOUS", fake_measure, 1000, 200, 80)
        self.assertEqual(len(lines), 1)
        self.assertLessEqual(fake_measure(lines[0], size), 1000)


class ComposeCoverTest(unittest.TestCase):
    def test_output_has_requested_size_for_any_art_aspect(self) -> None:
        book = parse_book({"slug": "a", "title": "A VERY LONG BOOK TITLE HERE", "subtitle": "Sub", "author": "Pen",
                           "genre": "g", "mood": "m", "palette": "p", "setting": "s", "scenes": ["x"]})
        art = Image.new("RGB", (832, 1216), (20, 40, 40))
        cover = compose_cover(art, book, FONT, size=(800, 1200))
        self.assertEqual(cover.size, (800, 1200))

    def test_long_subtitle_stays_inside_cover(self) -> None:
        book = parse_book({"slug": "a", "title": "A", "subtitle": "A Very Long Subtitle " * 4,
                           "genre": "g", "mood": "m", "palette": "p", "setting": "s", "scenes": ["x"]})
        art = Image.new("RGB", (800, 1200), (255, 255, 255))
        cover = compose_cover(art, book, FONT, size=(800, 1200))
        # Gradasi atas rata secara horizontal, jadi tepi kiri dan kanan hanya berbeda bila teks menyentuhnya.
        for y in range(int(cover.height * 0.4)):
            for x in (0, cover.width - 1):
                self.assertEqual(cover.getpixel((x, y)), cover.getpixel((2 if x == 0 else x - 2, y)))


if __name__ == "__main__":
    unittest.main()
