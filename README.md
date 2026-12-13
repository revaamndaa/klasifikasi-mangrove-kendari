# Klasifikasi Kondisi Ekosistem Mangrove di Pesisir Kendari

Klasifikasi kondisi mangrove (baik, sedang, rusak) di pesisir Kota Kendari, Sulawesi Tenggara, menggunakan **Extra Trees** dan **CatBoost** dengan fitur dari citra **Sentinel-2** dan **Sentinel-1**, serta rancangan aturan rehabilitasi **Forward Chaining Certainty Factor**.

Repositori ini adalah bagian dari skripsi:

> Reva Aurel Amanda. *Klasifikasi Kondisi Ekosistem Mangrove di Pesisir Kendari dengan Extra Trees dan CatBoost serta Aturan Rehabilitasi Forward Chaining Certainty Factor.* Jurusan Teknik Informatika, Universitas Halu Oleo, Kendari. Pembimbing: Rizal Adi Saputra, S.T., M.Kom.

## Status

- Klasifikasi (Extra Trees dan CatBoost): selesai dan dievaluasi.
- Aturan rehabilitasi Forward Chaining + Certainty Factor: **dalam pengerjaan**, belum ada di repositori ini.

## Ringkasan

| Item | Keterangan |
|---|---|
| Lokasi | Pesisir Kota Kendari, terutama Teluk Kendari (122,45°–122,65° BT; 3,90°–4,08° LS) |
| Citra | Sentinel-2 SR Harmonized, komposit median 528 citra (2020–2026), skala 10 m; Sentinel-1 GRD (VV, VH), komposit median 216 citra (2025) |
| Pengolahan | Google Earth Engine (GEE) dan Python (Google Colab) |
| Label | Interpretasi visual citra satelit resolusi tinggi oleh satu penafsir, tanpa survei lapangan; acuan Kepmen LH No. 201 Tahun 2004 |
| Sampel | 300 poligon (100 per kelas) diseragamkan menjadi kotak 30 × 30 m; 276 kotak setelah penghapusan kotak yang bertumpuk |
| Fitur | 25 fitur: 10 band Sentinel-2, 5 indeks vegetasi/air, 3 indeks tepi merah, 4 tekstur GLCM, 3 fitur radar |
| Validasi | Validasi silang 5 lipatan berbasis blok spasial (K-means k = 10, `StratifiedGroupKFold`) |

## Hasil (validasi silang spasial, 276 kotak)

| Fitur | Model | Akurasi | Kappa | F1 makro |
|---|---|---|---|---|
| 15 fitur awal | Extra Trees | 0,522 | 0,281 | 0,516 |
| 15 fitur awal | CatBoost | 0,554 | 0,330 | 0,547 |
| 25 fitur | Extra Trees | 0,591 | 0,385 | 0,587 |
| 25 fitur | CatBoost | 0,616 | 0,422 | 0,609 |

Catatan: dengan 276 sampel, galat baku akurasi sekitar 0,03, sehingga selisih kedua model tidak dapat dinyatakan signifikan. Kelas rusak paling mudah dikenali; kelas baik dan sedang sering tertukar.

## Keterbatasan

- Label berasal dari interpretasi visual satu orang tanpa validasi lapangan.
- Periode data tidak seragam: citra label, komposit Sentinel-2 (2020–2026), dan komposit Sentinel-1 (2025).
- Kelas sebagian terkonfaun dengan lokasi, dan jumlah sampel terbatas.
- Fitur tambahan dipilih setelah melihat hasil awal pada data yang sama.

## Struktur repositori

```
.
├── README.md
├── gee/
│   └── ekstraksi_fitur.js        # skrip Google Earth Engine (komposit, fitur, kotak 30 m, ekspor)
├── notebook/
│   └── mangrove_kendari_v2.ipynb # EDA, pembersihan, pemodelan, evaluasi (Google Colab)
├── data/
│   ├── data_latih_mangrove.csv       # ekstraksi awal (300 baris, 16 fitur)
│   └── data_latih_mangrove_v2.csv    # ditambah 10 fitur (300 baris, 26 fitur)
└── requirements.txt
```

## Cara menjalankan

1. **Google Earth Engine.** Buka [code.earthengine.google.com](https://code.earthengine.google.com), tempel skrip dari `gee/`, lalu sesuaikan ID aset dan proyek Google Cloud milik Anda. Jalankan tugas ekspor untuk menghasilkan CSV.
2. **Google Colab.** Unggah CSV dari folder `data/` ke Colab (atau Google Drive), buka `notebook/mangrove_kendari_v2.ipynb`, lalu jalankan semua sel secara berurutan.
3. **Dependensi.** Python 3.10+; paket ada di `requirements.txt`.

> Aset GEE (`fitur_mangrove_kendari`, `label_mangrove`) bersifat pribadi dan tidak ikut dalam repositori. Buat ulang dengan skrip di `gee/`.

## Data

Citra berasal dari Copernicus Sentinel-1 dan Sentinel-2 (ESA) melalui Google Earth Engine. Label dan nilai fitur per kotak ada pada folder `data/`.

## Lisensi

[Pilih lisensi, misalnya MIT untuk kode dan CC BY 4.0 untuk data, lalu tambahkan berkas `LICENSE`.]

## Kontak

Reva Aurel Amanda, Jurusan Teknik Informatika, Universitas Halu Oleo, Kendari. Email: revaamndaa@gmail.com
