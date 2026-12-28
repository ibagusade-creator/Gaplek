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
