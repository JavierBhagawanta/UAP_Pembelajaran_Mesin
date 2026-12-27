# Artefak UAP — Klasifikasi Lima Jenis Sayuran

Javier Bhagawanta — 202310370311314

Sumber: https://www.kaggle.com/datasets/misrakahmed/vegetable-image-dataset

Input model: RGB, 160×160, nilai 0–255; preprocessing skala sudah ada di model.
Label dibaca dari class_names.json. Grad-CAM menggunakan metadata layer dalam model_metadata.json.
Jalankan inference dengan training=False; tidak perlu training ulang.

## Hasil aktual

CNN: 20 epoch; checkpoint epoch 18.
MobileNetV2: head 12 epoch dan fine-tuning 7 epoch.
Checkpoint MobileNetV2 yang dipilih oleh validation loss: mobilenet_finetune (loss 0.0000).
Selisih Macro-F1 (MobileNetV2 - CNN): +1.00 poin persentase.
Accuracy tertinggi: MobileNetV2 (100.00%).
Macro F1 tertinggi: MobileNetV2 (100.00%).
CNN Scratch: F1 terendah Tomato (97.72%).
  Kesalahan paling sering: Tomato → Cucumber (5 gambar).
MobileNetV2: F1 terendah Broccoli, Carrot, Cucumber, Potato, Tomato (100.00%).
  Tidak ada salah klasifikasi pada test set ini.
Batasan: satu seed; satu dataset/split; audit hanya mendeteksi gambar piksel identik, bukan seluruh near-duplicate.
Performa test tidak menjamin hasil identik pada foto lapangan atau kelas di luar lima kelas.

## Status
Notebook eksperimen saja. Website, repository GitHub, README final, dan tautan live demo belum dibuat.
