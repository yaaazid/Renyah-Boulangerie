# Renyah

Web konsep untuk toko roti Prancis. Rotinya yang jadi tampilan utama: hampir tidak ada panel atau tombol.

## Isi

- **Pembuka**: croissant 3D dari pindaian croissant asli. Geser untuk memutarnya, remahnya ikut rontok.
- **Cara dibuat**: digulir dari adonan mentah, dipanggang sampai 190°C, lalu dibelah.
- **Sembilan roti**: tiap roti bisa diputar, dan warna berikutnya turun seperti glasir.
- **Toko**: berjalan dari seberang jalan sampai ke depan etalase. Roti di etalase bisa langsung ditunjuk.
- **Jam oven**: menghitung waktu ke roti berikutnya, memakai jam Jakarta.
- **Kotak isi enam**: pilih roti, lihat totalnya, lalu salin pesanannya. Isinya tersimpan di perangkat.

## Menjalankan

Web statis tanpa langkah build.

```bash
python3 -m http.server 8000
```

Lalu buka `http://localhost:8000`.

## Mengubah isi

Nama, harga, warna, dan jadwal oven ada di `js/data.js`.

## Sumber gambar

Roti dan toko dirender di Blender. Skripnya ada di folder `blender`, bahannya diunduh dari Poly Haven dengan `ambil.py`.

- Model croissant, tekstur, pencahayaan, tanaman, dan perabot: [Poly Haven](https://polyhaven.com), CC0
- Huruf Bagel Fat One dan Albert Sans: SIL OFL
- three.js dan Lenis: MIT

Renyah adalah toko konsep. Alamat dan harganya contoh.
