"""Buat prompts.csv: daftar prompt untuk membuat dataset LoRA gaya komik.

Kolom: id, caption, prompt
- prompt  : dipakai di ComfyUI/Forge untuk membuat gambar (subjek + gaya).
- caption : dipakai untuk melatih LoRA (kata pemicu + subjek saja, tanpa gaya),
            supaya LoRA mempelajari gaya sebagai ciri tetap.
"""
import csv

TRIGGER = "bnkomik"
STYLE = ("European graphic novel illustration, bold ink outlines, painterly digital colors, "
         "muted teal and green night palette, dramatic moody lighting, detailed background")
SHOTS = ["wide shot", "medium shot"]

SUBJECTS = [
    # tema cerita: kebun kopi, hutan, pondok
    "a wooden stilt hut with a zinc roof in a dark jungle at night",
    "a coffee plantation at night with fog between the trees",
    "a farmer holding a kerosene lantern on a muddy jungle path",
    "two young men with torches walking through coffee trees",
    "an old man standing alone on a forest trail at night",
    "a campfire in front of a small wooden hut, sparks rising",
    "a pale woman in a long white dress with long black hair, standing in a forest",
    "a tall ghostly figure in white at the door of a wooden hut",
    "a monkey sitting on a branch with glowing eyes at night",
    "a steep winding dirt road through a tropical forest",
    "a man on a motorbike on a jungle road at dawn",
    "coffee branches with red cherries in moonlight",
    "a kitchen inside a rustic wooden hut lit by an oil lamp",
    "a man lying under a blanket in a dark hut, fearful",
    "a village of wooden houses at dusk in the mountains",
    "a woman and a child walking to school on a village road",
    "a night market in an old harbor town with lanterns",
    # variasi umum agar gaya tidak terkunci pada satu tema
    "an explorer with a lantern in an overgrown ancient ruin",
    "a cave with flooded floor and stone columns, torchlight",
    "a river at night with a wooden boat and mist",
    "a girl in a long dress carrying a lantern through ruins",
    "a rainy street in an old town at night with reflections",
    "a lighthouse on a cliff under a stormy sky",
    "a lone traveler crossing a rope bridge in a canyon",
    "a temple entrance covered in vines at twilight",
    "a bamboo forest with a narrow stone path",
    "a rice field at dusk with a distant hut",
    "a fisherman mending nets on a beach at night",
    "a dusty library with candles and tall shelves",
    "an old cemetery under a full moon with fog",
    "a staircase carved into a mossy hillside",
    "a group of villagers holding torches at a forest edge",
    "a close-up of a worried man's face lit by firelight",
    "a close-up of a hand holding an old oil lamp",
    "an empty wooden porch with a lit window at night",
    "a muddy puddle reflecting a lantern and trees",
    "a large banyan tree with hanging roots at night",
    "a swamp with twisted trees and floating lights",
    "a mountain pass with a lone horse and rider",
    "a cabin by a lake at dawn with mist",
    # rumah kolonial, bulan purnama, interior gelap (untuk buku bertema rumah tua)
    "an abandoned Dutch colonial house at night under a huge full moon",
    "a row of three old colonial houses on a quiet street at night",
    "an overgrown backyard with old mango trees under a full moon",
    "a long narrow corridor in an old building with a flickering light",
    "a teenage girl with a phone flashlight in a dark room",
    "a tall figure standing in a doorway, only a silhouette",
    "a pale procession of people carrying mattresses walking through a garden at night",
    "an old leather notebook and a rusty tin box on the ground at night",
    "a dusty wooden counter in an empty old office at night",
    "a tall window with moonlight and a shadow outside",
]

rows = []
n = 0
for s in SUBJECTS:
    for shot in SHOTS:
        n += 1
        rows.append({
            "id": f"img_{n:03d}",
            "caption": f"{TRIGGER}, {s}, {shot}",
            "prompt": f"{s}, {shot}, {STYLE}",
        })

with open("prompts.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["id", "caption", "prompt"])
    w.writeheader()
    w.writerows(rows)
print(f"{len(rows)} prompt ditulis ke prompts.csv")
