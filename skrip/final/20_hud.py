# pakai: python3 20_hud.py folder_hasil -> hud2.bin + hud2.png (HUD free roam dari ISO)
# perlu mw_list.txt, mw_idx.csv di HOME. Set takometer 00 sebagai bawaan (DUGAAN).
import os,sys,io,re,struct
from PIL import Image,ImageChops
D=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]
g={'__file__':D+'/12_taksi.py'}; _a=sys.argv
sys.argv=['12_taksi.py','-']
exec(open(D+'/12_taksi.py').read().split('# tekstur')[0],g); sys.argv=_a
rekaman,jdlz=g['rekaman'],g['jdlz']

def potongan(d):
    c={}
    def w(s,e):
        while s+8<=e:
            i,l=struct.unpack_from('<II',d,s)
            if s+8+l>e: return
            if i&0x80000000: w(s+8,s+8+l)
            elif i: c.setdefault(i,[]).append(d[s+8:s+8+l])
            s+=8+l
    w(0,len(d)); return c
def sebar(x,y,L,T):
    r=s=0; b=1
    while b<L or b<T:
        if b<L: r|=((x&b)!=0)<<s; s+=1
        if b<T: r|=((y&b)!=0)<<s; s+=1
        b<<=1
    return r
def gambar(e,px,po,ps):
    W,H=struct.unpack_from('<HH',e,68); f=e[74]
    if f in (0x22,0x24):
        n=W*H//2 if f==0x22 else W*H
        hd=b'DDS '+struct.pack('<7I',124,0x81007,H,W,n,0,1)+bytes(44)+struct.pack('<2I4s5I',32,4,b'DXT1' if f==0x22 else b'DXT3',0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)
        return Image.open(io.BytesIO(hd+px[:n])).convert('RGBA')
    assert f in (0x08,0x81) and ps==1024,'GAGAL: format tekstur %02x'%f
    o=bytearray()
    for y in range(H):
        for x in range(W):
            c=px[sebar(x,y,W,H)]*4; o+=bytes((po[c+2],po[c+1],po[c],po[c+3]))
    return Image.frombytes('RGBA',(W,H),bytes(o))
def nama(e): return e[12:36].split(b'\0')[0].decode()
def tpk(d,mau,T):
    # tekstur biasa (33310004)
    c=potongan(d)
    for A,B in zip(c.get(0x33310004,[]),c.get(0x33320002,[])):
        B=B.lstrip(b'\x11')
        for k in range(len(A)//124):
            e=A[124*k:124*k+124]
            if nama(e) not in mau: continue
            x=struct.unpack('<31I',e); T[nama(e)]=gambar(e,B[x[12]:x[12]+x[14]],B[x[13]:x[13]+x[15]],x[15])
def tpk_padat(d,mau,T):
    # tekstur terkompresi satu-satu (33310003)
    c=potongan(d); H=c[0x33310003][0]; B=c[0x33320002][0].lstrip(b'\x11')
    R=[struct.unpack_from('<6I',H,24*i) for i in range(len(H)//24)]
    b0=min(r[1] for r in R)
    for h,off,sz,usz,a,b in R:
        u=jdlz(B[off-b0:off-b0+sz]); e=u[-184:][:124]
        if nama(e) in mau: T[nama(e)]=gambar(e,u[:-184],b'',0)

# ---- tata letak dari HUD_SingleRace.fng
F=next(x for x in potongan(rekaman('5aa35c92'))[0x00030203] if b'HUD_SingleRace.fng' in x[:200])
def blok(t):
    i=F.find(t); assert i>=0,'GAGAL: '+t.decode(); return F[i+8:i+8+struct.unpack_from('<I',F,i+4)[0]]
NM,RQ=blok(b'RsNm'),blok(b'RsRq')
res=[NM[struct.unpack_from('<I',RQ,8+24*r)[0]:].split(b'\0')[0].decode() for r in range(struct.unpack_from('<I',RQ,0)[0])]
O=[]
for m in re.finditer(rb'Obj[DC]',F):
    p=m.start()+8; akhir=p+struct.unpack_from('<I',F,m.start()+4)[0]; t={}
    while p+4<=akhir:
        n=struct.unpack_from('<H',F,p+2)[0]; t[F[p:p+2]]=F[p+4:p+4+n]; p+=4+n
    if b'SA' in t and b'OP' in t: O.append(t)
G={struct.unpack_from('<I',t[b'OP'])[0]:t for t in O}
def objek():
    for t in O:
        if struct.unpack('<I',t[b'Ot'])[0]!=1: continue
        r=struct.unpack_from('<I',t[b'OP'],12)[0]
        if r>=len(res): continue
        f=struct.unpack_from('<13f',t[b'SA'],16); x,y=f[3],f[4]; q=t
        while b'PA' in q:
            i=struct.unpack_from('<I',q[b'PA'])[0]
            if i not in G: break
            q=G[i]; p=struct.unpack_from('<13f',q[b'SA'],16); x+=p[3]; y+=p[4]
        yield res[r].rsplit('.',1)[0].upper(),x,y,f,struct.unpack_from('<4i',t[b'SA'],0)
OB=list(objek())
def cari(n,x,y,jumlah=1,tol=3):
    h=[o for o in OB if o[0]==n and abs(o[1]-x)<=tol and abs(o[2]-y)<=tol]
    u={tuple(round(v,2) for v in o[3][3:12]):o for o in h}
    assert len(u)==jumlah,'GAGAL: %s ada %d, harus %d'%(n,len(u),jumlah)
    return list(u.values())

# peran: 0 diam, 1 jarum rpm, 2 jarum turbo, 3 garis rpm, 4 nitro, 5 heat, 6 slow motion, 7 peta
oranye=cari('TAC_FILL_00',221,141)[0][4]
E=[]
k=272/480
def pakai(tex,o,peran=0,param=0,warna=None,alfa=None):
    n,x,y,f,c=o
    b,gg,r,a=c
    if warna: b,gg,r=warna[:3]
    if alfa is not None: a=alfa
    w,h=f[10],f[11]; qx,qy,qz,qw=f[6:10]
    m=[1-2*(qy*qy+qz*qz),2*(qx*qy-qz*qw),2*(qx*qy+qz*qw),1-2*(qx*qx+qz*qz)]
    if w<0: m[0],m[2]=-m[0],-m[2]
    if h<0: m[1],m[3]=-m[1],-m[3]
    if peran in (1,2): m=[1,0,0,1]   # sudut jarum diatur game
    X=480-(320-x)*k if x>0 else (320+x)*k
    E.append((tex,peran,param,X,136+y*k,abs(w)*k,abs(h)*k,m,(r,gg,b,a)))
pakai('MINIMAP_BACKING_COLOR',cari('MINIMAP_BACKING_COLOR',-221,139)[0],7)
for o in cari('METER_BACKING',-221,139,2): pakai('METER_BACKING',o,5)
pakai('TACH_FILL_00',cari('TAC_FILL_00',221,141)[0])
for o in cari('METER_BACKING2',221,141,2): pakai('METER_BACKING2',o)
garis=cari('3RDPERSON_8000LINES',221,139)[0]
for rpm in (7000,8000,9000,10000): pakai('%d_LINES_00'%rpm,garis,3,rpm)
pakai('TURBO_LINES_00',cari('TURBO_LINES',221,190)[0])
pakai('N20_ICON',cari('N20_ICON',155,205)[0],4)
pakai('HEAT_ICON',cari('HEAT_ICON',-290,77)[0],5,warna=oranye)
pakai('SHIFT_UP_ICON',cari('SHIFT_UP_ICON',-277,86)[0],5,warna=oranye)
pakai('PERSUIT_ICON',cari('PERSUIT_ICON',287,75)[0],6,warna=oranye)
pakai('SHIFT_UP_ICON',cari('SHIFT_UP_ICON',276,86)[0],6,warna=oranye)
pakai('TURBO_NEEDLE_00',cari('TURBO_NEEDLE',220,141)[0],2)
pakai('TACH_NEEDLE_00',cari('RPM_NEEDLE',221,140)[0],1)

# ---- tekstur
mau={e[0] for e in E}; T={}
for kode in ('4c937012','5a914411','f2a13140'): tpk(rekaman(kode),mau,T)
tpk_padat(rekaman('91b58860'),mau,T)

# angka takometer asli (DXT3 128x64, tabel glyph FNTX)
with open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb') as f:
    f.seek(2913029056);h=f.read(16);assert h[:4]==b'JDLZ'
    f.seek(2913029056);t=jdlz(f.read(struct.unpack_from('<I',h,12)[0]))
S=Image.frombytes('RGBA',(128,64),t[:8192],'bcn',2)
A=Image.new('RGBA',(256,32))
G=[(13,20,3,1),(3,22,1,23),(13,20,31,1),(12,20,45,1),(13,22,5,23),(13,20,72,1),(13,20,86,1),(12,21,114,1),(13,20,58,1),(13,20,17,1),(13,23,19,23),(13,20,100,1)]
for i,(w,h,u,v) in enumerate(G): A.paste(S.crop((u,v,u+w,v+h)),(i*16+14-w,6))
T['TAC_NUMBERS']=A;mau.add('TAC_NUMBERS')
k=272/480
T['TAC_DELAPAN']=A.crop((128,0,144,32));mau.add('TAC_DELAPAN')
def taruh(tex,peran,param,x,y,alfa,sk=1.0):
    E.append((tex,peran,param,480-(320-x)*k,136+y*k,16*k*sk,32*k*sk,[1.0,0.0,0.0,1.0],(30,18,8,alfa)))
POS=[(8,0,204,167,1.0),(8,1,221,167,1.0),(8,2,238,167,1.0),(9,0,225,118,0.6)]
for peran,param,x,y,sk in POS: taruh('TAC_DELAPAN',0,0,x,y,45,sk)
for peran,param,x,y,sk in POS: taruh('TAC_NUMBERS',peran,param,x,y,255,sk)
pakai('SHIFT_UP_ICON',cari('SHIFT_UP_ICON',215,120)[0],warna=(30,18,8),alfa=255)
# satuan KM/H & MPH dari FONT_MW_BODY (rekaman 4c815791, tabel FNTX)
fd=rekaman('4c815791')
if fd[:4]==b'JDLZ': fd=jdlz(fd)
fo=fd.find(b'FNTX'); assert fo>=0,'GAGAL: FNTX'
mau.add('FONT_MW_BODY'); tpk(fd,mau,T)
if 'FONT_MW_BODY' not in T:
    T['FONT_MW_BODY']=Image.open('/storage/emulated/0/Gapleknfs/probe/font_FONT_MW_BODY.png')
fb=T['FONT_MW_BODY']; fa=fb.getchannel('A') if 'A' in fb.getbands() else fb.convert('L')
FW,FH=fa.size
GS={}
for i in range(256):
    pos=fo+128+16*i
    if pos+16>len(fd): break
    code,w,h,u,v=struct.unpack_from('<HBBHH',fd,pos)
    if code>0x7e: break
    if code==0 and GS: break
    dx=fd[pos+9]-(256 if fd[pos+9]>127 else 0)
    dy=fd[pos+10]-(256 if fd[pos+10]>127 else 0)
    if 32<=code<=0x7e and w>0 and h>0: GS[chr(code)]=(w,h,u,v,dx,dy,fd[pos+14])
NUV=any(u+w>FW or v+h>FH for _,_,u,v,_,_,_ in GS.values())
def gurat(s):
    xs=[];ys=[];cx=0;laid=[]
    for ch in s:
        w,h,u,v,dx,dy,adv=GS[ch]
        uu=(u*FW)//65536 if NUV else u; vv=(v*FH)//65536 if NUV else v
        m=fa.crop((uu,vv,uu+w,vv+h)); laid.append((cx+dx,dy,m))
        xs+=[cx+dx,cx+dx+w]; ys+=[dy,dy+h]; cx+=adv if adv>0 else w+dx
    x0,y0=min(xs),min(ys)
    out=Image.new('L',(max(1,max(xs)-x0),max(1,max(ys)-y0)),0)
    for a1,b1,m in laid: out.paste(m,(a1-x0,b1-y0))
    return out
UT=6
for nm,ua,rb in (('TAC_MPH',0,4.2),('TAC_KMH',1,5.5)):
    twd=round(UT*rb)
    mk=gurat('MPH' if not ua else 'KM/H').resize((twd,UT),Image.LANCZOS).point(lambda a:255 if a>110 else 0)
    pw=1<<(twd-1).bit_length(); mp=Image.new('L',(pw,8),0); mp.paste(mk,((pw-twd)//2,1)); im2=Image.new('RGBA',(pw,8),(245,245,245,0)); im2.putalpha(mp)
    T[nm]=im2; mau.add(nm)
    E.append((nm,10,ua,round(480-(320-221)*k),round(136+180*k)+3,pw,8,[1.0,0.0,0.0,1.0],(245,245,245,255)))
mau.discard('FONT_MW_BODY'); T.pop('FONT_MW_BODY',None)
assert len(E)<=64 and len(mau)<=32,'GAGAL: kebanyakan'
assert mau<=set(T),'GAGAL: tekstur kurang %s'%(mau-set(T))
urut=sorted(mau)
os.makedirs(OUT,exist_ok=True)
o=b'MWHD'+struct.pack('<I',len(urut))+b''.join(struct.pack('<II',*T[n].size)+T[n].tobytes() for n in urut)
o+=struct.pack('<I',len(E))
for tex,peran,param,x,y,w,h,m,c in E:
    o+=struct.pack('<3i8f4B',urut.index(tex),peran,param,x,y,w,h,*m,*c)
open(OUT+'/hud2.bin','wb').write(o)

# ---- pratinjau (sudut jarum RPM hanya contoh)
S=Image.new('RGBA',(480,272),(110,116,124,255))
for tex,peran,param,x,y,w,h,m,c in E:
    if peran>=8 or (peran==3 and param!=8000): continue
    im=ImageChops.multiply(T[tex],Image.new('RGBA',T[tex].size,c))
    im=im.resize((round(w*4),round(h*4)),Image.BICUBIC)
    if peran==1: im=im.rotate(-66,resample=Image.BICUBIC,expand=True)
    sisi=int((im.width**2+im.height**2)**0.5)+2
    K=Image.new('RGBA',(sisi,sisi)); K.paste(im,((sisi-im.width)//2,(sisi-im.height)//2))
    a,b,cc,d=m; det=a*d-b*cc; ia,ib,ic,idd=d/det,-b/det,-cc/det,a/det; p=sisi/2
    K=K.transform(K.size,Image.AFFINE,(ia,ib,p-ia*p-ib*p,ic,idd,p-ic*p-idd*p),Image.BICUBIC)
    K=K.resize((max(1,round(sisi/4)),)*2,Image.LANCZOS)
    S.alpha_composite(K,(round(x-K.width/2),round(y-K.height/2)))
S.save(OUT+'/hud2.png')
print('tekstur',len(urut),'elemen',len(E))
print('OK',OUT+'/hud2.bin',len(o),'byte')
