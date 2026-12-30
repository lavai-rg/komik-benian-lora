"""Susun judul, subjudul, dan penulis di atas seni sampul."""
from __future__ import annotations

from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageFont, ImageOps

from coverlib.book import Book

Measure = Callable[[str, int], float]
COVER_SIZE = (1600, 2400)
WEIGHT_BOLD = 800
WHITE = (247, 245, 238)
INK = (10, 15, 13)
# Subjudul cukup besar agar terbaca di thumbnail toko; diperkecil otomatis bila terlalu panjang.
SUBTITLE_SCALE = 0.05


def _fit_size(text: str, measure: Measure, max_width: float, max_size: int) -> int:
    size = max_size
    while size > 1 and measure(text, size) > max_width:
        size -= 1
    return size


def _balanced_split(words: list[str], measure: Measure) -> list[str]:
    best = min(range(1, len(words)),
               key=lambda i: abs(measure(" ".join(words[:i]), 100) - measure(" ".join(words[i:]), 100)))
    return [" ".join(words[:best]), " ".join(words[best:])]


def layout_title(title: str, measure: Measure, max_width: float, max_size: int, min_size: int) -> tuple[list[str], int]:
    """Pilih baris dan ukuran huruf judul agar muat di max_width.

    Satu baris dipakai bila ukurannya masih >= min_size. Jika tidak dan ada spasi,
    judul dibagi dua baris seimbang. Judul tanpa spasi diperkecil sampai muat.

    Returns:
        (daftar baris, ukuran huruf).
    """
    single = _fit_size(title, measure, max_width, max_size)
    words = title.split()
    if single >= min_size or len(words) < 2:
        return [title], single
    lines = _balanced_split(words, measure)
    return lines, min(_fit_size(line, measure, max_width, max_size) for line in lines)


def _load_font(font_path: Path, size: int) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(font_path), size)
    font.set_variation_by_axes([WEIGHT_BOLD])
    return font


def _draw_centered(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, center_x: int, y: int) -> int:
    width = draw.textlength(text, font=font)
    draw.text((center_x - width / 2, y), text, font=font, fill=WHITE, stroke_width=max(3, font.size // 25), stroke_fill=INK)
    return y + int(font.size * 1.1)


def _top_scrim(image: Image.Image, height: int) -> None:
    scrim = Image.linear_gradient("L").resize((image.width, height)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    shadow = Image.new("RGB", (image.width, height), (5, 8, 7))
    image.paste(shadow, (0, 0), scrim.point(lambda v: int(v * 0.7)))


def compose_cover(art: Image.Image, book: Book, font_path: Path, size: tuple[int, int] = COVER_SIZE) -> Image.Image:
    """Tempel teks sampul di atas seni.

    Args:
        art: gambar latar (rasio apa pun; dipotong tengah ke rasio sampul).
        book: sumber judul, subjudul, dan penulis.
        font_path: file font TTF variabel yang punya sumbu bobot (mis. Cinzel).
        size: ukuran akhir (lebar, tinggi) dalam piksel.

    Returns:
        Gambar sampul RGB berukuran size.
    """
    width, height = size
    cover = ImageOps.fit(art.convert("RGB"), size, Image.Resampling.LANCZOS)
    _top_scrim(cover, int(height * 0.38))
    draw = ImageDraw.Draw(cover)
    center = width // 2
    margin = int(width * 0.06)

    y = int(height * 0.02)
    if book.author:
        y = _draw_centered(draw, book.author, _load_font(font_path, int(width * 0.03)), center, y) + int(height * 0.01)

    max_size = int(width * 0.2)
    measure = lambda text, px: _load_font(font_path, px).getlength(text)
    lines, title_size = layout_title(book.title, measure, width - 2 * margin, max_size, int(max_size * 0.55))
    title_font = _load_font(font_path, title_size)
    for line in lines:
        y = _draw_centered(draw, line, title_font, center, y)

    if book.subtitle:
        sub_size = _fit_size(book.subtitle, measure, width - 2 * margin, int(width * SUBTITLE_SCALE))
        _draw_centered(draw, book.subtitle, _load_font(font_path, sub_size), center, y + int(height * 0.005))
    return cover
