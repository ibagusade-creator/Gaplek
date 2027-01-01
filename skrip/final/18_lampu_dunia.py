# pakai: python3 -B 18_lampu_dunia.py folder_hasil -> lampu_dunia.bin (perlu mw_list.txt, mw_idx.csv, penempatan.zip, tiles/tiles.txt di HOME)
# isi: 'MWLD', jumlah, lalu per lampu: x y z (koordinat game), jenis (0 tiang, 1 lalu lintas, 2 kedip, 3 mata kucing, 4 chevron, 9 lain)
import csv,re,struct,zipfile,os,sys
import numpy as np
E=os.path.expanduser
base={int(m.group(1)):int(l.split()[1]) for l in open(E('~/mw_list.txt')) for m in [re.search(r'ZZDATA(\d+)\.BIN',l,re.I)] if m}
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
f=open(os.environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso'),'rb')
f.seek((base[int(r[1])]+int(r[2]))*2048);A=f.read(int(r[3]))
Z=zipfile.ZipFile(E('~/penempatan.zip'));sec=Z.read('sections.bin')
Cc=np.array(open(E('~/tiles/tiles.txt')).readline().split()[1:4],float)
def jalan(a,z,o):
    while a+8<=z:
        i,l=struct.unpack_from('<II',A,a);b=a+8
        if b+l>z: return
        if i==0x134011:
            h=A[b:b+l].lstrip(b'\x11')
            o['M']=np.array(struct.unpack_from('<16f',h,64)).reshape(4,4)
        if i==0x13401A:
            for q in range(b+l%80,b+l,80): o['p'].append(struct.unpack_from('<3f',A,q+64))
        if i&0x80000000: jalan(b,b+l,o)
        a=b+l
L={};nama={}
for x in csv.DictReader(Z.read('models.csv').decode().splitlines()):
    o={'p':[]};s=int(x['objek']);jalan(s,s+int(x['panjang']),o)
    if not o['p']: continue
    h=int(x['hash'],16);nama[h]=x['nama']
    M=o['M'];L[h]=(np.array(o['p'])-M[3,:3])@np.linalg.inv(M[:3,:3])
def jenis(n):
    for j,k in enumerate(('MEDIANPOLE','TRAFFICLIGHT','FLASHLIGHT','CATSEYE','CHEVR')):
        if k in n: return j
    return 9
out={};hit={h:0 for h in L};p=0
while p<len(sec):
    d=[]
    for k in range(4):
        l=struct.unpack_from('<I',sec,p)[0];d.append(sec[p+4:p+4+l]);p+=4+l
    O=d[1][len(d[1])%72:];I=d[2][len(d[2])%64:]
    for q in range(0,len(I),64):
        t=I[q:q+64];h=struct.unpack_from('<I',O,72*struct.unpack_from('<H',t,62)[0]+28)[0]
        if h not in L: continue
        pv=np.array(struct.unpack_from('<3f',t,32))
        m=np.array(struct.unpack_from('<9h',t,44)).reshape(3,3)/8192
        for w in L[h]@m+pv:
            key=tuple(int(v) for v in np.rint(w*10))
            if key not in out: out[key]=(w,jenis(nama[h]));hit[h]+=1
for h in sorted(L,key=lambda h:nama[h]):
    print(nama[h],'lampu',hit[h],'lokal',*np.round(L[h][0],1))
open(os.path.join(sys.argv[1],'lampu_dunia.bin'),'wb').write(b'MWLD'+struct.pack('<I',len(out))+b''.join(struct.pack('<3fI',*((w-Cc)*0.05),j) for w,j in out.values()))
print('OK lampu_dunia',len(out))
