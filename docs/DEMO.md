# Panduan demo dan tanya jawab

Latihan sekitar 5–7 menit bila asisten tidak memberi durasi lain. Panduan UAP yang diperiksa meminta demonstrasi kepada asisten; dokumen ini tidak menambahkan kewajiban video.

## Alur dan teks penjelasan
**Beranda**
“SayurVision membandingkan CNN Scratch dan MobileNetV2 pada lima jenis sayuran. Data bersih berjumlah 6.999 citra. Angka akurasi dashboard berasal dari test set, bukan jaminan setiap foto baru benar.”

**Dataset**
“Dataset dari Vegetable Image Dataset Kaggle. Saya memilih brokoli, wortel, mentimun, kentang dan tomat. Dari 7.000 gambar subset, satu duplikat train tomat dihapus. Split akhirnya 4.999 train, 1.000 validation, 1.000 test. Tiap kelas test berisi 200 gambar. Split bawaan dipertahankan dan tanpa augmentasi. Audit hash belum mendeteksi semua gambar hampir identik.”

**Metode**
“Input RGB ukuran 160 kali 160. CNN dilatih dari bobot acak; MobileNetV2 memakai bobot ImageNet, head training lalu fine-tuning. Checkpoint dipilih dari validation loss, bukan dari test.”

**Evaluasi**
“CNN benar 990 dari 1.000 citra, akurasi 99 persen. MobileNetV2 benar pada 1.000 citra test. Macro-F1 CNN sekitar 98,9976 persen dan MobileNetV2 100 persen. CNN lebih sedikit parameter, sedangkan MobileNetV2 lebih baik pada test eksperimen ini. Hasil memakai satu seed.”

Buka confusion matrix: baris aktual, kolom prediksi, diagonal benar. Buka grafik training: jelaskan train/validation accuracy dan loss; checkpoint val_loss tidak selalu epoch terakhir.

**Klasifikasi**
Unggah satu foto, klik Validasi & prediksi.
“Validator terlebih dahulu memeriksa foto. Jika lolos, kedua classifier memproses foto yang sama. Tombol Input dan Grad-CAM mengganti visual yang dilihat. Warna hangat menunjukkan kontribusi positif relatif terhadap kelas prediksi; bukan segmentasi atau jaminan benar.”

**Batasan**
“Ambang validator 50 persen disesuaikan manual untuk demo setelah pengamatan lokal. Penolakan challenge sayuran asing 62,25 persen, belum memenuhi target review awal 80 persen. Foto valid dapat ditolak, cabai atau motor dapat diterima. Pengembangan berikutnya memerlukan data negatif lebih beragam, kalibrasi terpisah dan evaluasi eksternal.”

Tampilkan juga contoh salah prediksi. Confidence tinggi tidak berarti pasti benar.
Jelaskan host/URL hanya setelah deployment benar-benar berhasil.

## Pertanyaan penting
1. Mengapa dua model? Membandingkan training dari awal dengan transfer learning pada test yang sama.
2. Mengapa MobileNetV2? Representasi pretraining ImageNet digunakan dan disesuaikan; hasilnya dibandingkan terhadap CNN.
3. Fungsi validation/test? Validation memilih checkpoint; test mengevaluasi model setelah pelatihan.
4. Macro-F1? F1 per kelas dirata-ratakan dengan bobot kelas sama.
5. Mengapa 100% belum sempurna? Hanya berlaku untuk split 1.000 citra penelitian, satu seed dan keterbatasan sumber.
6. Mengapa confidence 100% bisa salah? Softmax membandingkan lima kelas, bukan probabilitas kebenaran yang sudah terkalibrasi atau detektor semua objek.
7. Cabai disebut tomat? Input di luar kelas dapat salah diterima validator; classifier kemudian tetap memilih salah satu dari lima kelas.
8. Skor gate vs confidence? Gate memutuskan diteruskan/ditolak; classifier memilih kelas target.
9. Threshold 50%? Penyesuaian manual dengan trade-off yang dicatat, bukan ambang optimal terbukti.
10. React/Flask? React menampilkan UI dan mengirim foto; Flask menjalankan model/Grad-CAM dan mengembalikan JSON.
11. Upload melatih ulang? Tidak, bobot tersimpan dipakai inferensi dan upload tidak ditulis sebagai dataset.
12. Grad-CAM? Kontribusi positif relatif area citra terhadap logit kelas prediksi, bukan penjelasan kausal.

Lokal membutuhkan dua terminal. Pada konfigurasi Docker production, hasil build frontend dan API disajikan satu layanan.
