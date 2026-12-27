# SayurVision

**Perbandingan Kinerja CNN dan MobileNetV2 pada Klasifikasi Lima Jenis Sayuran Berbasis Citra Digital dengan Visualisasi Grad-CAM**

Javier Bhagawanta · **202310370311314**  
Praktikum Pembelajaran Mesin · Universitas Muhammadiyah Malang

Pengguna mengunggah foto brokoli, wortel, mentimun, kentang atau tomat. Penyaring memutuskan apakah input diteruskan; CNN Scratch dan MobileNetV2 kemudian menampilkan probabilitas lima kelas dan Grad-CAM. Training dilakukan di Colab; aplikasi menjalankan inferensi.

## Tautan proyek

| Keperluan | Status |
|---|---|
| Repository GitHub Javier | [JavierBhagawanta/UAP_Pembelajaran_Mesin](https://github.com/JavierBhagawanta/UAP_Pembelajaran_Mesin) |
| Live demo Railway | [Buka SayurVision](https://sayurvision-javier-production.up.railway.app/) |
| Sumber dataset | [Vegetable Image Dataset — misrakahmed](https://www.kaggle.com/datasets/misrakahmed/vegetable-image-dataset) |

Deployment Railway berhasil; uji publik terbatas ditunjukkan melalui screenshot pengguna pada 27 Desember 2026. Pengisian spreadsheet dan pengecekan mobile/unduh CSV belum dikonfirmasi. [Checklist pengumpulan](docs/PENGUMPULAN.md) masih perlu diperbarui mengikuti status terbaru.

## Dataset dan audit

Sumber berisi 21.000 citra / 15 kategori. Dipilih lima kelas, subset awal 7.000 citra; satu duplikat piksel identik pada train tomat dihapus.

| Kelas | Train | Validation | Test | Total bersih |
|---|---:|---:|---:|---:|
| Brokoli | 1.000 | 200 | 200 | 1.400 |
| Wortel | 1.000 | 200 | 200 | 1.400 |
| Mentimun | 1.000 | 200 | 200 | 1.400 |
| Kentang | 1.000 | 200 | 200 | 1.400 |
| Tomat | 999 | 200 | 200 | 1.399 |
| **Total** | **4.999** | **1.000** | **1.000** | **6.999** |

Split bawaan dipertahankan, tanpa augmentasi. Tidak ditemukan citra rusak atau grup hash piksel identik lintas split pada subset. Audit hash tidak mencakup seluruh near-duplicate. Bukti: [audit](artifacts/audit_summary.json), [manifest](artifacts/dataset_bersih.csv).

![Distribusi dataset](artifacts/distribusi_dataset.png)

## Model dan hasil eksperimen

Input klasifikasi RGB 160 × 160, resize bilinear TensorFlow, normalisasi dalam model. Batch 32, seed 42, checkpoint dipilih berdasarkan validation loss.

- **CNN Scratch:** Conv2D 32/64/128 dan pooling, Global Average Pooling, Dense 128, dropout 0,3, softmax lima kelas. Normalisasi 0–1; Adam LR 0,001. Training 20 epoch, checkpoint epoch 18.
- **MobileNetV2:** backbone ImageNet, Dense 128, dropout 0,3 dan softmax. Normalisasi −1 sampai 1. Head training 12 epoch (terbaik 11), fine-tuning 30 layer terakhir dengan BatchNormalization beku dan LR 0,00001; berhenti setelah 7 epoch, checkpoint fine-tuning epoch 3.
- Test set sama: 1.000 citra, 200 per kelas.

| Model | Accuracy | Precision macro | Recall macro | Macro-F1 | Parameter |
|---|---:|---:|---:|---:|---:|
| CNN Scratch | 99,0000% | 99,0081% | 99,0000% | 98,9976% | 110405 |
| MobileNetV2 | 100,0000% | 100,0000% | 100,0000% | 100,0000% | 2422597 |

Sumber: [hasil evaluasi](artifacts/hasil_evaluasi.csv), [riwayat training](artifacts/ringkasan_training.csv).
CNN benar 990/1.000; MobileNetV2 benar 1.000/1.000. Selisih accuracy 1 poin persentase dan Macro-F1 sekitar 1,0024 poin persentase. CNN lebih ringan (110.405 parameter); MobileNetV2 memperoleh metrik lebih tinggi pada test ini. Ukuran model masing-masing sekitar 0,465 MiB dan 9,809 MiB, berbeda dari penggunaan RAM inferensi.

![Perbandingan model](artifacts/perbandingan_model.png)
![Confusion matrix](artifacts/confusion_matrix_perbandingan.png)
![Riwayat training](artifacts/grafik_training.png)
![Grad-CAM](artifacts/gradcam_perbandingan.png)

Grad-CAM menunjukkan kontribusi positif relatif area terhadap logit kelas prediksi, bukan segmentasi atau bukti kausal. Penelitian memakai satu seed, belum evaluasi eksternal independen, dan audit near-duplicate terbatas. Confidence tinggi tidak menjamin benar.

## Penyaring input dan observasi foto

Validator fitur tambahan terpisah, bukan model pembanding ketiga. MobileNetV2 alpha 0,5 dengan backbone beku, Dense 128 dan sigmoid; checkpoint epoch 10. Negatif meliputi sayuran non-target dan CIFAR-100. Preprocessing validator: EXIF transpose, RGB, resize bilinear PIL; rescaling dalam model.

Ambang awal 0,9931128621101379 dipilih dari validation. Ambang aktif **0,50** adalah penyesuaian manual setelah pengamatan foto lokal, tanpa training ulang; bukan kalibrasi independen.

| Kelompok pada threshold 50% | Keputusan benar |
|---|---:|
| Test target diterima | 1.000/1.000 (100%) |
| Test sayuran non-target dikenal ditolak | 1.597/1.600 (99,8125%) |
| Test CIFAR dikenal ditolak | 800/800 (100%) |
| Accuracy gate test | 3.397/3.400 (99,9118%) |
| Challenge sayuran asing ditolak | 249/400 (62,25%) |
| Challenge CIFAR asing ditolak | 400/400 (100%) |

Kriteria review awal penolakan sayuran challenge minimum 80% **tidak terpenuhi** pada threshold 50%. CIFAR 32 × 32 yang diperbesar dapat menimbulkan bias sumber. Accuracy gate bukan akurasi sistem end-to-end.

Pengamatan screenshot pengguna, bukan test independen:
- [Putaran awal](artifacts/validator/uji_manual_threshold50.csv): target diterima 6/6, empat foto non-sayuran ditolak; satu cabai diterima.
- [Putaran lanjutan](artifacts/validator/uji_manual_lanjutan_threshold50.csv): target diterima 6/8; non-target ditolak 5/7. Dua target ditolak, satu cabai dan satu motor diterima. Pada enam target yang lolos, CNN benar 3/6 dan MobileNetV2 benar 6/6.
- Sebagian foto diulang dari putaran awal. Skor disalin dari tampilan dibulatkan; duplikasi/aspek sumber terhadap dataset tidak diverifikasi. Jangan menjumlahkan putaran sebagai sampel independen atau menyebutnya akurasi populasi.

## Teknologi dan fitur

React 19 + Vite 6, CSS/Tailwind; Flask; TensorFlow/Keras; PDM. Dashboard Professional V2 berisi ringkasan, klasifikasi, evaluasi, dataset, metode, pilihan kelas, sidebar ringkas dan sumber dataset.

Upload JPEG/PNG/WEBP maksimum 10 MB dan 20 megapiksel. Foto diproses dalam memori; aplikasi tidak menulis upload sebagai dataset. Host dapat mencatat metadata permintaan. Jika ditolak, kedua classifier tidak dijalankan. Error inferensi tidak ditampilkan sebagai prediksi sukses.

## Menjalankan lokal

Python **3.12**, Node.js 22, npm dan PDM. Di laptop Javier Python global 3.13 menjalankan CLI PDM; environment proyek tetap Python 3.12.

Buka folder yang langsung berisi app.py, pyproject.toml, artifacts dan frontend.

Instalasi awal, dari folder proyek:
~~~powershell
py -3.13 -m pdm use 3.12
py -3.13 -m pdm install
py -3.13 -m pdm run check_artifacts
py -3.13 -m pdm run python verify_validator.py --artifacts-only
~~~
Jika PDM tersedia sebagai perintah mandiri, gunakan pdm sebagai pengganti py -3.13 -m pdm.

Terminal backend:
~~~powershell
py -3.13 -m pdm run api
~~~
Terminal frontend baru, dari folder proyek:
~~~powershell
cd frontend
npm install
npm run build
npm run dev
~~~
Tidak perlu install ulang bila dependensi sudah ada dan tidak berubah. Buka http://127.0.0.1:5173/; biarkan dua terminal berjalan. Backend port 8000. package.json berada di frontend, bukan folder utama.

Pemeriksaan, dari folder proyek:
~~~powershell
py -3.13 -m pdm run check_api
py -3.13 -m pdm run check
py -3.13 -m pdm run python verify_validator.py
py -3.13 -m pdm run python measure_memory.py
~~~

check_api memakai stub untuk menguji kontrak dan sengaja menghasilkan log RuntimeError: test error; hasil akhir harus PASS. check dan verify_validator tanpa flag memuat model asli. Alat RAM memakai inferensi aktual dan menulis memory_report.json.

## Deployment dan struktur

Aplikasi telah dideploy ke **Railway** melalui repository GitHub. Docker membangun React dan Flask/Gunicorn menyajikan frontend serta API dalam satu layanan. Dockerfile menyertakan validator.py dan ketiga bobot model. Health /api/health bukan pengujian inferensi.

- Live demo: https://sayurvision-javier-production.up.railway.app/
- Railway menampilkan status Deployment successful / Active pada screenshot pengguna.
- Pengukuran proses lokal Windows yang dikirim pengguna: peak **437,62 MiB**, setelah 10 permintaan berurutan pada lima foto contoh dengan model asli dan Grad-CAM. Ini bukan total RAM container Linux atau pengujian beban bersamaan.
- Uji publik yang terlihat: foto kentang diterima, CNN memprediksi Kentang (99,90%) dan MobileNetV2 Kentang (100,00%); tombol Input/Grad-CAM menampilkan kedua visual. Satu foto kucing ditolak dengan skor tampilan 0,00%.
- Halaman Beranda, Evaluasi, Dataset, dan Metode tampil pada screenshot URL publik. Uji ini terbatas, bukan evaluasi akurasi eksternal.
- Akun Railway saat deployment menggunakan Trial. Pantau batas resource, kredit dan status layanan pada dashboard; keberhasilan Trial tidak menjamin kecocokan atau ketersediaan jangka panjang paket Free.

File render.yaml dan [panduan deployment awal](docs/DEPLOYMENT.md) disimpan sebagai alternatif konfigurasi Render, **bukan host aktif**. Upaya Render dihentikan pada tahap penambahan kartu; tidak ada klaim deployment Render berhasil.

| Lokasi | Isi |
|---|---|
| app.py / core.py / validator.py | API, klasifikasi/Grad-CAM, gate |
| frontend | React, JSON metrik, foto contoh, grafik |
| artifacts | Bobot, audit, konfigurasi, prediksi, evaluasi |
| notebooks | Training klasifikasi, training validator, replay threshold |
| docs | Deployment, pengumpulan, demo, verifikasi |

Dataset gambar penuh tidak disertakan; sumber, manifest dan contoh tersedia.

## Status verifikasi

Artefak test, matriks, Macro-F1, manifest dan metadata validator telah dihitung ulang dan cocok. Pengguna melaporkan halaman lokal aman dan Input/Grad-CAM stabil.

| Pemeriksaan | Status / bukti |
|---|---|
| Konsistensi artefak model dan metrik | Lolos pemeriksaan artefak |
| Inferensi lokal dan RAM proses | Output terminal pengguna; peak 437,62 MiB |
| Deployment Railway | Active / deployment successful pada screenshot |
| Prediksi kentang dan Grad-CAM di URL publik | Berhasil pada contoh yang ditunjukkan pengguna |
| Penolakan satu foto kucing di URL publik | Berhasil pada contoh yang ditunjukkan pengguna |
| Tampilan halaman utama | Screenshot publik Beranda, Evaluasi, Dataset, Metode tersedia |
| Unduh CSV, tampilan HP, pengujian beban dan ketersediaan jangka panjang | Belum dikonfirmasi |
| Spreadsheet pengumpulan | Belum dikonfirmasi |

Bukti runtime dan tampilan publik di atas berasal dari pengguna, bukan pengujian browser independen oleh penyusun README. Catatan verifikasi/pengumpulan dalam folder docs merupakan catatan tahap persiapan dan akan diselaraskan sesudah langkah README ini.

[Hasil pemeriksaan](docs/VERIFIKASI.md) · [Panduan demo](docs/DEMO.md) · [Pengumpulan](docs/PENGUMPULAN.md)

