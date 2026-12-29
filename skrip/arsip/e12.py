# benda yang bisa ditabrak -> tiles/benda.bin
import csv,re,struct,zipfile,os
import numpy as np
from e10 import E,SC,model,ids,BENDA
K='^XO_(TRAFFICCONE|ROADSIGN|PHONE|BUSSHELTER|PARKBENCH|PARKINGBOOTH|PARKINGMETER|HYDRANT|NEWSPAPER|GARBAGE|TRASHCAN|CRASHBARREL|WATERBARREL|OILBARREL|BARREL|BOLLARD|TOLLBOOTH|DONUT|SIGNHARDHAT|SIGNBLOCK|BEACHSCAFFOLD|ROSEWATERTOWER|IF_WATERTOWER|CAMPUS_BREAKDOOR|CT_CAMPUSSMACKTREE)|^XS_(SCAFFOLD|STOPSIGN)|SAPLING|SMACK'
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
f=open(__import__('os').environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso'),'rb')
f.seek((base[int(r[1])]+int(r[2]))*2048);A=f.read(int(r[3]))
Z=zipfile.ZipFile(E('~/penempatan.zip'));sec=Z.read('sections.bin')
M={int(x['hash'],16):(x['nama'],int(x['objek']),int(x['panjang'])) for x in csv.DictReader(Z.read('models.csv').decode().splitlines())}
ada=ids(E('~/texkota.bin'))
Cc=np.array([float(v) for v in open(E('~/tiles/tiles.txt')).readline().split()[1:4]],np.float32)
p=0;seen=set();models=[];idx={};inst=[]
L=[];G={}
while p<len(sec):
    d=[]
    for k in range(4):
        l=struct.unpack_from('<I',sec,p)[0];d.append(sec[p+4:p+4+l]);p+=4+l
    O=d[1][len(d[1])%72:];I=d[2][len(d[2])%64:]
    for q in range(0,len(I),64):
        t=I[q:q+64];k=struct.unpack_from('<H',t,62)[0]
        h=struct.unpack_from('<I',O,72*k+28)[0]
        key=(h,t[:24],t[32:44])
        if h not in M or key in seen: continue
        seen.add(key)
        if re.search('GUARDRAIL|BARRRAIL|BARRIER|WALLGUARD|CHAINFENCEA|CHAINLINKA8M|BARBWIREFENCE[BC]',M[h][0]) and not re.search('TRACKBARRIER',M[h][0]) and not re.search(BENDA,M[h][0]):
            if h not in G:
                off,ln=M[h][1:];ps=model(A[off:off+ln])[1]
                G[h]=np.concatenate([W[:,3:6] for W,_,_ in ps]) if ps else None
            if G[h] is not None:
                mt=np.array(struct.unpack_from('<9h',t,44),np.float32).reshape(3,3)/8192
                o=(np.array(struct.unpack_from('<3f',t,32),np.float32)-Cc)*SC
                V=(G[h]@mt)[:,:2]*SC;c=V.mean(0)
                u=np.linalg.eigh(np.cov((V-c).T))[1][:,1];d=(V-c)@u
                L.append(struct.pack('<5f',*(o[:2]+c+u*d.min()),*(o[:2]+c+u*d.max()),o[2]))
        if not re.search(BENDA,M[h][0]): continue
        if h not in idx:
            off,ln=M[h][1:];ps=model(A[off:off+ln])[1]
            idx[h]=len(models) if ps else -1
            if ps: models.append(ps)
        if idx[h]<0: continue
        pv=np.array(struct.unpack_from('<3f',t,32),np.float32)
        mt=np.array(struct.unpack_from('<9h',t,44),np.float32).reshape(3,3)/8192
        V=np.concatenate([W[:,3:6] for W,_,_ in models[idx[h]]])@mt
        kls=4 if re.search('GLSDOOR|BUSSTATIONUPWINDOW|CAMPUS_BREAKDOOR|CLUBHOUSE_DOOR|LOWGLASSRAIL',M[h][0]) else 2 if re.search('WATERBARREL|CRASHBARREL|TOLLBOOTH',M[h][0]) else 1 if re.search('GARBAGE|TRASHCAN',M[h][0]) else 3 if re.search('FRATPICKET|WOODEN_SLATFENCE|BARBWIREFENCE|BARBFENCE|CHAINLINK|CHAINFENCE|OILLINK|PRISONWALLC|RAILROADARM',M[h][0]) else 0
        inst.append(struct.pack('<I15f',idx[h]|(kls<<16),*mt.ravel(),*((pv-Cc)*SC),
            float(np.hypot(V[:,0],V[:,1]).max())*SC,float(V[:,2].min())*SC,float(V[:,2].max())*SC))
tri=0
with open(E('~/tiles/benda.bin'),'wb') as w:
    w.write(b'MWBD'+struct.pack('<2I',len(models),len(inst)))
    for ps in models:
        w.write(struct.pack('<I',len(ps)))
        for W,t,th in ps:
            u,inv=np.unique(t,return_inverse=True);inv=inv.ravel().astype('<u2')
            assert len(u)<65536
            V=W[u].copy();V[:,3:6]*=SC;tri+=len(inv)//3
            w.write(struct.pack('<3I',len(u),len(inv),th if th in ada else 0))
            w.write(V.astype('<f4').tobytes()+inv.tobytes()+b'\0\0'*(len(inv)&1))
    w.write(b''.join(inst))
print('model',len(models),'benda',len(inst),'segitiga model',tri,'KB',os.path.getsize(E('~/tiles/benda.bin'))//1024)
P=E('~/pagar_jalan.bin')
B=open(P,'rb').read() if os.path.exists(P) else b''
L+=[B[i:i+20] for i in range(0,len(B),20)]
assert len(L)<=12000,'garis terlalu banyak: %d'%len(L)
with open(E('~/tiles/garis.bin'),'wb') as w: w.write(b'MWGR'+struct.pack('<I',len(L))+b''.join(L))
print('garis',len(L))
