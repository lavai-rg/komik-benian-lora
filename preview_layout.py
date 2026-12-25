"""Pratinjau tata letak teks dengan seni apa pun: python preview_layout.py art.png book.json out.png"""
import sys
from pathlib import Path
from PIL import Image
from coverlib.book import load_book
from coverlib.compose import compose_cover

art, spec, out = sys.argv[1:4]
compose_cover(Image.open(art), load_book(Path(spec)), Path("fonts/Cinzel.ttf")).save(out)
