# Status pengumpulan UAP
Javier Bhagawanta — 202310370311314

| Tahap | Status |
|---|---|
| README dan data | Disiapkan, artefak cocok |
| GitHub Javier | Menunggu repository tujuan |
| Deployment | Konfigurasi disiapkan; belum online |
| Tautan pengumpulan | Belum diisi |
| Demo | Panduan disiapkan; latihan belum dikonfirmasi |

Tautan aktual:
- GitHub: **belum tersedia**
- Live demo: **belum tersedia**
- Spreadsheet dari asisten: **belum tersedia**

Isi hanya URL nyata setelah langkah selesai.

## GitHub
Akun tujuan Javier. Nama repo yang disarankan: sayurvision-javier.
Buat repository kosong melalui https://github.com/new. Jangan tambahkan README otomatis karena paket sudah menyertakannya. Kirim tautan repository tujuan kepada pendamping.

Alternatif unggah: GitHub Desktop, pilih folder final sebagai repository lokal, commit dan Publish Repository ke akun Javier. Pastikan dapat diakses asisten.

Untuk Git di terminal, dari folder proyek BARU:
~~~powershell
git init -b main
git status
git add .
git diff --cached --stat
git commit -m "Prepare SayurVision UAP release"
$repoUrl = Read-Host "Tempel URL repository kosong milik Javier"
git remote add origin $repoUrl
git push -u origin main
~~~
Gunakan autentikasi/identitas Git sendiri. Jika folder sudah memiliki repo/remote, periksa git remote -v terlebih dulu. Jangan force push.

.gitignore harus ikut. .venv, node_modules, .env, kredensial dan dataset ZIP tidak diunggah. Model Keras dan notebook relevan disertakan.

## Sebelum demo
- [ ] Source, notebook, artefak, README di repository.
- [ ] URL publik dapat dibuka melalui browser lain.
- [ ] Prediksi dan Grad-CAM diuji pada URL publik.
- [ ] Tautan nyata masuk README dan spreadsheet.
- [ ] Batasan model dan uji manual dijelaskan.
- [ ] Latihan menjelaskan hasil dan menjawab pertanyaan asisten.
