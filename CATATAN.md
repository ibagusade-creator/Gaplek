# Cara membuat ulang port dari ISO

## Persiapan
- Termux dengan izin penyimpanan, python3, numpy, git
- ISO: /storage/emulated/0/MostWanted/NFSBLACKp.iso
- car4.bin dan tex4.bin di Download akan tertimpa

## Jalankan semua (satu blok)

( set -e
export HOME=/storage/emulated/0/Gapleknfs/port
mkdir -p $HOME
R=/data/data/com.termux/files/home/NFSMW-PSP/skrip/final
T=$HOME/tiles
bash $R/04_peta.sh $HOME
bash $R/02_mobil.sh $HOME
python3 -B $R/03_vinyl.py
python3 -B $R/05_matahari.py $T
python3 -B $R/06_langit.py $T/langit.bin
python3 -B $R/07_laut.py $T/laut.bin
python3 -B $R/08_bayang.py $T/bayang.bin
python3 -B $R/09_jalan.py $T/jalan.bin
python3 -B $R/10_air.py $T/air.bin
python3 -B $R/11_ban.py $HOME
(cd $HOME && python3 -B $R/../arsip/jd.py 8d6ecace && python3 -B $R/12_taksi.py $HOME)
python3 -B $R/14_traffic.py $HOME
python3 -B $R/15_polisi.py $HOME
python3 -B $R/17_pasang_traffic.py $HOME $HOME
python3 -B $R/13_jalan_traffic.py $HOME/rn.bin
echo SELESAI )

## Pasang
Termasuk semua .bin traffic dan polisi hasil 17_pasang_traffic.py.
Salin car.bin, tex.bin, lampu.bin, texkota.bin, ban.bin, taksi.bin,
takstex.bin, rn.bin, lampu_traffic.bin, dan folder tiles/
ke PSP/GAME/MWVIEW/ bersama EBOOT.PBP

## Isi tahap
1. 01_daftar.sh: mw_list.txt, ZDIR.BIN, mw_idx.csv,
   mw_names.csv (sudah dipanggil oleh tahap 4)
2. 02_mobil.sh: car4.bin, tex4.bin
3. 03_vinyl.py: car.bin, tex.bin
4. 04_peta.sh: penempatan.zip, texkota.bin, vis.bin,
   tiles/ (termasuk dinding.bin)
5. 05_matahari.py: matahari.bin
6. 06_langit.py: langit.bin
7. 07_laut.py: laut.bin
8. 08_bayang.py: bayang.bin
9. 09_jalan.py: jalan.bin (perlu tiles/garis.bin)
10. 10_air.py: air.bin

## Lokasi ISO lain
ISO=/lokasi/berkas.iso baru berlaku sebagian.
zc.py, zn.py, zx.py, jd.py masih lokasi tetap,
jadi untuk sekarang pakai lokasi bawaan.

## Hasil uji clean dari GitHub (29 Des 2026)
- Tahap 2, 3, 5-10: kode 0, tiles 3592 berkas
- Banding dengan MWVIEW lama (tiles, car.bin, tex.bin,
  texkota.bin): 3594 sama, 1 beda (tiles/jalan.bin)
- Jalan di PPSSPP, mobil tampil
- Tiang hilang: sama di kedua port, aman

## Belum
- hud.bin belum ada generatornya
- jalan.bin (57524 titik, lama 57073) belum diuji
  khusus di game
- Blok "Jalankan semua" belum diuji sekali jalan

## Rem tangan dan kamera (29 Des 2026, cocok)
- R = rem sekitar 1,5x rem kaki, tanpa slip; analog lurus: mobil nyerong sedikit
- Kamera mengayun halus saat R; tinggi 1,95; deteksi dinding sekitar 0,5 detik
- Semua ini perilaku buatan sendiri, bukan dari ISO

## RPM, bekas ban, asap (29 Des 2026, dasar cocok)
- Gas dari diam: RPM meraung, bekas ban dan asap tipis
- Tekstur asli SKID_ROAD dan TIRESPEW (rekaman 5a914411); perilaku buatan sendiri
- Generator: skrip/final/11_ban.py folder_hasil -> ban.bin (perlu mw_list.txt, mw_idx.csv)

## Selip, drift rem tangan, asap (29 Des 2026, aman)
- Gas di bawah 50 km/jam: roda selip, RPM tinggi, bekas ban dan asap tipis
- R + belok di bawah 50: slip bertahap dan berbobot, laju ditahan sekitar 20 km/jam
- R analog lurus: rem kuat, sedikit nyerong, ada bekas ban
- Perilaku buatan sendiri; hanya tekstur yang asli dari ISO
- Rencana: diterapkan ke seluruh mobil JDM

## Tabrakan (29 Des 2026)
- Tabrak lurus: berhenti, kamera bergetar (cocok)
- Serempetan: laju berkurang lebih banyak (cocok)
- Nanti saat traffic ada: traffic -30% laju, truk -80%, polisi SUV memental ringan

- PROSES UJI: tinggi loncat = 0.25 x laju x tanjakan x (1300/bobot), maks 3 m (angka buatan sendiri, bobot masih tetap 1300)
- loncat tahap 1: pengali 0.15, maks 1.8 m (3 m nyangkut di terowongan)
- loncat maks 1.8 m: COCOK
- PROSES UJI: getar di tanjakan (batas vz lama dikembalikan, darat >= 10)
- getar di tanjakan: HILANG
- PROSES UJI: loncat pengali 0.18, maks 2.1 m
- loncat pengali 0.18, maks 2.1 m: COCOK
- jarak loncat di BMW: COCOK
- PROSES UJI: FPS 25 saat mentok tembok, pencarian jarak kamera dihemat
- FPS 26 di dekat tembok (pos -121.8 -69.5): gpu 7.1, lain 7.6, cpu 7.2, gambar 3.8, muat 1.4 ms; telat 17 frame; bagian 'lain' belum dipecah. Ditunda.
- PROSES UJI: radius belakang diperluas (gambar -1.5, detail penuh -2.0 petak) untuk kamera belakang nanti; log 'lain' dipecah
- KEPUTUSAN: radius belakang tetap diperluas (abaikan catatan 'dikembalikan' bila ada)
- MASALAH LAMA: tekstur jalan depan sering telat
- BUG: hujan pertama kali FPS turun sampai 14; setelah dimatikan sampai kering lalu dinyalakan lagi, aman
- FPS turun di tempat tertentu: dilewati, tunggu laporan
- PROSES UJI: hujan pertama FPS 14 (satu frame 0.55 s); genangan_tex dibuat saat loading
- hujan pertama FPS 14: AMAN
- PROSES UJI: tekstur telat saat ngebut; petak depan dimuat lebih dulu
- dahulukan petak depan: tekstur telat sama saja
- PROSES UJI: antrean muat petak 2 -> 4
- antrean muat 4: tekstur sama saja, FPS stabil
- jalan telat = gundukan tanah di tengah jalan (>300 km/jam + nitro); log jatah/belum ditambah
- hasil log ngebut: jatah 236, belum 165. PROSES UJI: petak depan diutamakan untuk jatah
- urutan jatah depan: gundukan MAKIN PARAH, dibatalkan
- DIKEMBALIKAN: dahulukan petak depan, antrean 4, urutan jatah depan (tembus makin parah). Radius belakang tetap
- PROSES UJI: radius belakang dimatikan sementara (cek penyebab tembus)
- diam: jatah 74, belum 0 -> gundukan karena jatah segitiga
- PROSES UJI: jatah 96000, petak penuh 8, radius belakang dipasang
- jatah dinaikkan hanya menurunkan FPS: dikembalikan. Rencana: jalan tidak disederhanakan di generator petak (e11)
- PROSES UJI: e11 jalan tidak dilebur (tingkat a, b); cadangan di Gapleknfs/cadangan_lod

## 29 Des 2026
- Gundukan tanah di jalan (commit 4edf961): sudah lebih baik saat diam dan ngebut nitro; FPS aman (dites di HP).
- Loncat (65fccba): moncong menunduk, miring kena pagar, getar halus mendarat: AMAN
- Kamera saat mentok tembok (pencarian jarak dihemat): AMAN
- PROSES UJI: licin saat hujan (mulai 20%): rem -25%, belok -15%, ekor melebar >100 km/jam, bekas ban + asap; angka buatan sendiri
- licin hujan: cocok tapi terlalu licin
- PROSES UJI: licin dikurangi (rem -12%, belok -8%), selip gas saat hujan sampai 80 km/jam, kabut roda diganti asap selip
- PROSES UJI: kabut roda saat hujan disamakan dengan asap awal akselerasi
- PROSES UJI: kabut roda tetap ada saat lurus dan slip tikungan, muncul bertahap
- kabut roda tetap saat slip dan muncul bertahap: COCOK
- PROSES UJI: kabut hujan juga di roda depan

## Hujan: licin dan kabut roda (29 Des 2026, FINAL, dites di HP)
- Licin mulai hujan 20%, penuh di 100%: rem -12%, belok -8%
- Ekor melebar saat belok di atas 100 km/jam, dengan bekas ban dan asap
- Selip gas saat hujan sampai 80 km/jam (kering 50)
- Kabut roda memakai asap selip, di roda belakang dan depan, muncul bertahap
- Menggantikan baris PROSES UJI hujan di atas; angka buatan sendiri, bukan dari ISO
- Taksi (skrip/final/12_taksi.py): pratinjau cocok; roda depan digeser ke 1,49 (diukur dari gambar, bukan dari ISO); pelek belum ada; belum masuk game
- PROSES UJI: taksi diam 8 m di depan titik SELECT (taksi.bin, takstex.bin di MWVIEW)
- PROSES UJI: warna siang terik kebiruan (filter sore() diganti), taksi diredam; buatan sendiri
- Warna siang terik kebiruan + taksi diredam: COCOK
- PROSES UJI: tekstur dunia dipertajam saat dimuat (saturasi 1,45); buatan sendiri
- Tekstur dunia dipertajam (saturasi 1,45): COCOK
## Belum masuk blok "Jalankan semua": ban dan taksi
- Ban: skrip/final/11_ban.py folder_hasil -> ban.bin
- Taksi (dari HOME Termux): python3 -B NFSMW-PSP/skrip/arsip/jd.py 8d6ecace (tekstur ke ~/tex_8d6ecace), lalu python3 -B NFSMW-PSP/skrip/final/12_taksi.py folder_hasil
- Salin taksi.bin dan takstex.bin ke folder MWVIEW
- Urutan taksi ini belum diuji dari nol
- PROSES UJI: taksi diam bisa ditabrak (laju -30%), mobil tertahan
- PROSES UJI: taksi terdorong dan berputar saat ditabrak, tertahan tembok; angka buatan sendiri
- tabrak lurus dari belakang: COCOK
- PROSES UJI: tabrakan bentuk kotak, senggolan samping hanya menggeser
- PROSES UJI: taksi: belakang laju -50%, depan -30%, samping -70%, serempet geser sedikit; dorongan buatan sendiri
- PROSES UJI: jarak dorong taksi: depan/samping 2/5/6 m, belakang 4/7,5/8,5 m pada 60/150/250 km/jam
- Tabrakan taksi dan jarak dorong: COCOK
- PROSES UJI: taksi terbawa dulu (0,3 detik, maks 10 m), baru meluncur setelah lepas; laju turun bertahap
- Taksi terbawa dulu baru meluncur, laju turun bertahap: COCOK
- Data jalan asli (RNgp): ISO 545110128-545450204 -> rn.bin di MWVIEW
- PROSES UJI: taksi berjalan di jalan asli, 40 km/jam, muncul ulang 150 m-1 km; laju dan belok buatan sendiri
- PROSES UJI: taksi tidak masuk jalan buntu/parkiran
- Taksi berjalan di jalan asli, tidak masuk parkiran: COCOK
- Pagar FRATPICKET bisa hancur (skrip/arsip/e10.py, e12.py): COCOK

## Data traffic (30 Des 2026)
- Kunci rekaman = hash nama CARS\NAMA\GEOMETRY.BIN dan CARS\NAMA\TEXTURES.BIN (h = h*33 + c, awal 0xFFFFFFFF); hasil di Gapleknfs/traffic
- 27 model: TRAFTAXI TRAFPIZZA TRAFHA TRAFFICCOUP TRAFSTWAG TRAF4DSEDA TRAF4DSEDB TRAF4DSEDC TRAFCOURT TRAFMINIVAN TRAFSUVA TRAFPICKUPA TRAFVANB TRAFNEWS TRAFCAMPER TRAFCEMTR TRAFDMPTR TRAFFIRE TRAFGARB TRAFAMB SEMI TRAILERA TRAILERB TRAILERCMT TRAILERCON TRAILERCRATE TRAILERLOG
- Pratinjau terbaca semua (tanpa roda); posisi roda belum dari ISO
- Berat (MASS, pvehicle di ATTRIBUTES.BIN): BMW M3 GTR 1300, taksi 1680, van 3000, truk 5000, semi 10000
- Tabrakan berbobot sedang diuji; senggolan belakang kecepatan tinggi masih terlalu enteng

## Tabrakan taksi (30 Des 2026) - COCOK
- Selisih laju + berat (BMW 1300, taksi 1680 dari ATTRIBUTES.BIN), rumus buatan sendiri
- Dorongan maksimum sekitar 2 m; kena pojok: ekor/moncong berayun
- Kontur masih kotak 4,5 x 1,8 m

## Dorongan taksi (30 Des 2026, menggantikan bagian "Tabrakan taksi" di atas)
- COCOK: taksi terdorong searah benturan (tidak ikut belok), laju pemain turun sampai berhenti
- Buatan sendiri: laju turun 8 m/s tiap detik, lepas bila beda arah > 9 derajat
- COCOK: taksi lepas saat belok tanpa melompat (d494f7a)
- Tidak perlu: taksi terangkat saat kena samping (keputusan pengguna)

## Uji generator dari clone baru (30 Des 2026)
- Blok "Jalankan semua" sekali jalan ke folder kosong: KODE 0 (ban dan taksi sudah termasuk)
- vis.bin lama di Gapleknfs SAMA dengan hasil baru
- Belum diuji: tampilan di game dari folder MWUJI, HP lain, ISO lain

## Pola traffic (30 Des 2026)
- 8 daftar mobil per wilayah terbaca dari ATTRIBUTES.BIN: skrip/arsip/traffic_pola.py (hasil: traffic_pola.txt)
- industrial dan drag tanpa daftar sendiri (kemungkinan mewarisi default)
- Angka ke-3 kemungkinan bobot muncul; angka 1 dan 2 belum terbukti
- Batas wilayah di peta belum ditemukan; belum masuk game

## Temuan pencarian traffic (jangan cari ulang)
- ISO offset: ATTRIBUTES.BIN data 0xad848400, rekaman 0xad89d880, tabel penunjuk PtrN 0xad8d0ae0
- Daftar per wilayah: 0xad87109c - 0xad8714f0, isi 24 byte per mobil
- industrial/drag: tidak ada daftar sendiri
- Nama pola hampir hanya di ATTRIBUTES.BIN; teks cityhighway juga di data tollbooth (0xb841f10e)
- SHD_TC_COLLEGEHIGHWAY: kemungkinan nama tekstur
- Batas wilayah jalan bebas: TIDAK ketemu di data tak terkompresi; data terkompresi belum dicari
- Usulan (belum diputuskan): pakai daftar default (trafha, trafpickupa, trafnews, taksi)

- Lebar kotak taksi 2,0 m: TIDAK cocok (tidak kena dianggap kena), kembali 1,8 m

- PROSES UJI: tabrak depan laju tinggi terbaca serempetan (log: muka 1.58); posisi frame sebelumnya ikut dihitung
- Tabrak depan laju tinggi (posisi frame sebelumnya dihitung): COCOK; kotak tetap 4,5 x 1,8 m

- skrip/final/14_traffic.py: generator model traffic (roda dari ISO); trafha, pickupa, news cocok di pratinjau, model lain belum diperiksa
- ban D untuk pickup, minivan, suv (ban C kotak); truk/semi baru 4 roda, camper dan trailer belum jadi
- 27/27 model traffic jadi (30 Des 2026): trailer 2 gandar belakang, camper 1 gandar; roda dari ISO, cocok di pratinjau; pelek masih hitam polos; belum masuk game
- 30 Des: Pelek traffic TRAFFIC_TIRE (rekaman 4c937012) di 12_taksi.py, taksi dites di game: masuk
- 30 Des: roda taksi berputar (main.c), dites: cocok. Tahap taksi selesai.
- 30 Des: traffic ha, pickupa, news + taksi masuk game, tombol BULAT (uji) memanggil; dites: muncul, velg sesuai.
- 30 Des: traffic ha, pickupa, news + taksi masuk game, tombol BULAT (uji) memanggil; dites: muncul, velg sesuai.

## Berat traffic dari ISO (jangan cari ulang)
- skrip/arsip/traffic_berat.txt; MASS pvehicle, diperiksa cocok taksi 1680 dan BMW 1300
- TRAFTAXI 1680
- TRAFPIZZA 1680
- TRAFHA 1680
- TRAFFICCOUP 1680
- TRAFSTWAG 1680
- TRAF4DSEDA 1680
- TRAF4DSEDB 1680
- TRAF4DSEDC 1680
- TRAFCOURT 1680
- TRAFMINIVAN 3000
- TRAFSUVA 3000
- TRAFPICKUPA 3000
- TRAFVANB 3000
- TRAFNEWS 3000
- TRAFCAMPER 3000
- TRAFCEMTR 5000
- TRAFDMPTR 5000
- TRAFFIRE 5000
- TRAFGARB 5000
- TRAFAMB 5000
- SEMI 10000
- TRAILERA 10000
- TRAILERB 10000
- TRAILERCMT 10000
- TRAILERCON 10000
- TRAILERCRATE 10000
- TRAILERLOG 10001
- 30 Des: berat traffic per mobil dari ISO dipasang di main.c (6275520), dites: cocok.
- 30 Des: sensor antar-traffic (berhenti/melambat) dites: cocok. Ditambah: berhenti 1 m di belakang pemain (belum diuji).
- 30 Des: traffic berhenti ±1 m di belakang pemain (sensor_pemain.py), dites: cocok.
- 30 Des: 15 traffic tampil semua, O memanggil berderet; FPS 20-an (diperbaiki nanti). Dilewati: pizza, 4dsedb, minivan, camper, amb (bagian ban 0).
- 30 Des: traffic cocok kecuali molen dan truk (roda belakang kurang, harusnya 6; nanti bersama mobil besar).

## UJI e2bab6f (30 Des 2026)
- TERBUKTI: 19 mobil traffic versi D muncul
- TERBUKTI: ban berputar, tampilan aman
- BELUM: FPS turun ke 17-20 (tahap FPS)
- BERIKUTNYA: perbaiki camper (urutan roda beda)
- 30 Des: camper dibuang dari traffic (bukan mobil jalan sendiri), ambulans dipertahankan.

- Ban TRAILERLOG: tekstur 2dd81d07 dialihkan, cocok di pratinjau; belum diuji di game.

- 3 gandar SEMI/CEMTR/DMPTR (ecar ExtraRearTireOffset, + = ke depan) dan putaran rodanya COCOK di game (63f5a82). SEMI 10000 kg, masuk daftar traffic.

## Validasi ulang generator 14_traffic.py (30 Des 2026)
- Dijalankan dari folder uji kosong: Gapleknfs/uji_gen14
- JADI: 27/27 kendaraan; tidak ada laporan GAGAL.
- Output: 27 direktori, masing-masing berisi model.bin, tex.bin, lihat.png.
- Kelengkapan: 81/81 berkas tersedia dan tidak kosong.
- Integritas tex.bin: 27/27 magic MWTX, jumlah tekstur, dimensi, dan panjang data konsisten.
- PNG: 27/27 lolos Image.verify().
- Kesimpulan: generator lulus uji pembuatan dan integritas dasar output.
- Belum diuji: tampilan seluruh 27 model di PPSSPP; validasi format belum membuktikan kesesuaian visual atau perilaku dalam game.

- Serempet samping traffic cocok: batas ujung ikut ukuran mobil (8f2f49b).

- Sensor traffic melihat trailer: cocok.

- Kolong trailer lolos, keras hanya di roda: cocok.
- Sensor traffic ikut sudut trailer saat nikung: cocok (39f36ec).
- Warna traffic diredupkan ke 40% (emissive 0x666666, buatan sendiri): cocok.

- 31 Des 2026: culling traffic COCOK (tidak ada mobil hilang), sekitar 19 mobil: FPS 17-20 -> sekitar 20

- 31 Des 2026: ukuran roda traffic disimpan sekali, COCOK (roda normal); waktu hitung roda 5695 -> 15 us, FPS 19-20 pada sekitar 19 mobil

- 31 Des 2026: hemat tanah() COCOK (tidak ada mobil/trailer melayang atau tenggelam), FPS 30

- Trailer miring ikut tanjakan (diperhalus, beda dengan kepala maks 0.07 rad): COCOK. BELUM: gerak gandengan saat belok belum halus

## Traffic per wilayah (data ISO, disimpan, belum dipakai)
- Sumber: GLOBAL\ATTRIBUTES.BIN, class trafficpattern; baca: skrip/pola_traffic.py, hasil: skrip/pola_traffic.txt
- Pola: default, downtown, industrial, cityhighway, collegehighway, collegenorth, collegesouth, coastalnorth, coastalsouth
- Ada teks zona TRAFFIC_PATTERN di ISO (sedaftar dengan NEIGHBOURHOOD, TUNNEL)
- Belum terbukti: batas wilayah di peta, arti kolom angka

## Zona traffic per wilayah (data ISO, disimpan, belum dipakai)
- Sumber: NFS/ZZDATA9.BIN (sama di ZZDATA10); baca: skrip/zona_traffic.py, hasil: skrip/zona_traffic.txt
- 11 zona poligon, titik batas cocok dengan kotaknya
- Belum terbukti: arah sumbu terhadap koordinat jalan di port
- TERBUKTI: koordinat zona = (rn p2, -p0), 4373/4385 titik jalan masuk zona

- 31 Des 2026: COCOK: traffic aktif sejak masuk game, disebar acak di depan (hilang belakang 600 m, depan 1 km), jenis per wilayah dari data ISO (zona + bobot). Arti angka sebagai bobot peluang: belum terbukti

- Arah hadap traffic ikut arah gerak: sementara tidak terlihat drift
- Traffic aktif 14 (uji). Nanti: polisi minimal 5

- 31 Des 2026: COCOK: traffic aktif 14, FPS aman, belum ada bug

- 31 Des 2026: COCOK: segitiga lihat belakang (tinggi dan gerak di tanjakan), tengok samping dihapus, tombol hujan dilepas; traffic hilang di 1 km depan/belakang, dalam 30 m selalu digambar
- Pencatat tabrakan aktif (tiles/tabrak.txt). Belum terulang: tabrakan tak terlihat, mobil pemain melayang saat awal (sekali)

## Generator model
- Traffic, SEMI, trailer: skrip/final/14_traffic.py (keluaran traffic/NAMA/model.bin, tex.bin); jalan: skrip/final/13_jalan_traffic.py
- Belum terbukti: langkah ganti nama ke file game (mis. semi.bin, trailerlog.bin); belum diuji bangun ulang dari ISO
- Cadangan model game: /storage/emulated/0/Gapleknfs/cadangan_model_20261231 (7820 file, 542M)

- Cadangan model 20261231 sudah dihapus (permintaan pemilik)

- 31 Des: roda depan kepala truk (naik/turun) sudah normal di game (COCOK).

- 31 Des: papan jalan penghalang di lorong (POS -125.8 -77.0) dibuang lewat e10.py, COCOK di game (46d9d16). Arti dua lapis z 147/174 belum terbukti.

- 31 Des: belok gandengan sudah halus, COCOK di game.


## Cari nama model kendaraan (31 Des 2026)
- `mw_list.txt` = daftar 22 file level-ISO (ZZDATA0..16, ZDIR, XBE); `mw_idx.csv` = indeks hash, tanpa nama. Nama model TIDAK ada di keduanya.
- Sumber nama: string ALLCAPS di `GLOBAL\\ATTRIBUTES.BIN` (diambil lewat hash-nya di mw_idx.csv, sama seperti m3cari.py).
- Kunci hash nama file: `v=0xFFFFFFFF; for c in teks: v=(v*33+c)&0xFFFFFFFF` (dipakai 12_taksi.py, m3cari.py). Contoh: `CARS\\TAXI\\GEOMETRY.BIN` -> cocok di mw_idx.csv.
- Cara cari nama model: ambil semua string `[A-Z][A-Z0-9_]{2,19}` dari ATTRIBUTES.BIN, lalu uji hash `CARS\\<NAMA>\\GEOMETRY.BIN` terhadap mw_idx.csv. Yang cocok = nama model valid.
- Hasil (31 Des): 77 nama model valid (440 kandidat, 77 cocok).

### Nama model polisi/heli (dari daftar di atas)
- Polisi darat: COPMIDSIZE, COPMIDSIZEINT, COPSPORT, COPSPORTHENCH, COPSPORTGHOST, COPSUV, COPSUVL, COPGTO, COPGTOGHOST, COPGHOST
- Helikopter: COPHELI
- Sipil (sudah dikenal): TAXI, PIZZA, MINIVAN, PICKUPA, SEMI, dll (77 nama total)

### Hash mw_idx.csv (yang cocok, GEOMETRY.BIN)
- COPGHOST 5a826bfa, COPGTO a006419f, COPGTOGHOST 4c5781e4, COPHELI 3cc09317, COPMIDSIZE 3da3356a, COPMIDSIZEINT 49b31255, COPSPORT 7713a7cd, COPSPORTGHOST ed01f4d2, COPSPORTHENCH 1adbbb73, COPSUV 748d0953, COPSUVL 61fa9d9f
- Belum terbukti: apakah nama model ini bisa langsung dipakai di 14_traffic.py untuk bikin polisi/heli (perlu uji)

- 31 Des: aset 5 mobil polisi jadi (skrip/final/15_polisi.py), ban tekstur asli (8-bit, palet, Morton), DAMAGE1 dan BRAKE_D dibuang. Baru cocok di pratinjau, belum dicek di game. Roda belakang 2 Corvette tampak kecil, dibiarkan dulu.

- 1 Jan 2027: COPSPORT pakai detail B (akhiran B/C/D = tingkat detail), roda dinaikkan 10 cm (angka coba-coba), 3 tekstur roda digabung 1 atlas sehingga roda berputar, batas bagian model 8 -> 12. Polisi lain masih D. FPS turun di kota banyak bangunan (penyebab belum diukur).

- 1 Jan 2027: tekstur lampu BMW masuk (COCOK). Model memakai nama umum BRAKELIGHT_/HEADLIGHT_LEFT/RIGHT, diganti <MOBIL>_KIT00_... dari TEXTURES.BIN mobil (kompresi HUFF, dulu terlewat). Rem pakai OFF, depan pakai ON. Kaca lampu depan dibuang karena tergambar putih pekat. Polisi belum.
- 1 Jan 2027: cahaya lampu BMW (COCOK): pendar depan dan titik putih mundur, posisi dari penanda GEOMETRY.BIN, dikali TSC. Polisi belum. Kamera mundur tidak lagi merapat ke 3,2 (belum diuji).
- 1 Jan 2027: COCOK (cahaya lampu dan kamera).
  * Generator: skrip/arsip/zc6.py membuat tekstur lampu BMW dan lampu.bin (ikut disalin ke MWVIEW).
  * main.c (EBOOT): lampu_mobil(). Pendar depan x 2.31, y 0.58, z 0.47, r 0.18, warna 0x80fff4e8. Titik mundur x -2.04, y 0.43, z 0.66, r 0.08. Dikali TSC, z + 0.10.
  * main.c (EBOOT): kamera mundur tidak lagi merapat ke 3.2, jarak rem 5.
  * Belum: posisi cahaya BMW masih ditulis tangan. Polisi belum. Rencana: generator membaca penanda 0x13401A di GEOMETRY.BIN.
- 1 Jan 2027: pendar lampu depan traffic (COCOK). skrip/final/16_lampu_traffic.py folder_hasil membuat lampu_traffic.bin (WAJIB ikut disalin ke MWVIEW), dibaca lampu_traffic() di main.c. Hanya mobil < 40 m. Dipanggil 02_mobil.sh (belum diuji dari folder kosong).
- Aturan: yang sudah COCOK langsung dicatat di sini dan dimasukkan ke generator.
- Nama berkas traffic: skrip/final/17_pasang_traffic.py folder_hasil folder_tujuan (belum diuji). Polisi COPSPORT masih diperlakukan sebagai traffic umum.
- 1 Jan 2027: UJI DARI NOL SUKSES (commit 6a793d8, clone baru + ISO + EBOOT), dicek di game: aman. Hasil uji jadi MWVIEW. hud.bin sengaja tidak dipasang (sementara, belum diambil dari ISO). Petak a/b, jalan.bin, lod.txt beda dari game lama, penyebab belum diukur.
- 1 Jan 2027: lampu dunia AKTIF (dites). skrip/final/18_lampu_dunia.py -> lampu_dunia.bin (1545 lampu, WAJIB ikut disalin ke MWVIEW), dipanggil 04_peta.sh (belum diuji dari nol). Sebagian orb melayang (dugaan tiang kecil tidak terender), dibiarkan.
- 1 Jan 2027: pohon nama ISO dibuat (skrip/final/00_pohon.py -> /storage/emulated/0/MostWanted/pohon/*.tsv): 1400 rekaman, 44663 nama. Pengelompokan dari kata di nama, bisa salah kamar. Cari dengan grep, tidak perlu pindai ISO lagi.
- 1 Jan 2027: jejak nitro putus-putus COCOK (dites). skrip/final/19_jejak.py -> glow02.bin (FX_GLOW02 dari ISO, WAJIB di MWVIEW), dipanggil 04_peta.sh (belum diuji dari nol). Warna, ukuran, putus-putus buatan sendiri. Hilang saat nitro dilepas, R, atau kotak. Jalur uji: bash skrip/uji.sh kirim|cocok|batal.

## HUD free roam (1 Jan 2027)
- TERBUKTI: skrip/final/20_hud.py jalan di HP: tekstur 15 elemen 18, hud2.bin 541668 byte.
- Pratinjau hud2.png COCOK. Belum digambar di game.
- COCOK di game: main.c hud2() menggambar hud2.bin (hud2.bin wajib ada di MWVIEW).
- DUGAAN: gerak jarum RPM dan turbo. Belum: angka kecepatan dan gigi.
- 04_peta.sh memanggil 20_hud.py; hud2.bin hasil uji sama dengan yang di game. Belum diuji dari nol.
- BELUM: warna takometer custom harus didukung (penting).
- COCOK: dial BMW 10000, jarum RPM mengayun halus (bentuk ayunan DUGAAN).
- TERBUKTI: performa BMW di GLOBAL\ATTRIBUTES.BIN (9775379a, VPAK): torsi, rasio, final 3.4, idle 800, redline 8500, maks 9500, boost 0.2, massa 1300; sama dengan dorong().
- 1 Jan 2027: HUD free roam (skrip/final/20_hud.py -> hud2.bin, WAJIB ada di MWVIEW; hud2() di main.c) COCOK diuji di game: takometer, mini map, nitro, heat 360, slow motion, angka km/j & gear asli (TAC_NUMBERS dari JDLZ ISO offset 2913029056, gear skala 0.6 + bayangan TAC_DELAPAN + panah SHIFT_UP_ICON, FPS 30). Belum diuji dari nol. Belum ada: KM/H, x1, busur redline, isi turbo/heat/mini map, warna custom.

## HUD satuan (2 Jan 2027) - COCOK
- MPH tampil tajam; angka kecepatan ikut satuan (MPH = km/j x 0.621371, bawaan mw_unit=0).
- Teks satuan: kanvas pangkat dua tinggi 8, teks 6 px, tepi di piksel bulat (20_hud.py).
- Tampilan KM/H (mw_unit=1) belum diuji.

## 2 Jan 2027 - Polisi mengejar (cocok di game, 5e1caaa)
- copsport < 150 m lepas dari lajur, mengarah ke BMW; di luar itu kembali ke jalan.
- Buatan sendiri (bukan ISO): 150 m, 120 km/jam, berhenti 6 m, laju belok.
- Belum: heat + jumlah spawn, jenis polisi per heat, dinding, lightbar, HUD kejaran, mini map, helikopter.

- 2 Jan 2027: tombol O memanggil 5 polisi (NMOBIL 24); roda copsporthench beres (satukan). Belum: lampu 4 polisi, warna tekstur polisi.

- 2 Jan 2027: lampu 4 polisi baru cocok (lampu_traffic 24 mobil). Berikutnya warna tekstur polisi.

- 2 Jan 2027: copsporthench selesai (roda, lampu, warna diffuse 0,75 REGPAINTWHITE; cara pakai angka buatan sendiri). Berikutnya copmidsize.

- 2 Jan 2027: copmidsize cocok (satukan). Berikutnya copsuv; warna copmidsize belum diubah.

- 2 Jan 2027: copsuv cocok (satukan). Berikutnya copgto.

- 2 Jan 2027: copgto cocok. Roda 5 polisi beres (satukan). Warna gelap-terang baru di copsporthench.

- 2 Jan 2027: gelap-terang copmidsize, copsuv, copgto cocok. Tahap 1 polisi (5 mobil lewat O) selesai. Berikutnya tahap 2: satu polisi mengejar.

- 2 Jan 2027: kaca 5 polisi transparan cocok. Koreksi: tahap 1 belum selesai, siluet pengemudi (polisi dan BMW) belum ada.

- 2 Jan 2027: 5 polisi ada pengemudi (putih, dibiarkan) dan kaca lebih gelap, cocok. Berikutnya pengemudi BMW.

- 2 Jan 2027: pengemudi BMW (DRIVER_B, E46) cocok. Polisi dan BMW sudah ada pengemudi.

- 2 Jan 2027: bangun ulang mobil dari ISO, semua .bin yang dibandingkan SAMA dengan di game.

- 2 Jan 2027: data pengejaran di GLOBAL/ATTRIBUTES.BIN, 22 rekaman pursuitlevels (hash Jenkins): evadetimeout +0x90, FullEngagementCopCount +0x70 dari (penunjuk+128). Arti angka dan urutan heat belum terbukti.

- 2 Jan 2027: aturan polisi (default.xbe 0x28e50): batas = min(batas aivehicle x1.1, top pemain x ec57e16b x1.2). km/j, laju/aksel: midsize 280 1.6/1.05, ghost 310 1.15/1.09, gto 325 1.2/1.1, gtoghost 350 1.25/1.15, sporthench 400 1.3/1.2. Heat per Blacklist (race_bin): 15-13=2, 12-09=3, 08-05=4, 04-01=5.

## 2 Jan 2027 - copmidsize mengejar di jalur (uji c033c5d)
- Polisi jalan normal, tidak menabrak, laju mengikuti pemain.
- Belum terbukti: arah roda depan (tidak kelihatan, roda hitam).
- Terbuka: polisi diam saat pemain dekat; belum bebas dari jalur traffic.

## 2 Jan 2027 - polisi kemudi dekat (uji a260d24 s.d. 13f6fd7), disimpan
- Isi: kemudi dekat, badan padat, kemudi pintar + mundur, jarak pandang 151 m dan waktu lolos 20 dtk (heat_01 pursuitlevels ISO). Hanya copmidsize yang mengejar.
- Terlapor: lebih baik, ikut masuk shortcut.
- Belum terbukti/diuji penuh: mundur, tembus traffic, belok halus, waktu lolos, FPS.
- pursuitlevels: blok +0; evadetimeout heat 1-5 = 20/45/75/90/120, frontLOS = rearLOS = 151.
