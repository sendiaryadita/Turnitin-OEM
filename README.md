# AntiKopas

AntiKopas adalah aplikasi pemeriksaan **indikasi kemiripan** dokumen akademik. Hasil menampilkan sumber dan pasangan cuplikan untuk ditinjau manusia; cakupan indikasi bukan keputusan plagiarisme.

## Komponen

- Django REST API, autentikasi JWT, riwayat milik pengguna, unggah PDF/DOCX, laporan PDF dengan tautan bukti.
- React + Vite dengan tema terang/gelap dan pengaturan pengecualian kutipan (default aktif).
- Pencarian sumber akademik, embedding BGE-M3, dan Cross Encoder Academic V3 lokal. Kegagalan fatal satu provider aktif menghentikan pemeriksaan; hasil parsial tidak diterbitkan.
- Dokumen, hasil, dan laporan disimpan sementara selama dua jam. Jalankan pembersihan terjadwal di deployment.

## Persyaratan dan instalasi lokal

Siapkan Python yang kompatibel dengan `AntiKopas/requirements.txt`, Node.js yang kompatibel dengan Vite 8, akses Cloudflare BGE-M3, dan checkpoint lokal `AntiKopas/models/antikopas-cross-encoder-academic-v3` lengkap dengan tokenizer. Untuk produksi, ukur RAM, CPU, dan disk menggunakan beban nyata sebelum menentukan ukuran server. Checkpoint tidak diunduh otomatis oleh aplikasi.

```powershell
cd D:\PROJEK\AntiKopas
python -m venv venv
.\venv\Scripts\pip.exe install -r requirements.txt
Copy-Item .env.example .env
# Isi secret dan kredensial dalam .env pribadi.
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py runserver
```

```powershell
cd D:\PROJEK\frontend
npm ci
Copy-Item .env.example .env
npm run dev
```

Backend default `http://127.0.0.1:8000`; frontend default `http://localhost:5173`. Set `FRONTEND_URL` pada backend dan `VITE_API_URL` pada frontend sesuai host yang dipakai.

## Pengujian

```powershell
cd D:\PROJEK\AntiKopas
.\venv\Scripts\python.exe manage.py check
.\venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\venv\Scripts\python.exe manage.py test detector
cd D:\PROJEK\frontend
node --test tests/*.test.js
npm run lint
npm run build
```

Untuk demo lokal besok: aktifkan `.env` backend yang sudah berisi kredensial provider dan checkpoint Academic V3, jalankan `migrate` bila skema belum diperbarui, buka dua terminal untuk `manage.py runserver` dan `npm run dev`, lalu kunjungi `http://localhost:5173`. Unggah PDF/DOCX uji, periksa opsi kutipan, tunggu hasil, buka riwayat, dan unduh PDF. Gunakan dokumen sintetis dan jelaskan bahwa cakupan indikasi berarti bagian yang memiliki kandidat sumber, bukan persentase plagiarisme. Bila provider aktif gagal, pemeriksaan harus berhenti tanpa laporan final.

## Batas hasil dan kesiapan

Cakupan indikasi adalah proporsi bagian dokumen yang memiliki kandidat sumber, bukan persentase plagiarisme atau bukti kesetaraan klaim. Persentase sumber dapat bertumpang tindih. Heading yang dikenali dibersihkan sebelum pencocokan; heading ambigu dapat tetap ada agar isi tidak terhapus. Pengenalan kutipan juga tidak sempurna. Benchmark sintetis Academic V3 pada ambang diagnostik 2,3541 menghasilkan FPR 100% dan recall parafrase 50%; ambang itu bukan ambang produksi. Kegagalan fatal provider aktif menghentikan pemeriksaan tanpa hasil final.

Demo lokal dapat dilakukan dengan dokumen sintetis dan kredensial provider aktif. Deployment produksi masih memerlukan uji browser menyeluruh, ukuran RAM/CPU puncak, beban paralel, serta verifikasi HTTPS dan retensi pada host tujuan.

Untuk produksi, gunakan [DEPLOYMENT.md](DEPLOYMENT.md). Jangan gunakan `runserver` sebagai server produksi. Simpan `.env`, database, media, laporan pengguna, dan checkpoint di penyimpanan privat. Jangan menyajikan `MEDIA_ROOT` atau folder laporan secara publik; akses unduhan harus melalui endpoint terautentikasi.
