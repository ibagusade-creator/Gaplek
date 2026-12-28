# Cara membuat ulang port dari ISO
## Tahap 1: daftar isi ISO (skrip/final/01_daftar.sh)
1. xl.py: ISO -> mw_list.txt
2. NFS/ZDIR.BIN disalin dari ISO
3. zc.py: -> mw_idx.csv
4. zn.py lalu zx.py: -> mw_names.csv
## Tahap berikutnya (belum disusun)
vinyl, peta, benda dan garis

## Tahap 2: mobil (skrip/final/02_mobil.sh)
GEOM c0889415 (chunk pertama), jd.py 9c13b48d, zc6.py -> car4.bin, tex4.bin

## Tahap 3: vinyl
02_mobil.sh [folder], lalu HOME=folder python3 03_vinyl.py -> car.bin, tex.bin

## Tahap 4: peta (skrip/final/04_peta.sh)
p1.py -> penempatan.zip, t2.py -> texkota.bin; vis.bin, e10-e12, dinding.py (grup 0) -> tiles/

## Tahap 5: matahari (skrip/final/05_matahari.py)
python3 05_matahari.py folder_hasil -> matahari.bin (perlu mw_list.txt, mw_idx.csv)

## Tahap 6: langit (skrip/final/06_langit.py)
python3 06_langit.py berkas_keluaran (mis. tiles/langit.bin) -> kubah SKYDOME + SKY_MIDDAY_A_CAP_A dan CLOUDS_A

## Tahap 7: laut (skrip/final/07_laut.py)
python3 07_laut.py berkas_keluaran (mis. tiles/laut.bin); perlu mw_list.txt, mw_idx.csv, penempatan.zip, tiles/tiles.txt di HOME, dan skrip/arsip

## Tahap 8: bayangan (skrip/final/08_bayang.py)
python3 08_bayang.py berkas_keluaran (mis. tiles/bayang.bin); keperluannya sama dengan tahap 7

## Tahap 9: titik jalan (skrip/final/09_jalan.py)
python3 09_jalan.py berkas_keluaran (mis. tiles/jalan.bin); jalankan sesudah tahap 4 (perlu tiles/garis.bin). Hasil 57524 titik, berkas lama 57073; belum diuji di game.

## Tahap 10: air animasi (skrip/final/10_air.py)
python3 10_air.py berkas_keluaran (mis. tiles/air.bin)

vis.bin dibaca e10.py dari HOME. Sesudah perubahan lokasi ISO dan vis.bin, uji penuh belum diulang.
