"""Susun prompt seni sampul dari spesifikasi buku.

Urutan bagian: yang terpenting di depan, karena model hanya membaca sekitar 77 token pertama."""
from __future__ import annotations

import zlib
from dataclasses import dataclass

from coverlib.book import Book

TRIGGER = "bntinta"
# Dijaga pendek: subjek + bidikan + aksen + gaya harus muat dalam batas 77 token CLIP (terpanjang saat ini 69).
STYLE = ("ink wash and watercolor horror painting, misty fog, deep shadows, negative space, "
         "muted tones with one accent color, loose brush ink lines, wet bleeds, paint drips, single light source")
# Prompt sampul harus muat 77 token CLIP; sisanya dibuang diam-diam oleh pipeline.
# Inti STYLE versi ringkas. Tanpa "muted grey", "one accent color" dan "negative space" warna aksen
# memenuhi seluruh gambar dan kabut hilang (uji v4), walau LoRA sudah terikat ke TRIGGER.
COVER_STYLE = "muted grey ink wash and watercolor, one accent color, negative space, paint drips"
COMPOSITIONS = (
    "wide shot, empty misty area at the top",
    "medium shot, empty area at the top",
)
NEGATIVE = ("photograph, photo, 3d render, cgi, digital vector art, clean lines, cartoon, anime, cute, "
            "saturated rainbow colors, gold foil, deckled edge, paper border, white margin, frame, mockup, "
            "text, letters, signature, watermark, logo, blurry, lowres, nude, naked, nsfw")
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
                    prompt=f"{TRIGGER}, {scene}, {book.palette}, {composition}, {COVER_STYLE}, {book.setting}",
                    negative=NEGATIVE,
                    seed=base + len(prompts),
                ))
    return prompts
