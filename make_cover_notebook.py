import json
def code(s): return {"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":s.strip("\n").splitlines(True)}
def md(s): return {"cell_type":"markdown","metadata":{},"source":s.strip("\n").splitlines(True)}
cells=[
md("""# Sampul banyak buku dengan LoRA komik
Accelerator = GPU, Internet = On, dataset `komik-lora` (berisi file .safetensors) terpasang.
Ubah `BOOKS` di sel parameter. Setiap buku membaca `books/<slug>/book.json` dari GitHub.
Hasil: `/kaggle/working/covers/<slug>/*.png` dan `covers.zip`. Bisa dijalankan ulang; file yang ada dilewati."""),
code("""
!pip install -q diffusers transformers accelerate peft safetensors
# peft terbaru menolak torchao < 0.16 bawaan Kaggle; inferensi tidak butuh torchao, jadi dilepas.
!pip uninstall -y -q torchao
import os, subprocess, sys
REPO = '/kaggle/working/repo'
if not os.path.isdir(REPO):
    subprocess.run(['git', 'clone', '--depth', '1', 'https://github.com/lavai-rg/komik-benian-lora.git', REPO],
                   check=True, timeout=180)
sys.path.insert(0, REPO)
"""),
code("""
BOOKS = ['benian']      # daftar slug di folder books/
VARIANTS = 2            # seed per adegan dan komposisi (maks 8)
LORA_SCALE = 0.8        # turunkan ke 0.5-0.7 jika gaya terlalu kuat
STEPS, GUIDANCE = 30, 6.5
ART_SIZE = (832, 1216)
"""),
code("""
import glob, torch
from diffusers import AutoencoderKL, StableDiffusionXLPipeline

lora_files = sorted(glob.glob('/kaggle/input/**/*.safetensors', recursive=True))
assert lora_files, 'File LoRA .safetensors tidak ditemukan di /kaggle/input. Tambahkan dataset komik-lora.'
print('LoRA:', lora_files[0])

vae = AutoencoderKL.from_pretrained('madebyollin/sdxl-vae-fp16-fix', torch_dtype=torch.float16)
pipe = StableDiffusionXLPipeline.from_pretrained(
    'stabilityai/stable-diffusion-xl-base-1.0', vae=vae,
    torch_dtype=torch.float16, variant='fp16', use_safetensors=True).to('cuda')
pipe.load_lora_weights(os.path.dirname(lora_files[0]), weight_name=os.path.basename(lora_files[0]))
pipe.fuse_lora(lora_scale=LORA_SCALE)
pipe.enable_attention_slicing()
"""),
code("""
from pathlib import Path
from coverlib.book import load_book
from coverlib.compose import compose_cover
from coverlib.prompts import build_cover_prompts
from PIL import Image

FONT = Path(REPO) / 'fonts' / 'Cinzel.ttf'
for slug in BOOKS:
    book = load_book(Path(REPO) / 'books' / slug / 'book.json')
    art_dir = Path('/kaggle/working/art') / slug; art_dir.mkdir(parents=True, exist_ok=True)
    cover_dir = Path('/kaggle/working/covers') / slug; cover_dir.mkdir(parents=True, exist_ok=True)
    for item in build_cover_prompts(book, VARIANTS):
        art_path, cover_path = art_dir / f'{item.id}.png', cover_dir / f'{item.id}.png'
        if cover_path.exists():
            continue
        generator = torch.Generator('cuda').manual_seed(item.seed)
        art = pipe(prompt=item.prompt, negative_prompt=item.negative, num_inference_steps=STEPS,
                   guidance_scale=GUIDANCE, width=ART_SIZE[0], height=ART_SIZE[1], generator=generator).images[0]
        art.save(art_path)
        compose_cover(art, book, FONT).save(cover_path)
        print('ok', item.id, flush=True)
"""),
code("""
import zipfile
with zipfile.ZipFile('/kaggle/working/covers.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for p in sorted(Path('/kaggle/working').glob('covers/*/*.png')) + sorted(Path('/kaggle/working').glob('art/*/*.png')):
        z.write(p, p.relative_to('/kaggle/working'))
print('selesai: covers.zip (berisi covers/ dan art/ tanpa teks)')
"""),
]
nb={"cells":cells,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"}},"nbformat":4,"nbformat_minor":5}
json.dump(nb,open("kaggle/covers/make_covers.ipynb","w"),indent=1)
