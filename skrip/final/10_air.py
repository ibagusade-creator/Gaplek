# pakai: python3 10_air.py berkas_keluaran (perlu mw_list.txt, mw_idx.csv di HOME)
import csv,re,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','arsip'))
import t2,e10
E=e10.E
base={int(m.group(1)):int(l.split()[1]) for l in open(E('~/mw_list.txt')) for m in [re.search(r'ZZDATA(\d+)\.BIN',l,re.I)] if m}
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
f=open(__import__('os').environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso'),'rb')
f.seek((base[int(r[1])]+int(r[2]))*2048);T=t2.olah(f.read(int(r[3])))[1]
bingkai={}
for w,ht,fm,d,nm,_ in T.values():
    m=re.match(r'ANM_WATERA_(\d{3})',nm.decode('latin1'))
    if m: bingkai[int(m.group(1))]=d[:4096]
assert sorted(bingkai)==list(range(1,14)),'GAGAL: bingkai ketemu %s'%sorted(bingkai)
out=b''
for k in range(1,14):
    d=bingkai[k];assert len(d)==4096,'GAGAL: ukuran bingkai %d'%k
    for q in range(0,4096,16):
        b=d[q:q+16];out+=b[12:16]+b[8:12]+b[:8]
open(sys.argv[1],'wb').write(out)
print('OK air byte',len(out))
