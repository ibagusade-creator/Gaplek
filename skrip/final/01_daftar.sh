# pakai: bash 01_daftar.sh [folder_hasil]  (bawaan: HOME, menimpa)
set -e
ISO=${ISO:-/storage/emulated/0/MostWanted/NFSBLACKp.iso}
S=$(cd "$(dirname "$0")/../arsip" && pwd)
export HOME=${1:-$HOME}
python3 $S/xl.py $ISO > $HOME/mw_list.txt
python3 - $ISO <<'PY'
import os,sys
h=os.path.expanduser('~/')
f=open(sys.argv[1],'rb')
for l in open(h+'mw_list.txt'):
    s,sek,p=l.split(None,2)
    if p.strip()=='NFS/ZDIR.BIN':
        f.seek(int(sek)*2048); open(h+'ZDIR.BIN','wb').write(f.read(int(s)))
PY
python3 $S/zc.py
python3 $S/zn.py
python3 $S/zx.py
