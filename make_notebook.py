import json
def code(s): return {"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":s.strip("\n").splitlines(True)}
def md(s): return {"cell_type":"markdown","metadata":{},"source":s.strip("\n").splitlines(True)}

cells=[
md("""# Latih LoRA gaya komik (SDXL) di Kaggle
Pengaturan notebook: Accelerator = GPU P100, Internet = On, tambahkan dataset `komik-dataset` lewat Add Data.
Belum diuji di sini. Jalankan sel satu per satu dan baca error-nya."""),
code("""
import glob, os, shutil
# Kaggle bisa membongkar zip dataset tanpa folder 05_komik, jadi gambar dicari di mana pun
# lalu disusun ulang ke folder kohya <repeats>_komik.
INPUT_DIR='/kaggle/input'
REPEATS=5
EXTS=('.png','.jpg','.jpeg','.webp')
print('Isi', INPUT_DIR, ':', sorted(os.listdir(INPUT_DIR)) if os.path.isdir(INPUT_DIR) else 'tidak ada')
imgs=sorted(p for p in glob.glob(INPUT_DIR+'/**/*', recursive=True)
            if p.lower().endswith(EXTS) and os.path.isfile(os.path.splitext(p)[0]+'.txt'))
assert imgs, 'Gambar dengan caption .txt tidak ditemukan di /kaggle/input. Cek Add Data.'
names=[os.path.basename(p) for p in imgs]
assert len(names)==len(set(names)), 'Ada nama gambar ganda di dataset.'
TRAIN_DIR='/tmp/train'
dst=f'{TRAIN_DIR}/{REPEATS:02d}_komik'
os.makedirs(dst, exist_ok=True)
for p in imgs:
    shutil.copy2(p, dst)
    shutil.copy2(os.path.splitext(p)[0]+'.txt', dst)
print('TRAIN_DIR =', TRAIN_DIR)
print(len(glob.glob(dst+'/*.txt')), 'file caption')
"""),
code("""
%cd /kaggle/working
!git clone --depth 1 https://github.com/kohya-ss/sd-scripts.git
%cd sd-scripts
!pip install -q -r requirements.txt
!pip install -q bitsandbytes
"""),
code("""
# Konfigurasi
OUTPUT_NAME='komik_benian_sdxl'
STEPS=2000          # naikkan jika gaya masih lemah
RES=768             # 1024 bisa kehabisan memori di P100; 768 lebih aman
DIM=32; ALPHA=16
LR='1e-4'
"""),
code("""
!accelerate launch --num_processes=1 --num_machines=1 --num_cpu_threads_per_process 2 sdxl_train_network.py \\
  --pretrained_model_name_or_path=stabilityai/stable-diffusion-xl-base-1.0 \\
  --train_data_dir={TRAIN_DIR} \\
  --output_dir=/kaggle/working/out --output_name={OUTPUT_NAME} \\
  --caption_extension=.txt --resolution={RES},{RES} \\
  --enable_bucket --min_bucket_reso=512 --max_bucket_reso=1024 \\
  --network_module=networks.lora --network_dim={DIM} --network_alpha={ALPHA} \\
  --network_train_unet_only \\
  --train_batch_size=1 --max_train_steps={STEPS} \\
  --learning_rate={LR} --lr_scheduler=cosine --optimizer_type=AdamW8bit \\
  --mixed_precision=fp16 --save_precision=fp16 --no_half_vae \\
  --gradient_checkpointing --cache_latents --cache_latents_to_disk \\
  --sdpa --save_model_as=safetensors \\
  --save_every_n_steps=500 --seed=42
"""),
code("""
# Perintah ! tidak menggagalkan notebook, jadi cek hasilnya di sini agar status run menjadi Error bila pelatihan gagal.
import os
FINAL=f'/kaggle/working/out/{OUTPUT_NAME}.safetensors'
assert os.path.isfile(FINAL), f'{FINAL} tidak ada: pelatihan gagal atau berhenti di tengah, lihat log sel di atas.'
!ls -lh /kaggle/working/out
!rm -rf /kaggle/working/sd-scripts  # jangan ikut output
# Unduh file .safetensors dari tab Output di panel kanan.
"""),
]
nb={"cells":cells,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"}},"nbformat":4,"nbformat_minor":5}
json.dump(nb,open("kaggle/train/kaggle_train_sdxl_lora.ipynb","w"),indent=1)
