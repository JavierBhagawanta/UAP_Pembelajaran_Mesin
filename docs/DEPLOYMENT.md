# Deployment React + Flask

Konfigurasi disiapkan; URL publik belum ada. Kandidat awal Render Free harus diuji kecocokan RAM-nya.

## Ukur RAM dahulu

Dari folder utama yang sudah memiliki environment berfungsi:
~~~powershell
py -3.13 -m pdm run python measure_memory.py
~~~
Kirim memory_report.json untuk ditinjau. Lima contoh training diproses dua putaran berurutan dengan model asli dan Grad-CAM dalam proses baru. Tidak ada prediksi simulasi.

Render Free menyediakan 512 MB. Jika peak proses saja >=512 MiB, tier itu tidak memadai. Jika di bawahnya, masih perlu ruang untuk container/runtime dan pengujian host. OS Working Set Windows dan RSS Linux tidak sepenuhnya sebanding. Pengukuran tidak mencakup concurrency atau semua resolusi foto; ukuran file model berbeda dari RAM.

## Uji Docker bila tersedia

~~~powershell
docker build -t sayurvision-javier .
docker run --rm -p 8000:8000 --name sayurvision-javier sayurvision-javier
~~~
Terminal lain: docker stats sayurvision-javier. Buka http://127.0.0.1:8000/ dan uji foto.

Docker menjalankan satu worker/satu thread Gunicorn, PORT host atau default 8000. Thread TensorFlow dibatasi untuk kandidat CPU kecil; verifikasi hasil aktual sesudah deployment.

## Render setelah GitHub siap

1. Masuk akun Render sendiri; hubungkan repository Javier.
2. New > Web Service, pilih repository, runtime Docker.
3. Jika Dockerfile di root, root directory kosong dan Dockerfile Path ./Dockerfile.
4. Pilih Free secara eksplisit. Jangan mengaktifkan upgrade berbayar tanpa keputusan pengguna.
5. Health check /api/health, start command dari Dockerfile.
6. Deploy, periksa log build/runtime. render.yaml berisi pengaturan setara untuk Blueprint.
7. Jika gagal, simpan log. Jika out-of-memory saat prediksi, jangan menganggap tier kecil cukup.
8. Gunakan URL yang benar-benar diberikan host; uji target, non-target, Grad-CAM, error file, navigasi, CSV dan mobile.

Model diload saat pertama dipakai. Status health sukses belum membuktikan inferensi berhasil.

Render Free tidur setelah 15 menit tanpa trafik. Permintaan berikutnya membutuhkan waktu aktif kembali; buka sebelum sesi demo dan tunggu siap.

## Sesudah online

Masukkan URL repository dan live demo nyata ke README dan PENGUMPULAN.md, rekam hasil uji publik, kemudian isi spreadsheet asisten. Jangan menandai selesai sebelum URL berhasil diuji.

Sumber resmi diperiksa 27 Desember 2026:
- https://render.com/docs/docker
- https://render.com/docs/blueprint-spec
- https://render.com/docs/free
- https://render.com/docs/compute-plans
