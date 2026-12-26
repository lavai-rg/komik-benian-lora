import json
def code(s): return {"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":s.strip("\n").splitlines(True)}
def md(s): return {"cell_type":"markdown","metadata":{},"source":s.strip("\n").splitlines(True)}
cells=[
md("""# Buat gambar dataset gaya komik (SDXL)
Accelerator = GPU, Internet = On. Prompt diambil dari GitHub (lavai-rg/komik-benian-lora).
Gambar disimpan ke `/kaggle/working/images` dan di-zip ke `images.zip`.
Atur LIMIT di sel kedua (40 untuk uji coba, None untuk semua). Bisa dijalankan ulang: gambar yang sudah ada dilewati."""),
code("""
!pip install -q diffusers transformers accelerate safetensors
"""),
code("""
import csv, glob, os, torch, zipfile
from diffusers import StableDiffusionXLPipeline, AutoencoderKL

import urllib.request
URL = 'https://raw.githubusercontent.com/lavai-rg/komik-benian-lora/main/prompts.csv'
CSV = '/kaggle/working/prompts.csv'
urllib.request.urlretrieve(URL, CSV)
LIMIT = 40  # jumlah gambar yang dibuat; None = semua prompt
rows = list(csv.DictReader(open(CSV, encoding='utf-8')))
if LIMIT is not None and LIMIT < len(rows):
    # ambil prompt yang tersebar merata agar semua jenis subjek terwakili
    rows = [rows[int(i * len(rows) / LIMIT)] for i in range(LIMIT)]
print(len(rows), 'prompt dari', CSV)

# VAE fp16-fix mencegah gambar hitam/NaN pada fp16
vae = AutoencoderKL.from_pretrained('madebyollin/sdxl-vae-fp16-fix', torch_dtype=torch.float16)
pipe = StableDiffusionXLPipeline.from_pretrained(
    'stabilityai/stable-diffusion-xl-base-1.0', vae=vae,
    torch_dtype=torch.float16, variant='fp16', use_safetensors=True).to('cuda')
pipe.enable_attention_slicing()
"""),
code("""
OUT = '/kaggle/working/images'; os.makedirs(OUT, exist_ok=True)
NEG = 'photograph, photo, 3d render, text, watermark, signature, border, frame, torn paper, blurry, lowres'
for i, r in enumerate(rows):
    dst = f"{OUT}/{r['id']}.png"
    if os.path.exists(dst):
        continue
    g = torch.Generator('cuda').manual_seed(1000 + i)
    img = pipe(prompt=r['prompt'], negative_prompt=NEG, num_inference_steps=30,
               guidance_scale=6.5, width=1024, height=1024, generator=g).images[0]
    img.save(dst)
    print('ok', r['id'], flush=True)
"""),
code("""
with zipfile.ZipFile('/kaggle/working/images.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for p in sorted(glob.glob(OUT + '/*.png')):
        z.write(p, os.path.basename(p))
print(len(glob.glob(OUT + '/*.png')), 'gambar -> images.zip')
"""),
]
nb={"cells":cells,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"}},"nbformat":4,"nbformat_minor":5}
json.dump(nb,open("kaggle/gen/gen_images.ipynb","w"),indent=1)
