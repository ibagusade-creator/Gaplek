# pakai: bash 04_peta.sh [folder_hasil]  -> penempatan.zip, texkota.bin, vis.bin, tiles/
set -e
D=$(cd "$(dirname "$0")" && pwd)
export HOME=${1:-$HOME}
bash $D/01_daftar.sh $HOME
python3 - <<'PY'
import os,re
h=os.path.expanduser('~/')
base={}
for l in open(h+'mw_list.txt'):
    m=re.match(r'(\d+) (\d+) NFS/ZZDATA(\d+)\.BIN',l)
    if m: base[int(m[3])]=int(m[2])*2048
r=next(x for x in (l.strip().split(',') for l in open(h+'mw_idx.csv')) if x[0]=='a620e008')
f=open(__import__('os').environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso'),'rb')
f.seek(base[int(r[1])]+int(r[2])*2048+93640)
open(h+'vis.bin','wb').write(f.read(103584))
PY
V=/storage/emulated/0/Gapleknfs/vis.bin
[ -f $V ] || { mkdir -p ${V%/*} && cp $HOME/vis.bin $V; }
for s in p1 t2 e10 e11 e12; do echo "== $s"; python3 $D/../arsip/$s.py; done
python3 -B - $D <<'PY'
import sys,os,numpy as np
sys.path.insert(0,sys.argv[1]); import dinding as d
h=os.path.expanduser('~/tiles/')
Cc=np.array(open(h+'tiles.txt').readline().split()[1:4],float)
d.berkas(d.dinding(d.blok_carp(d.ISO),Cc),h+'dinding.bin')
PY
python3 -B $D/18_lampu_dunia.py $HOME # -> lampu_dunia.bin, ikut disalin
python3 -B $D/19_jejak.py $HOME # -> glow02.bin, ikut disalin
python3 -B $D/20_hud.py $HOME # -> hud2.bin, ikut disalin
