# Naskah Video Presentasi (target 7–8 menit, maksimal 10 menit)

Kamera aktif sepanjang video (wajah terlihat). Rekam layar + webcam dengan OBS, lalu unggah ke YouTube (Unlisted/Public).

**0:00–0:40 | Pembukaan, judul, tujuan**
"Assalamualaikum. Saya Rizky Agung Dermawan, NIM 2455201006, Prodi Ilmu Komputer UNU Blitar. Ini UTS Grafika Komputer dengan proyek animasi 2D berjudul *Sehari di Telaga Pegunungan*. Tujuannya menerapkan algoritma garis, lingkaran, poligon, dan transformasi geometri dalam animasi berbasis Python."

**0:40–1:40 | Tema dan alur animasi** (tampilkan program berjalan)
Fajar → siang → petang: matahari melintasi langit, warna langit dan air berubah, awan melayang, burung terbang, perahu berlayar bolak-balik, bayangan gunung di air.

**1:40–3:30 | Konsep grafika komputer** (tampilkan `main.py`)
- Kanvas 320×180 piksel, koordinat (0,0) di kiri atas, `plot()` menggambar satu piksel.
- Bresenham: `bresenham_line` — hanya aritmetika bilangan bulat.
- Midpoint Circle: `midpoint_circle` — dipakai matahari dan awan.
- Poligon: outline dengan garis, isi dengan scanline fill (`fill_polygon`).
- Layering/Z-order: daftar `LAYERS`, z 0–12, langit paling belakang, burung paling depan.

**3:30–5:30 | Transformasi dan teknik animasi**
- Matriks homogen 3×3, fungsi `compose` dan `transform`.
- Translasi (utama): matahari, awan, burung, perahu.
- Rotasi: sinar matahari, sayap burung, pelepah kelapa.
- Scaling: matahari berdenyut, awan mengembang.
- Refleksi: bayangan di air (cermin terhadap y = cakrawala) dan perahu berbalik arah.
- Frame/FPS: `t += speed / fps`, `clock.tick(fps)`, siklus hari 24 detik.

**5:30–7:30 | Demonstrasi program**
Jalankan `python main.py`. Tunjukkan: pause (Spasi), ubah FPS (↑/↓), ubah kecepatan (←/→), reset (R). Tunjukkan perahu berbalik dan bayangan bergoyang.

**7:30–8:30 | Penjelasan singkat kode utama**
Tunjukkan `render_scene()` (urutan layer), `draw_boat()` (compose translasi + rotasi + refleksi), dan `main()` (loop frame).

**8:30–9:00 | Penutup**
Sebutkan repository GitHub, ucapkan terima kasih dan salam.

---

# Checklist pengumpulan (deadline hari ini, 9 Desember 2026)

- [ ] Buat repository GitHub **public**
- [ ] Upload `main.py`, `requirements.txt`, `README.md`, folder `assets/`
- [ ] Jalankan `python main.py` di laptopmu sendiri sekali sebelum merekam
- [ ] Rekam video (wajah terlihat, maksimal 10 menit), unggah ke YouTube
- [ ] Kumpulkan link video + link repository lewat Google Classroom
