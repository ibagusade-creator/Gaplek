# pakai: bash 04_peta.sh [folder_hasil]  -> penempatan.zip, texkota.bin
set -e
D=$(cd "$(dirname "$0")" && pwd)
export HOME=${1:-$HOME}
bash $D/01_daftar.sh $HOME
python3 $D/../arsip/p1.py
python3 $D/../arsip/t2.py
