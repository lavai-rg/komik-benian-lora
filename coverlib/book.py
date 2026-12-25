"""Spesifikasi satu buku: tema dan adegan yang menjadi dasar prompt sampul."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

MAX_SCENES = 12
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REQUIRED_TEXT = ("slug", "title", "genre", "mood", "palette", "setting")
OPTIONAL_TEXT = ("subtitle", "author")


class BookSpecError(ValueError):
    """Spesifikasi buku tidak valid."""


@dataclass(frozen=True)
class Book:
    slug: str
    title: str
    subtitle: str
    author: str
    genre: str
    mood: str
    palette: str
    setting: str
    scenes: tuple[str, ...]


def _text(data: dict[str, object], key: str, required: bool) -> str:
    value = data.get(key, None if required else "")
    if not isinstance(value, str) or (required and not value.strip()):
        raise BookSpecError(f"field '{key}' harus berupa teks{' yang tidak kosong' if required else ''}")
    return value.strip()


def _scenes(data: dict[str, object]) -> tuple[str, ...]:
    raw = data.get("scenes")
    if not isinstance(raw, list) or not 1 <= len(raw) <= MAX_SCENES:
        raise BookSpecError(f"field 'scenes' harus berisi 1 sampai {MAX_SCENES} teks")
    scenes = tuple(s.strip() for s in raw if isinstance(s, str) and s.strip())
    if len(scenes) != len(raw):
        raise BookSpecError("setiap item 'scenes' harus teks yang tidak kosong")
    return scenes


def parse_book(data: object) -> Book:
    """Ubah data JSON mentah menjadi Book yang tervalidasi.

    Raises:
        BookSpecError: jika field wajib hilang, slug tidak aman untuk nama file,
            atau daftar adegan di luar batas.
    """
    if not isinstance(data, dict):
        raise BookSpecError("spesifikasi buku harus berupa objek JSON")
    required = {key: _text(data, key, True) for key in REQUIRED_TEXT}
    optional = {key: _text(data, key, False) for key in OPTIONAL_TEXT}
    if not SLUG_PATTERN.match(required["slug"]):
        raise BookSpecError("'slug' hanya boleh huruf kecil, angka, dan tanda hubung")
    return Book(**required, **optional, scenes=_scenes(data))


def load_book(path: Path) -> Book:
    """Baca dan validasi file book.json."""
    return parse_book(json.loads(path.read_text(encoding="utf-8")))
