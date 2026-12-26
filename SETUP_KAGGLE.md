# Pengaturan Kaggle untuk LoRA gaya komik

Catatan: perintah di bawah belum diuji dengan akun Anda. Nama opsi CLI bisa berbeda antarversi, jadi cek `kaggle --help` bila ada error.

## 1. Akun dan token (sekali saja)
1. Daftar di kaggle.com, lalu verifikasi nomor telepon (Settings > Phone Verification). Ini wajib agar GPU aktif.
2. Settings > API > buat token baru.
3. Simpan token sebagai variabel lingkungan, jangan ditempel di chat atau commit ke git:
   - token model baru: `KAGGLE_API_TOKEN`
   - cara lama: `KAGGLE_USERNAME` dan `KAGGLE_KEY` (atau file `~/.kaggle/kaggle.json` dengan izin 600)
4. Pasang CLI: `pip install kaggle`

## 2. Ganti nama pengguna
Ganti `USERNAME_KAGGLE_ANDA` dengan username Anda di:
- `kaggle/gen/kernel-metadata.json`
- `kaggle/train/kernel-metadata.json`

Perintah cepat:
`sed -i 's/USERNAME_KAGGLE_ANDA/usernameanda/g' kaggle/*/*.json`

## 3. Buat gambar dataset (di GPU Kaggle)
Prompt diambil notebook langsung dari GitHub (`lavai-rg/komik-benian-lora`), jadi tidak perlu dataset prompt.

Lewat web, tanpa token:
1. Kaggle > Code > New Notebook > File > Import Notebook > tab GitHub, tempel URL repositori, pilih `kaggle/gen/gen_images.ipynb`.
2. Settings: Accelerator = GPU, Internet = On.
3. Run All. Unduh `images.zip` dari tab Output.

Lewat CLI (butuh token):
```
kaggle kernels push -p kaggle/gen
kaggle kernels status wadidoank/komik-benian-gen-images
kaggle kernels output wadidoank/komik-benian-gen-images -p hasil
```
Perkiraan waktu: 1 jam atau lebih untuk 100 gambar. Kalau sesi habis, jalankan ulang; gambar yang ada dilewati.

## 4. Kurasi
Unzip `images.zip`, lihat semua gambar, buang yang gayanya melenceng atau cacat.
Sisakan minimal 40. Nama file tidak boleh diubah (img_001.png dst.).

## 5. Susun dan unggah dataset pelatihan
```
python prepare_dataset.py --images hasil/images
```
Buat `komik-dataset/dataset-metadata.json` (id `USERNAME/komik-dataset`), lalu:
```
kaggle datasets create -p komik-dataset --dir-mode zip
```
Alternatif yang lebih pasti: unggah `komik-dataset.zip` lewat web (Datasets > New Dataset).

## 6. Latih LoRA
```
kaggle kernels push -p kaggle/train
kaggle kernels status USERNAME/komik-benian-sdxl-lora
kaggle kernels output USERNAME/komik-benian-sdxl-lora -p lora-hasil
```
Hasil: file `.safetensors` di `lora-hasil/out/`.

## Batas dan risiko
- Kuota GPU gratis sekitar 30 jam per minggu. Run yang gagal tetap memakai kuota.
- Sesi notebook maksimal 12 jam.
- Jangan membagikan token. Cabut token di Settings > API jika bocor.

## Alur untuk banyak buku (setelah LoRA jadi)
Satu LoRA dipakai untuk semua buku. Tiap buku hanya butuh satu file `books/<slug>/book.json`.

1. **Tambah buku.** Unggah ebook ke Kiro (atau salin `books/_template/book.json`). Kiro membaca ceritanya dan mengisi
   genre, suasana, palet warna, latar, dan 3 sampai 6 adegan visual, lalu menyimpan `books/<slug>/book.json`.
2. **Cek dan koreksi.** Periksa adegannya; ubah bila kurang pas.
3. **Dorong ke GitHub** supaya notebook Kaggle bisa membacanya.
4. **Unggah LoRA** (file `.safetensors`) sebagai dataset Kaggle `komik-lora` (sekali saja).
5. **Jalankan** `kaggle/covers/make_covers.ipynb` dengan `BOOKS = ['slug-1', 'slug-2', ...]`.
   Hasil: `covers.zip` berisi sampul jadi dan seni polos (tanpa teks) untuk tiap buku.
6. **Pilih varian terbaik** per buku. Untuk mengubah tata letak teks tanpa menjalankan GPU lagi:
   `python preview_layout.py art.png books/<slug>/book.json out.png`

Tes: `python -m unittest discover -s tests -t .` (butuh Pillow).
