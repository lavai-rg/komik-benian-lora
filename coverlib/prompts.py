"""Susun prompt seni sampul dari spesifikasi buku.

Urutan bagian: yang terpenting di depan, karena model hanya membaca sekitar 77 token pertama."""
from __future__ import annotations

import zlib
from dataclasses import dataclass

from coverlib.book import Book

TRIGGER = "bnkomik"
STYLE = ("Franco-Belgian comic book cover illustration, confident black ink linework with fine hatching, "
         "flat gouache colors, semi-realistic proportions, dramatic cinematic lighting, detailed environment")
COMPOSITIONS = (
    "wide cover composition, empty sky area at the top",
    "medium shot, centered subject, empty area at the top",
)
NEGATIVE = "photograph, 3d render, anime, chibi, text, watermark, signature, border, frame, blurry, lowres"
MAX_VARIANTS = 8


@dataclass(frozen=True)
class CoverPrompt:
    id: str
    prompt: str
    negative: str
    seed: int


def _seed_base(slug: str) -> int:
    return (zlib.crc32(slug.encode("utf-8")) % 100_000) * 1000


def build_cover_prompts(book: Book, variants: int) -> list[CoverPrompt]:
    """Buat prompt untuk tiap adegan x komposisi x varian.

    Args:
        book: spesifikasi buku.
        variants: jumlah seed per kombinasi adegan dan komposisi (1..MAX_VARIANTS).

    Returns:
        Daftar CoverPrompt dengan id dan seed deterministik, unik per buku.

    Raises:
        ValueError: jika variants di luar batas.
    """
    if not 1 <= variants <= MAX_VARIANTS:
        raise ValueError(f"variants harus 1 sampai {MAX_VARIANTS}")
    base = _seed_base(book.slug)
    prompts: list[CoverPrompt] = []
    for scene_index, scene in enumerate(book.scenes):
        for comp_index, composition in enumerate(COMPOSITIONS):
            for variant in range(variants):
                prompts.append(CoverPrompt(
                    id=f"{book.slug}_s{scene_index:02d}_c{comp_index}_v{variant}",
                    prompt=f"{TRIGGER}, {scene}, {book.palette}, {STYLE}, {composition}, "
                           f"{book.setting}, {book.genre}, {book.mood}",
                    negative=NEGATIVE,
                    seed=base + len(prompts),
                ))
    return prompts
