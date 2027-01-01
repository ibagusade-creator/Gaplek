# pakai: bash 02_mobil.sh [folder_hasil]  -> car4.bin, tex4.bin
set -e
D=$(cd "$(dirname "$0")" && pwd)
export HOME=${1:-$HOME}
bash $D/01_daftar.sh $HOME
python3 - <<'PY'
import os,re,struct
h=os.path.expanduser('~/')
base={}
for l in open(h+'mw_list.txt'):
    m=re.match(r'(\d+) (\d+) NFS/ZZDATA(\d+)\.BIN',l)
    if m: base[int(m[3])]=int(m[2])*2048
r=next(x for x in (l.strip().split(',') for l in open(h+'mw_idx.csv')) if x[0]=='c0889415')
f=open(__import__('os').environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso'),'rb')
f.seek(base[int(r[1])]+int(r[2])*2048); d=f.read(int(r[3]))
open(h+'BMWM3GTRE46_GEOM.BIN','wb').write(d[:8+struct.unpack_from('<I',d,4)[0]])
PY
python3 $D/../arsip/jd.py 9c13b48d
python3 $D/../arsip/zc6.py
python3 -B $D/16_lampu_traffic.py $HOME   # -> lampu_traffic.bin, ikut disalin
