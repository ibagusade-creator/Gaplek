# pakai: python3 08_bayang.py berkas_keluaran (perlu mw_list.txt, mw_idx.csv, penempatan.zip, tiles/tiles.txt di HOME)
import csv,re,struct,zipfile,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','arsip'))
import numpy as np,t2,e10
E=e10.E
base={int(m.group(1)):int(l.split()[1]) for l in open(E('~/mw_list.txt')) for m in [re.search(r'ZZDATA(\d+)\.BIN',l,re.I)] if m}
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
f=open(__import__('os').environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso'),'rb')
f.seek((base[int(r[1])]+int(r[2]))*2048);A=f.read(int(r[3]));T=t2.olah(A)[1]
Z=zipfile.ZipFile(E('~/penempatan.zip'));sec=Z.read('sections.bin')
M={int(x['hash'],16):x for x in csv.DictReader(Z.read('models.csv').decode().splitlines()) if x['nama'].upper().startswith('SHD')}
Cc=np.array(open(E('~/tiles/tiles.txt')).readline().split()[1:4],float)
tex={};texd=[];cache={};sel={};lihat=set();ntri=0;p_=0;n=0
def masker(h):
    if h in tex: return tex[h]
    i=None
    if h in T and T[h][2]==36:
        w,ht,_,d,_,_=T[h]
        bw,bh=(w+3)//4,(ht+3)//4
        x=np.frombuffer(d,'u1',bw*bh*16).reshape(-1,16)[:,:8]
        al=np.stack([x&15,x>>4],2).reshape(bh,bw,4,4).swapaxes(1,2).reshape(bh*4,bw*4)[:ht,:w]
        if w>=128 and ht>=128 and w%128==0 and ht%128==0:
            al=al.reshape(128,ht//128,128,w//128).mean((1,3))
        else:
            al=al[np.arange(128)*ht//128][:,np.arange(128)*w//128]
        al=np.rint(al).astype('u1')
        i=len(texd);texd.append((al[:,0::2]|(al[:,1::2]<<4)).tobytes())
    tex[h]=i
    return i
def pasang(h,m,pv):
    global ntri
    if h not in cache:
        o=int(M[h]['objek']);cache[h]=e10.model(A[o:o+int(M[h]['panjang'])])[1]
    for W,tri,th in cache[h]:
        i=masker(th)
        if i is None: continue
        P=W[:,3:6].astype(float)@m+pv
        R=np.zeros(len(W),[('uv','<f4',2),('c','<u4'),('p','<f4',3)])
        R['uv']=W[:,0:2];R['c']=np.frombuffer(W[:,2].tobytes(),'<u4')
        R['p']=(P-Cc+[0,0,0.06])*0.05
        X=R[tri];c=np.floor(X['p'][:,:,:2].mean(1)/5.0).astype(int)
        u,inv=np.unique(c,axis=0,return_inverse=True);inv=inv.ravel()
        for k in range(len(u)):
            G=X[inv==k]
            sel.setdefault((int(u[k][0]),int(u[k][1])),{}).setdefault(i,[]).append(G.ravel())
        ntri+=len(tri)
while p_<len(sec):
    d=[]
    for k in range(4):
        l=struct.unpack_from('<I',sec,p_)[0];d.append(sec[p_+4:p_+4+l]);p_+=4+l
    O=d[1][len(d[1])%72:];I=d[2][len(d[2])%64:]
    for q in range(0,len(I),64):
        t=I[q:q+64];h=struct.unpack_from('<I',O,72*struct.unpack_from('<H',t,62)[0]+28)[0]
        key=(h,t[:24],t[32:44])
        if h not in M or key in lihat: continue
        lihat.add(key)
        pasang(h,np.frombuffer(t,'<i2',9,44).reshape(3,3)/8192,np.array(struct.unpack_from('<3f',t,32)))
        n+=1
        if n%1000==0: print('bayangan',n,flush=True)
assert sel and texd,'GAGAL: tidak ada bayangan'
x0=min(k[0] for k in sel);y0=min(k[1] for k in sel)
nx=max(k[0] for k in sel)-x0+1;ny=max(k[1] for k in sel)-y0+1
assert nx*ny<200000,'GAGAL: petak %d x %d'%(nx,ny)
awal=4+12+8+8*nx*ny
grid=np.zeros((nx*ny,2),'<u4');badan=[];o=awal+8192*len(texd);besar=0
for (x,y),g in sorted(sel.items()):
    hd=[];vs=[]
    for i,L in g.items():
        X=np.concatenate(L)
        for k in range(0,len(X),60000):
            hd.append(struct.pack('<2I',i,len(X[k:k+60000])));vs.append(X[k:k+60000].tobytes())
    c=struct.pack('<I',len(hd))+b''.join(hd)+b''.join(vs)
    grid[(y-y0)*nx+(x-x0)]=(o,len(c));o+=len(c);badan.append(c);besar=max(besar,len(c))
assert besar<1000000,'GAGAL: petak terlalu besar %d'%besar
with open(sys.argv[1],'wb') as w:
    w.write(b'MWBY'+struct.pack('<3I2f',nx,ny,len(texd),x0*5.0,y0*5.0)+grid.tobytes()+b''.join(texd)+b''.join(badan))
print('OK bayang segitiga',ntri,'tekstur',len(texd),'byte',o)
