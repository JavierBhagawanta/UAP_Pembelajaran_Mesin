# SayurVision — React + Flask

**Javier Bhagawanta · 202310370311314 · Informatika, Universitas Muhammadiyah Malang**

## Revisi validator V1 — Threshold50 (26 Desember 2026)

Validator V1 dipertahankan. Hanya ambang keputusan diturunkan dari 0,9931128621101379 menjadi 0,50 melalui penyesuaian manual setelah pengamatan foto lokal. Tidak ada training ulang, perubahan bobot validator, CNN Scratch, MobileNetV2, Grad-CAM, atau evaluasi model klasifikasi utama. Skor sigmoid tersimpan dari 7.600 baris dipakai ulang; bukan inference baru atau kalibrasi independen.

| Kelompok | Awal 99,31% | Aktif 50% |
|---|---:|---:|
| Test: target diterima | 981/1000 (98,10%) | 1000/1000 (100,00%) |
| Test: sayuran lain dikenal ditolak | 1599/1600 (99,94%) | 1597/1600 (99,81%) |
| Test: CIFAR-100 dikenal ditolak | 800/800 (100%) | 800/800 (100%) |
| Test: accuracy gate | 3380/3400 (99,41%) | 3397/3400 (99,91%) |
| Challenge: sayuran asing ditolak | 339/400 (84,75%) | 249/400 (62,25%) |
| Challenge: CIFAR-100 asing ditolak | 400/400 (100%) | 400/400 (100%) |

Ambang baru **tidak memenuhi** target review awal minimum penolakan sayuran challenge 80%; Capsicum ditolak 80/200 (40%), Pumpkin 169/200 (84,5%). Ini trade-off yang diterima untuk demonstrasi lokal, bukan klaim kesiapan produksi. Accuracy gate tidak sama dengan akurasi sistem end-to-end. Review historis dan metadata awal tetap disimpan.

Observasi manual dari screenshot pengguna (tanggal 26 Desember 2026, skor dibulatkan, bukan data test independen): 6/6 foto kelas target lolos; CNN Scratch benar 1/6 dan MobileNetV2 benar 6/6. Empat foto non-sayuran ditolak; satu foto cabai diterima dan diklasifikasikan salah sebagai tomat oleh kedua model. Ini sampel kecil, sebagian foto digunakan untuk pemilihan threshold, dan asal/duplikasi dengan dataset tidak diverifikasi. Tidak membuktikan semua foto non-sayuran akan ditolak. Rincian: `artifacts/validator/uji_manual_threshold50.csv`.

Notebook training V1 tetap historis. Notebook tambahan `notebooks/UAP_SayurVision_Validator_V1_Threshold50_Javier.ipynb` mereproduksi perhitungan dari skor tersimpan. Tidak perlu menjalankan Colab untuk pemakaian web. `recompute_validator_threshold50.py` dapat meregenerasi bukti dan ringkasan frontend setelah patch dipasang. Verifikasi dengan `py -3.13 -m pdm run python verify_validator.py` dan `py -3.13 -m pdm run check_api`.

## Deskripsi

Perbandingan Kinerja CNN dan MobileNetV2 pada Klasifikasi Lima Jenis Sayuran Berbasis Citra Digital dengan Visualisasi Grad-CAM.

SayurVision adalah aplikasi web akademik untuk mengklasifikasikan brokoli, wortel, mentimun, kentang, dan tomat. Model CNN Scratch dan MobileNetV2 hasil eksperimen Colab menerima foto yang sama, menghasilkan probabilitas lima kelas dan visualisasi Grad-CAM. React + Tailwind/CSS membangun antarmuka; Flask menyediakan API prediksi. Tidak ada training ulang saat aplikasi digunakan. Proyek ini terpisah dari versi Streamlit lama.

## Ketentuan UAP

- 6.999 gambar valid, lima kelas: memenuhi minimum 5.000 citra dan tiga kelas.
- Dataset sumber: [Kaggle Vegetable Image Dataset — misrakahmed](https://www.kaggle.com/datasets/misrakahmed/vegetable-image-dataset).
- Dua model deep learning yang berbeda: CNN Scratch dan MobileNetV2.
- Evaluasi accuracy, precision, recall, Macro-F1, confusion matrix, training history.
- Custom web responsif, Flask, upload foto interaktif, Grad-CAM.
- PDM sebagai pengelola dependensi Python.
- Repository GitHub dan URL live demo masih harus diselesaikan sebelum pengumpulan. UAP.pdf (versi 2.2, Agustus 2026, hlm. 4–7) juga meminta dokumentasi, penjelasan eksperimen kepada asisten, dan pencantuman tautan di spreadsheet.

## Instalasi Windows (VS Code)

**Jangan menimpa proyek Streamlit lama.** Ekstrak ZIP dan buka folder `UAP_SayurVision_React_Javier` yang langsung berisi `app.py` dan folder `frontend`.

Pastikan Python global 3.13 + PDM, Python 3.12 untuk environment, dan Node.js 22 (disarankan) tersedia.

### Pilihan A — standard, environment baru (PDM, disarankan untuk repository)

Terminal 1 (folder utama, bukan folder frontend):

```powershell
py -3.13 -m pdm --version
py -3.13 -m pdm use 3.12
$env:PDM_REQUEST_TIMEOUT = "300"
py -3.13 -m pdm install
py -3.13 -m pdm run check_artifacts
py -3.13 -m pdm run python verify_validator.py
py -3.13 -m pdm run check_api
py -3.13 -m pdm run check
py -3.13 -m pdm run api
```

Server Flask berjalan di http://127.0.0.1:8000. Biarkan terminal ini terbuka. Instalasi TensorFlow cukup besar; tidak perlu training ulang. Pemeriksaan check_api memakai prediksi tiruan khusus pengujian kontrak; check memuat bobot asli.

### Pilihan B — gunakan kembali Python environment UAP Streamlit yang sebelumnya sudah bekerja

Pilih salah satu A atau B. Jika lokasi proyek lama masih sama, jalankan dari folder utama **proyek React**:

```powershell
$oldPython = "C:\Praktikum Pembelajaran Mesin\UAP Pembelajaran Mesin\UAP_SayurVision_Javier\UAP_Sayuran_Javier\.venv\Scripts\python.exe"
Test-Path $oldPython
py -3.13 -m pip --python "$oldPython" install -r requirements-web.txt
& "$oldPython" verify_models.py
& "$oldPython" verify_api.py
& "$oldPython" -m flask --app app run --host 127.0.0.1 --port 8000
```

Jika Test-Path mengembalikan False, sesuaikan lokasi lama atau gunakan A. B memasang Flask pada environment lama (bukan mengganti bobot/Streamlit). Flask sudah digunakan pada modul 6. Jangan gunakan B jika ingin menjaga environment lama sepenuhnya tanpa perubahan; gunakan A.

### Terminal 2 — React

Klik + di terminal VS Code. Pastikan terminal dimulai dari folder utama proyek React.

```powershell
node --version
npm --version
cd frontend
npm install
npm run dev
```

Buka http://127.0.0.1:5173. Flask harus berjalan di terminal 1. Vite mem-proxy /api ke Flask pada port 8000 sehingga tidak perlu CORS. Jika port 8000 atau 5173 sudah dipakai, hentikan server lama terlebih dahulu. Jika npm di PowerShell diblokir execution policy, jalankan npm.cmd sebagai pengganti npm. Jika Node belum terpasang, install Node.js LTS dari https://nodejs.org/ kemudian buka ulang VS Code.

Untuk penggunaan berikutnya: jalankan terminal 1 (perintah Flask terakhir sesuai pilihan A/B) dan terminal 2 (cd frontend lalu npm run dev). Tidak perlu install ulang.

### Build untuk satu server

Terminal 2:

```powershell
cd frontend
npm run build
```

Setelah build, Flask pada terminal 1 juga melayani antarmuka dari http://127.0.0.1:8000 (tanpa server Vite). Pengembangan biasa tetap menggunakan port 5173.

## Cara menggunakan aplikasi

1. Beranda: katalog lima kelas berupa crop foto asli dari montage training, ringkasan skor test.
2. Klasifikasi: unggah JPG/PNG/WEBP (hingga 10 MB, 20 megapiksel) atau pilih contoh training, klik Validasi & prediksi.
3. Lihat status penyaringan. Jika lolos, lihat probabilitas semua kelas, confidence, perbandingan hasil dan klik Input/Grad-CAM. Contoh training hanya untuk demonstrasi, bukan evaluasi independen.
4. Evaluasi: metrik, confusion matrix, classification report, grafik training, Grad-CAM test, CSV.
   Tab Validasi input menampilkan evaluasi terpisah validator.
5. Dataset: distribusi data train/validation/test dan hasil audit.
6. Metode: alur, arsitektur model dan konfigurasi eksperimen.

## Dataset

Dari 21.000 gambar dan 15 kelas, digunakan 7.000 gambar dari lima kelas. Audit SHA-256 piksel RGB: 0 gambar rusak, 1 salinan duplikat Tomato di train, 0 grup duplikat identik antar-split, 0 konflik label. Satu salinan dihapus. Audit tidak menjamin deteksi near-duplicate.

| Kelas | Train | Validation | Test |
|---|---:|---:|---:|
| Broccoli | 1000 | 200 | 200 |
| Carrot | 1000 | 200 | 200 |
| Cucumber | 1000 | 200 | 200 |
| Potato | 1000 | 200 | 200 |
| Tomato | 999 | 200 | 200 |
| Total | 4999 | 1000 | 1000 |

Data asli cukup, sehingga tidak ada augmentasi tambahan.

![Distribusi](artifacts/distribusi_dataset.png)

## Model dan hasil aktual

- CNN Scratch: Conv2D 32, 64, 128; max pooling; global average pooling; Dense 128, dropout 0,3, softmax 5 kelas. Adam LR 0,001. 20 epoch, checkpoint epoch 18.
- MobileNetV2: backbone ImageNet; classifier head 12 epoch (checkpoint head epoch 11), fine-tuning 7 epoch dari maksimal 8, LR 0,00001, 30 layer terakhir, BatchNormalization tetap dibekukan. Checkpoint fine-tuning epoch 3.
- Input RGB 160×160; batch 32; seed 42; early stopping patience 4; checkpoint val_loss, test tidak dipakai untuk pemilihan.

| Model | Accuracy | Precision macro | Recall macro | Macro-F1 |
|---|---:|---:|---:|---:|
| CNN Scratch | 99,00% | 99,01% | 99,00% | 99,00% |
| MobileNetV2 | 100,00% | 100,00% | 100,00% | 100,00% |

1.000 sampel test (200/kelas). CNN salah 10 citra (paling banyak Tomato → Cucumber, 5). MobileNetV2 unggul sekitar 1,00 poin persentase Macro-F1 dan lebih besar (9,81 MiB vs 0,47 MiB). Hasil 100% terbatas pada test set ini. Tidak ada uji eksternal, hanya satu seed, dan near-duplicate belum diaudit.

![Perbandingan](artifacts/perbandingan_model.png)
![Confusion matrix](artifacts/confusion_matrix_perbandingan.png)
![Training](artifacts/grafik_training.png)
![Grad-CAM](artifacts/gradcam_perbandingan.png)

Grad-CAM dihitung dari logit kelas prediksi dan feature map model masing-masing, bukan segmentasi atau bukti kausal. Confidence probabilitas input, bukan accuracy test. Model pembanding bersifat closed-set. Pada aplikasi revisi, validator menolak skor valid di bawah threshold; gambar asing yang lolos masih dipetakan ke salah satu kelas.

## Struktur dan API

```
app.py                      Flask: /api/health, /api/predict, static frontend build
core.py                     Engine asli Keras + Grad-CAM
artifacts/                  Model asli, metadata, metrik, audit, gambar
notebooks/                  Notebook Colab hasil eksekusi
frontend/
  src/App.js                React components, navigation, fetch and interaction
  src/styles.css            Desain responsif, Tailwind utilities dan CSS khusus
  src/experiment.json        Data tampilan dari artefak eksperimen
  public/specimens/          Crop contoh training dari montage asli
  public/figures/            Grafik evaluasi aktual dan CSV
generate_frontend_data.py    Regenerasi data tampilan (tanpa training)
verify_artifacts.py          Rekalkulasi metrik dan konsistensi model
validator.py                Penyaring biner sebelum prediksi
artifacts/validator/        Bobot, threshold dan bukti aktual validator
verify_validator.py         Verifikasi bukti dan smoke test bobot validator
verify_models.py             Smoke test bobot nyata
verify_api.py                Smoke test kontrak endpoint dengan stub khusus tes
Dockerfile                  Build React dan server Flask/Gunicorn satu layanan
```

POST /api/predict multipart form dengan field image menghasilkan validation (accepted, score, threshold) dan models. Foto ditolak menghasilkan HTTP 200 dengan models kosong, tanpa memanggil dua model klasifikasi. Foto diterima menghasilkan dua hasil lengkap. Kegagalan validator menghasilkan error, bukan melewati tahap penyaringan. Backend membatasi file, memvalidasi format dan memuat model secara lazy. Tidak menyimpan unggahan ke disk sebagai bagian aplikasi (server dapat menggunakan penyimpanan sementara internal selama upload). Tidak menggunakan layanan AI pihak ketiga atau prediksi palsu.

## Deployment dan pengumpulan

**Live demo: belum dipublikasikan.**
Buat GitHub repository baru dan commit source, artefak serta notebook sesuai modul; jangan commit .venv, node_modules, file rahasia atau dataset ZIP 535 MB. Setelah build/instalasi lokal berhasil, deploy dengan Dockerfile pada host yang mendukung container Python/TensorFlow CPU dengan RAM dan timeout memadai. Host harus mengizinkan model sekitar 10 MiB dan dependencies TensorFlow yang jauh lebih besar. Dockerfile menjalankan frontend build dan Flask via Gunicorn di satu origin; port mengikuti variabel PORT atau 8000. Paket tidak menjamin tier hosting gratis mencukupi.
Pastikan foto eksternal diuji secara lokal dan keputusan penyaring ditinjau sebelum deployment. Setelah deployment, uji upload, Grad-CAM, navigasi, dan versi mobile menggunakan URL publik. Masukkan URL aktual ke README lalu kumpulkan tautan repository + live demo. Jangan menyatakan sudah online sebelum diuji.

## Status verifikasi

Artifact verifier mengonfirmasi nilai metrik dari prediksi test dan konsistensi bobot. Kode Python dan JS telah dicek sintaks. React/npm, Flask dan TensorFlow tidak tersedia di lingkungan pembuatan paket, sehingga build npm, runtime Flask aktual, render browser dan inferensi end-to-end harus diuji di laptop. Model yang sama sebelumnya sudah lolos uji Windows pengguna pada versi Streamlit.
