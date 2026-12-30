"""Buat prompts.csv: daftar prompt untuk membuat dataset LoRA bergaya tinta dan cat air horor.

Kolom: id, caption, prompt
- prompt  : dipakai untuk membuat gambar (subjek + bidikan + warna aksen + gaya bersama).
- caption : dipakai untuk melatih LoRA (kata pemicu + subjek + bidikan + warna aksen, tanpa gaya),
            supaya LoRA mempelajari gaya sebagai ciri tetap dan warna aksen bisa dipilih saat dipakai.
"""
import csv

from coverlib.prompts import STYLE, TRIGGER

SHOTS = ["wide shot", "medium shot"]
# Warna aksen tunggal di atas dasar tinta abu-abu; nama variabel tetap PALETTES (dipakai book.json).
PALETTES = [
    "blood red accent",
    "sickly yellow lamplight accent",
    "warm orange lantern accent",
    "cold pale moonlight accent",
    "deep teal accent",
]

# Satu fokus per gambar: SDXL sering menghilangkan unsur kedua (mata di pepohonan, tangan dari akar).
SUBJECTS = [
    # sosok seram, tampak jelas
    "a faceless pale woman with long black hair in a long white dress at a hut door",
    "a tall hairy creature with glowing red eyes behind an open window",
    "close-up of a gaunt ghoul with an impossibly wide open fanged mouth",
    "a tall thin shadow figure standing at the end of a dark corridor",
    "a pale ghost woman standing in a misty forest",
    "a hooded figure with antlers standing under a dead tree",
    "a ghostly figure under a white sheet with long black hands",
    "a giant dark silhouette with glowing eyes behind fog",
    "a silent procession of pale hooded figures under old trees",
    "a pale face looking out of an upstairs window",
    "a monkey with glowing yellow eyes crouching on a branch",
    "a black crow with a glowing eye perched on a fence",
    # orang
    "a farmer holding up a kerosene lantern on a muddy jungle path",
    "a teenage girl holding a phone flashlight in a dark corridor",
    "close-up of a frightened old man's face",
    "close-up of a young woman's face with closed eyes, hair dissolving into ink",
    "a lone child sitting on wet ground facing a wolf",
    "a woman walking alone along a misty river",
    "a man lying awake under a blanket in a dark hut",
    "a group of villagers holding torches at a forest edge",
    "a lone traveler with a lantern on a long empty road",
    "a girl in a long dress carrying a candle through ruins",
    "a man on a motorbike on a foggy jungle road",
    "a fisherman on a beach at night with a small boat",
    # tempat
    "a wooden stilt hut with a zinc roof in a dark jungle",
    "an abandoned Dutch colonial house under a huge full moon",
    "a row of old colonial houses on a quiet foggy street",
    "a coffee plantation at night with fog between the trees",
    "a bamboo forest with a narrow stone path",
    "a misty pine forest with a still reflecting pond",
    "a lone bare tree with spreading roots under a full moon",
    "a foggy old European city with church spires",
    "a lighthouse on a cliff under a stormy sky",
    "an old cemetery with leaning headstones in fog",
    "a swamp with twisted trees and floating lights",
    "a rice field at dusk with a distant hut",
    "a long narrow corridor in an old building with one hanging lamp",
    "a rainy street at night with reflections",
    "a flooded cave with stone columns",
    "an empty wooden porch with one lit window",
    # benda dan detail
    "an old leather notebook and a rusty tin box on the ground",
    "close-up of a hand holding an old oil lamp",
    "a cracked porcelain sink with a pale hand reaching out of the drain",
    "an empty rocking chair in a dark room",
    "a black cat sitting in a doorway",
    "old dresses hanging in a dark wardrobe",
    "a lit candle on a wooden table in darkness",
    "a muddy puddle reflecting a lantern",
    "a rusty iron gate in an overgrown garden",
    "a dusty mirror with a dark shape in it",
]


def build_rows() -> list[dict[str, str]]:
    """Gabungkan subjek x bidikan, dengan palet bergilir agar tiap palet terwakili merata."""
    rows: list[dict[str, str]] = []
    for subject in SUBJECTS:
        for shot in SHOTS:
            # geser satu per kelompok, agar sampel LIMIT berselang (0, 2, 5, 7, ...) tetap memuat semua palet
            n = len(rows)
            palette = PALETTES[(n + n // len(PALETTES)) % len(PALETTES)]
            rows.append({
                "id": f"img_{len(rows) + 1:03d}",
                "caption": f"{TRIGGER}, {subject}, {shot}, {palette}",
                "prompt": f"{subject}, {shot}, {palette}, {STYLE}",
            })
    return rows


if __name__ == "__main__":
    rows = build_rows()
    with open("prompts.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "caption", "prompt"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} prompt ditulis ke prompts.csv")
