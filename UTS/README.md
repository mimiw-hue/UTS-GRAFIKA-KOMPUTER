# Sehari di Telaga Pegunungan

Animasi 2D dengan Python untuk **UTS Grafika Komputer (CS20-3505)** — Prodi Ilmu Komputer, Universitas Nahdlatul Ulama Blitar.

- Nama: Rizky Agung Dermawan
- NIM: 2455201006
- Dosen pengampu: Abd. Charis Fauzan, M.Kom.

![Preview](assets/preview.png)

## Deskripsi dan Tujuan

Animasi ini menampilkan satu hari penuh (fajar → siang → petang) di sebuah telaga di kaki gunung. Matahari bergerak melintasi langit, warna langit dan air berubah mengikuti waktu, awan melayang, sekawanan burung terbang sambil mengepak, dan sebuah perahu layar bolak-balik di atas air dengan bayangan gunung yang bergoyang.

Tujuannya adalah menerapkan algoritma grafika komputer dasar (garis, lingkaran, poligon), transformasi geometri 2D, dan animasi berbasis frame dalam bentuk aplikasi grafika 2D sederhana. Semua objek dibuat dari **geometric primitives** yang digambar piksel demi piksel pada kanvas 320 × 180, lalu diperbesar 3× menjadi jendela 960 × 540. Tidak ada aset gambar eksternal, jadi folder `assets/` hanya berisi gambar preview untuk README.

## Konsep Grafika Komputer yang Digunakan

| Materi | Penerapan di program |
|---|---|
| Sistem koordinat & representasi objek 2D | Kanvas piksel (0,0) di kiri atas, objek direpresentasikan sebagai titik, garis, dan daftar titik poligon; `plot()` menggambar satu piksel |
| Algoritma garis | **Bresenham** (`bresenham_line`) untuk sinar matahari, sayap burung, tiang perahu, pelepah kelapa, punggung gunung, kilau air |
| Lingkaran & poligon | **Midpoint Circle** (`midpoint_circle`, outline dan fill) untuk matahari dan awan; poligon outline dan **scanline fill** (`fill_polygon`) untuk gunung, bukit, perahu, layar, air |
| Transformasi geometri 2D | Matriks homogen 3×3: translasi, rotasi, scaling, refleksi (`compose`, `transform`) |
| Animasi 2D | Loop frame dengan FPS, timeline `t += speed / fps`, siklus hari 24 detik |
| Pemodelan & komposisi objek | Objek disusun dari primitif (titik, garis, lingkaran, poligon), misalnya awan dari beberapa lingkaran dan perahu dari poligon + garis |
| Layering & Z-order | Daftar `LAYERS` (13 layer, z = 0–12) digambar urut dari z terkecil |

## Transformasi dan Teknik Animasi

| Transformasi | Dipakai pada |
|---|---|
| **Translasi** (gerakan utama) | Matahari berpindah di sepanjang busur, awan melayang, burung terbang, perahu berlayar, kilau air bergeser |
| **Rotasi** | Sinar matahari berputar, sayap burung mengepak, pelepah kelapa berayun, perahu oleng |
| **Scaling** | Matahari berdenyut, awan mengembang-menyusut |
| **Refleksi** | Bayangan gunung dan bukit di air (cermin terhadap garis cakrawala), perahu dicerminkan horizontal saat berbalik arah |

Teknik animasi:

- **Frame & FPS**: default 30 FPS, dapat diubah 5–60 FPS saat berjalan (`clock.tick(fps)`).
- **Timeline**: waktu `t` bertambah `speed / fps` tiap frame, sehingga kecepatan animasi bisa diatur terpisah dari FPS.
- **Interpolasi warna** (`lerp_color`): warna langit, air, gunung, dan awan berubah mengikuti posisi hari.
- **Gerak periodik** dengan `sin()` untuk denyut, goyangan, dan kepakan; `modulo` untuk gerak berulang (wrap-around).

## Library yang Digunakan

- Python 3.9+
- [pygame](https://www.pygame.org/) — hanya untuk jendela, input keyboard, pengatur FPS, dan penulisan piksel (`set_at` / `fill`). Seluruh algoritma gambar (garis, lingkaran, poligon, transformasi) ditulis sendiri.
- `math` dan `sys` (bawaan Python)

## Cara Menjalankan

```bash
git clone <url-repository-ini>
cd <nama-folder-repository>

python -m venv .venv
# Windows : .venv\Scripts\activate
# Linux/Mac: source .venv/bin/activate

pip install -r requirements.txt
python main.py
```

Kontrol saat program berjalan:

| Tombol | Fungsi |
|---|---|
| Spasi | Pause / lanjut |
| ↑ / ↓ | Naikkan / turunkan FPS |
| → / ← | Percepat / perlambat animasi |
| R | Mulai ulang timeline |
| Esc atau Q | Keluar |

## Struktur Proyek

```
.
├── main.py            # source code utama
├── requirements.txt
├── README.md
└── assets/
    └── preview.png    # gambar pratinjau untuk README
```
