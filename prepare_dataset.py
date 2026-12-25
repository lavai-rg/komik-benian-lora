"""Susun dataset kohya dari gambar yang sudah dibuat.

Pemakaian:
  python prepare_dataset.py --images folder_gambar [--repeats 5]

Gambar harus bernama sesuai id di prompts.csv (img_001.png, img_002.jpg, ...).
Hasil: komik-dataset/<repeats>_komik/ berisi gambar + .txt, dan komik-dataset.zip.
"""
import argparse, csv, shutil, zipfile
from pathlib import Path

EXTS = {".png", ".jpg", ".jpeg", ".webp"}
MIN_IMAGES = 40

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", required=True, type=Path)
    ap.add_argument("--csv", default="prompts.csv", type=Path)
    ap.add_argument("--repeats", default=5, type=int)
    ap.add_argument("--out", default="komik-dataset", type=Path)
    a = ap.parse_args()

    caps = {r["id"]: r["caption"] for r in csv.DictReader(open(a.csv, encoding="utf-8"))}
    files = {p.stem: p for p in a.images.iterdir() if p.suffix.lower() in EXTS}
    used = sorted(k for k in files if k in caps)
    unknown = sorted(k for k in files if k not in caps)
    if unknown:
        print(f"Dilewati (tidak ada di prompts.csv): {', '.join(unknown[:10])}")
    if len(used) < MIN_IMAGES:
        raise SystemExit(f"Hanya {len(used)} gambar cocok; minimal {MIN_IMAGES}.")

    folder = a.out / f"{a.repeats:02d}_komik"
    if a.out.exists():
        raise SystemExit(f"{a.out} sudah ada; hapus atau ganti --out.")
    folder.mkdir(parents=True)
    for k in used:
        shutil.copy2(files[k], folder / files[k].name)
        (folder / f"{k}.txt").write_text(caps[k], encoding="utf-8")

    zip_path = a.out.with_suffix(".zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for p in a.out.rglob("*"):
            if p.is_file():
                z.write(p, p.relative_to(a.out.parent))
    print(f"{len(used)} gambar -> {zip_path}")

if __name__ == "__main__":
    main()
