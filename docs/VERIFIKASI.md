# Pemeriksaan paket final — 27 Desember 2026

## Dijalankan ulang oleh penyusun
- verify_artifacts.py: 6.999 hash citra unik; split cocok; test 1.000 dan 200 per kelas; probabilitas, prediksi, confusion matrix, accuracy, precision/recall macro dan Macro-F1 cocok.
- verify_validator.py --artifacts-only: SHA256 model, metadata, 7.600 skor tersimpan, seluruh kelompok dan ringkasan frontend cocok.
- Metrik JSON dashboard cocok dengan CSV hasil_evaluasi.
- Tiga file bobot byte-identik dengan baseline pengguna; tidak dilatih ulang.
- Frontend App.js identik dengan Professional V2 yang diuji pengguna; sintaks JavaScript lolos.
- Seluruh file Python lolos compile.
- Tautan relatif README menuju file yang tersedia.
- CSV uji manual lanjutan cocok dengan screenshot: target 6/8 diterima; non-target 5/7 ditolak; classifier pada target lolos CNN 3/6, MobileNetV2 6/6. Sebagian foto diulang, bukan test independen.
- Dockerfile menyalin app.py, core.py dan validator.py beserta artefak yang diperlukan.
- measure_memory.py --help berjalan; tidak memerlukan instalasi tambahan selain dependensi proyek untuk pengukuran aktual.
- Ukuran file individual paket di bawah 25 MB.

## Dilaporkan pengguna
Validator dan API sebelumnya PASS; seluruh halaman lokal aman; Input/Grad-CAM tidak menggeser tata letak. Ini laporan pengguna, bukan pengujian browser ulang oleh penyusun.

## Belum dijalankan di lingkungan penyusun
TensorFlow dan Flask tidak terpasang, sehingga inferensi baru, peak RAM dan tes API aktual belum dijalankan. Docker/Node dependency build belum tersedia untuk menguji image produksi. Tidak ada hasil memory_report.json atau URL publik yang diklaim.

Kecocokan tier gratis belum terbukti. Konfigurasi Render perlu diuji pada host, khususnya permintaan prediksi pertama karena model diload secara lazy.
