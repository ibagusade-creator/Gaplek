# pakai: bash skrip/uji.sh kirim "pesan" | cocok | batal
set -e
cd "$(dirname "$0")/.."
G=${G:-/storage/emulated/0/IDM/PSP/GAME/MWVIEW}
U=${U:-https://github.com/ibagusade-creator/Gaplek/releases/download/eboot-uji}
cabang=$(git rev-parse --abbrev-ref HEAD)
case "$1" in
kirim)
    [ "$cabang" = uji ] || git checkout -B uji
    git add -u; git add main.c skrip/final
    git diff --cached --quiet || git commit -m "Uji: ${2:-perubahan}"
    git push -f origin uji
    sha=$(git rev-parse HEAD)
    echo "Menunggu GitHub membangun EBOOT (paling lama 15 menit)..."
    n=0
    until [ "$(curl -fsSL "$U/versi.txt" 2>/dev/null)" = "$sha" ]; do
        n=$((n+1))
        [ $n -lt 90 ] || { echo "GAGAL: EBOOT belum ada. Cek tab Actions di GitHub."; exit 1; }
        sleep 10
    done
    curl -fsSL -o "$G/EBOOT.baru" "$U/EBOOT.PBP"
    [ -f "$G/EBOOT.PBP.utama" ] || cp "$G/EBOOT.PBP" "$G/EBOOT.PBP.utama"
    mv "$G/EBOOT.baru" "$G/EBOOT.PBP"
    echo "TERPASANG: EBOOT uji ${sha%${sha#???????}}" ;;
cocok)
    [ "$cabang" = uji ] || { echo "GAGAL: tidak sedang menguji"; exit 1; }
    git checkout main; git merge --ff-only uji; git push origin main
    rm -f "$G/EBOOT.PBP.utama"; echo "COCOK: sudah masuk main" ;;
batal)
    [ "$cabang" = uji ] || { echo "GAGAL: tidak sedang menguji"; exit 1; }
    git checkout main
    [ ! -f "$G/EBOOT.PBP.utama" ] || mv "$G/EBOOT.PBP.utama" "$G/EBOOT.PBP"
    echo "BATAL: main dan EBOOT lama dipakai lagi" ;;
*) echo 'pakai: bash skrip/uji.sh kirim "pesan" | cocok | batal'; exit 1 ;;
esac
