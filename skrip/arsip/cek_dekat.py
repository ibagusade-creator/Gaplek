import csv,re,struct,os,shutil,collections,zipfile
import numpy as np
E=os.path.expanduser
T=250.0;SC=0.05;CAP=16000
BENDA='XS_SIGNALAHEAD|^XS_WARN|XS_WARNWINDING|DONOTENTERGATE|WOODEN_SLATFENCE|GLSDOOR|BUSSTATIONUPWINDOW|CAMPUS_BREAKDOOR|CLUBHOUSE_DOOR|LOWGLASSRAIL|ORANGEBUMPER|^XO_(WOODBOXA|TRAFFICCONE|ROADSIGN|PHONE|BUSSHELTER|PARKBENCH|PARKINGBOOTH|PARKINGMETER|HYDRANT|NEWSPAPER|GARBAGE|TRASHCAN|CRASHBARREL|WATERBARREL|OILBARREL|BARREL|BOLLARD|TOLLBOOTH|DONUT|SIGNHARDHAT|SIGNBLOCK|BEACHSCAFFOLD|ROSEWATERTOWER|IF_WATERTOWER|CAMPUS_BREAKDOOR|CT_CAMPUSSMACKTREE)|^XS_(SCAFFOLD|STOPSIGN|TRAFAHEAD|WARNGRAD|WARNLANEMERGER|YEILD)|SAPLING|SMACK|^XS_(MEDIANPOLE|SPEED)|^XO_(STREETLIGHT|TRAFFICLIGHT|LIGHTPOST|RAILROADARM)|BARBWIREFENCE(?![BC])|BARBFENCE|CHAINLINK(?!A8M)|CHAINFENCE(?!A)|OILLINK|PRISONWALLC'
URUT={'TRN':0,'XB':1,'XW':2,'XT':3,'XS':4,'XO':5,'PAN':6,'PANORAMA':7}
PN={}
def dekat(b,G,R=20):
    return any((i,j) in G for i in range(int((b[0]-R)//10),int((b[3]+R)//10)+1) for j in range(int((b[1]-R)//10),int((b[4]+R)//10)+1))
def kids(D,s,e):
    while s+8<=e:
        i,l=struct.unpack_from('<II',D,s)
        if s+8+l>e: break
        if i: yield i,s+8,l
        s+=8+l
def load(vb,mx):
    z=len(vb)-len(vb.lstrip(b'\x11'))
    for st in (36,24):
        pp=next((q for q in range(z,-1,-1) if (len(vb)-q)%st==0),None)
        if pp is None: continue
        nv=(len(vb)-pp)//st
        if nv==0 or mx>=nv: continue
        a=np.frombuffer(vb[pp:pp+nv*st],'<f4').reshape(nv,st//4)
        if np.all(np.abs(a[:,:3])<20000): return a
def model(D):
    nm='';th=[];out=[]
    for j,s,l in kids(D,8,len(D)):
        if j==0x134011: nm=D[s:s+l].lstrip(b'\x11')[160:].split(b'\0')[0].decode('latin1')
        elif j==0x134012: th=[struct.unpack_from('<I',D,q)[0] for q in range(s+l%8,s+l,8)]
        elif j==0x80134100:
            b02=b03=None;b01=[]
            for t,s3,l3 in kids(D,s,s+l):
                if t==0x134b02: b02=D[s3:s3+l3]
                elif t==0x134b03: b03=D[s3:s3+l3]
                elif t==0x134b01: b01.append(D[s3:s3+l3])
            if not(b02 and b03): continue
            pd=len(b02)%96;N=(len(b02)-pd)//96
            cn=[struct.unpack_from('<I',b02,pd+96*n+32)[0]&0xFFFF for n in range(N)]
            ti=[b02[pd+96*n+36] for n in range(N)]
            if 2*sum(cn)>len(b03): continue
            zz=len(b03)-len(b03.lstrip(b'\x11'));ix=np.frombuffer(b03[zz:zz+2*sum(cn)],'<u2').astype(np.int64);off=0
            for n in range(min(N,len(b01))):
                c=cn[n];part=ix[off:off+c];off+=c
                if c%3 or c==0 or len(part)!=c: continue
                a=load(b01[n],int(part.max()))
                if a is None: continue
                W=np.empty((len(a),6),np.float32)
                W[:,0:2]=a[:,4:6];W[:,3:6]=a[:,0:3]
                W[:,2]=(np.frombuffer(a[:,3].tobytes(),'<u4')|np.uint32(0xff000000)).view(np.float32)
                out.append((W,part.reshape(-1,3),th[ti[n]] if ti[n]<len(th) else 0))
    return nm,out
def lari(g):
    r=[];a=0
    for i in range(1,len(g)+1):
        if i==len(g) or g[i]!=g[a]: r.append((3*a,3*(i-a),int(g[a])));a=i
    return r
def ekor(R):
    return b'VIS1'+b''.join(struct.pack('<H',len(r))+b''.join(struct.pack('<IIH',*x) for x in r) for r in R)
def tulis_tampak(OUT,gid,Cc,vis='/storage/emulated/0/Gapleknfs/vis.bin'):
    d=open(vis,'rb').read();p=0;C={}
    while p+8<=len(d):
        i,n=struct.unpack_from('<II',d,p);C[i]=d[p+8:p+8+n];p+=8+n
    v=C[0x34153];D={}
    for m in re.finditer(rb'\x0b\0\0\0\x0b\0\0\0\0\0\0\0',v):
        no,a=struct.unpack_from('<HB',v,m.start()+12);D[no]=set(struct.unpack_from('<%dH'%a,v,m.start()+18))
    c=C[0x34152];p=0;B=[]
    while p<len(c):
        while struct.unpack_from('<I',c,p)[0]==11: p+=4
        no,n=struct.unpack_from('<HB',c,p);q=np.array(struct.unpack_from('<%df'%(2*n),c,p+28),np.float32).reshape(n,2);p+=28+8*n
        if no in D: B.append((no,(q-Cc[:2])*SC))
    w=(len(gid)+31)//32;S=sorted(gid,key=gid.get)
    with open(OUT+'/tampak.bin','wb') as o:
        o.write(b'MWVS'+struct.pack('<3I',len(B),len(gid),w))
        for no,q in B:
            bit=np.zeros(w,np.uint32)
            for k,x in enumerate(S):
                if not x or x&D[no] or no in x: bit[k//32]|=np.uint32(1<<(k%32))
            o.write(struct.pack('<I',len(q))+q.astype('<f4').tobytes()+bit.astype('<u4').tobytes())
    print('tampak wilayah',len(B),'kelompok',len(gid))
def buat(A,sec,models,OUT,ada):
    kunci_w={};asal={};seksi=collections.defaultdict(set);sk={};KC={}
    parts=[];rc=set();tol=set();isi=collections.Counter();st=collections.Counter()
    def pasang(W,tri,h,g=None):
        if h not in ada: h=0
        st['bagian']+=1;st['bertekstur']+=h!=0
        parts.append((W,tri,h))
        if g is not None: kunci_w[id(W)]=g
    for i,s,l in kids(A,0,len(A)):
        if i!=0x80134000: continue
        nm=re.findall(rb'Scenery_([A-Za-z0-9_]+)',A[s+16:s+316])
        if not(nm and b'Road' in nm[0]): continue
        rc.add(s-8)
        for j,s2,l2 in kids(A,s,s+l):
            if j!=0x80134010: continue
            mn,ps=model(A[s2-8:s2+l2])
            if mn.split('_')[0] in ('SHD','PAN','RFL') or 'TRACKBARRIER' in mn or mn=='XB_WALKWAY_1B_00': continue
            for W,tri,h in ps:
                P=W[tri,3:6]
                e=np.linalg.norm(P-np.roll(P,1,axis=1),axis=2)
                if e.max()>150: continue
                ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2
                tri=tri[ar>=0.001*np.maximum(e.max(1)**2,1e-9)]
                if not len(tri): continue
                pasang(W,tri,h,('o',s2-8))
                c=W[tri,3:5].mean(1);u,n=np.unique(np.floor(c/T).astype(int),axis=0,return_counts=True)
                for k,v in zip(u,n): isi[(int(k[0]),int(k[1]))]+=int(v)
    print('kontainer jalan',len(rc),'bagian',len(parts),flush=True)
    GR={(int(x//10),int(y//10)) for W,t,_ in parts for x,y in np.concatenate([W[t,3:5].reshape(-1,2),W[t,3:5].mean(1)])};M={};jalan=set()
    for x in models:
        h=int(x['hash'],16);asal[int(x['objek'])]=h;M[h]=(x['nama'],int(x['objek']),int(x['panjang']))
        if int(x['kontainer']) in rc: jalan.add(h)
    Y={}
    def lod(hs,t):
        u=(hs[2],hs[1],hs[0])
        if 'TREELINE' in M[hs[0]][0]: return u
        mt=np.array(struct.unpack_from('<9h',t,44)).reshape(3,3)/8192
        def bawah(h):
            if h not in Y:
                off,ln=M[h][1:];ps=model(A[off:off+ln])[1]
                Y[h]=np.concatenate([W[:,3:6] for W,_,_ in ps]) if ps else None
            return None if Y[h] is None else (Y[h]@mt)[:,2].min()
        a=bawah(hs[0])
        def cocok(h):
            if h==hs[0]: return True
            if h not in M: return False
            z=bawah(h)
            return a is None or z is None or a-z<=2
        return tuple(h for h in u if cocok(h))
    p=0;seen=set();cand=[]
    while p<len(sec):
        d=[]
        for k in range(4):
            l=struct.unpack_from('<I',sec,p)[0];d.append(sec[p+4:p+4+l]);p+=4+l
        O=d[1][len(d[1])%72:];I=d[2][len(d[2])%64:]
        no=struct.unpack_from('<I',d[0],12)[0]
        for q in range(0,len(I),64):
            t=I[q:q+64];k=struct.unpack_from('<H',t,62)[0]
            hs=struct.unpack_from('<3I',O,72*k+28)
            seksi[hs[0]].add(no)
            b=struct.unpack_from('<6f',t)
            if max(b[0]--2,-2-b[3],0)<40 and max(b[1]-4168,4168-b[4],0)<40:
             N=M[hs[0]][0] if hs[0] in M else '%08x'%hs[0]
             s='TAKDIKENAL' if hs[0] not in M else 'JALAN' if hs[0] in jalan else 'JENIS' if N.split('_')[0] not in URUT else 'SARING' if 'TRACKBARRIER' in N or N=='XB_WALKWAY_1B_00' or re.search(BENDA,N) else 'LOLOS'
             if 'CHEVR' in N: print('CEK',N,'di',round((struct.unpack_from('<f',t,32)[0]-4222.4)*0.05,1),round((struct.unpack_from('<f',t,36)[0]-3430)*0.05,1),'seksi',no,'tanda',t[24:32].hex(),flush=True)
            if hs[0] not in M or hs[0] in jalan: continue
            kat=M[hs[0]][0].split('_')[0]
            if kat not in URUT or 'TRACKBARRIER' in M[hs[0]][0] or M[hs[0]][0]=='XB_WALKWAY_1B_00' or re.search(BENDA,M[hs[0]][0]): continue
            bb=struct.unpack_from('<6f',t);key=(hs[0],t[:24],t[32:44])
            if 'TREELINE' in M[hs[0]][0] and bb[0]<=3746.9<=bb[3] and bb[1]<=1026.8<=bb[4]: print('buang',M[hs[0]][0]); continue
            if M[hs[0]][0]=='XB_BUILDINGWALKWAYB_1B_WH_00' and abs((bb[0]+bb[3])/2-(3609.6))<0.5 and abs((bb[1]+bb[4])/2-(2971.8))<0.5: print('buang',M[hs[0]][0]); continue
            if M[hs[0]][0]=='XB_BUILDINGWALKWAYB_1B_WH_00' and abs((bb[0]+bb[3])/2-(3620.4))<0.5 and abs((bb[1]+bb[4])/2-(2953.5))<0.5: print('buang',M[hs[0]][0]); continue
            if M[hs[0]][0]=='XB_BUILDINGWALKWAYB_1B_WH_00' and abs((bb[0]+bb[3])/2-(3666.3))<0.5 and abs((bb[1]+bb[4])/2-(2855.7))<0.5: print('buang',M[hs[0]][0]); continue
            if M[hs[0]][0]=='XS_CANNERYSIGN01_1B_00_DEINST1_Q18' and abs((bb[0]+bb[3])/2-(3646.6))<0.5 and abs((bb[1]+bb[4])/2-(2903.9))<0.5: print('buang',M[hs[0]][0]); continue
            if M[hs[0]][0]=='XB_CANNERYWALK01_1B_00' and abs((bb[0]+bb[3])/2-(3536.3))<0.5 and abs((bb[1]+bb[4])/2-(2951.5))<0.5: print('buang',M[hs[0]][0]); continue
            if M[hs[0]][0]=='XT_CEDARM_1Z_JG_00_DEINST1_O91' and abs((bb[0]+bb[3])/2-3318.5)<0.5 and abs((bb[1]+bb[4])/2-3545.5)<0.5: print('buang',M[hs[0]][0]); continue
            if 'CEDARM' in M[hs[0]][0] and abs((bb[0]+bb[3])/2-3242.2)<0.5 and abs((bb[1]+bb[4])/2-3509.3)<0.5: print('buang',M[hs[0]][0]); continue
            if 'POPLARD' in M[hs[0]][0] and abs((bb[0]+bb[3])/2-4730.1)<0.5 and abs((bb[1]+bb[4])/2-758.0)<0.5: print('buang',M[hs[0]][0]); continue
            dim=max(bb[3]-bb[0],bb[4]-bb[1],bb[5]-bb[2])
            sk.setdefault(key,set()).add(no)
            if key in seen or (kat=='XO' and dim<6): continue
            seen.add(key)
            h=next(x for x in ((hs[0],) if M[hs[0]][0].startswith(('XO_CONTAINERPILE','XB_BUILDINGWALKWAY','XO_BUSES','XB_CITYEAST_4STORY2U','XW_FDBRICK8MFENCE','PAN')) or kat in ('XB','XW') and dekat(bb,GR) or kat=='XB' and (dim>80 or M[hs[0]][0].startswith('XB_CAMPUSINT')) else lod(hs,t)) if x in M)
            KC[len(cand)]=key
            PN[len(cand)]=next(x for x in ((hs[0],) if M[hs[0]][0].startswith(('XO_CONTAINERPILE','XB_BUILDINGWALKWAY','PAN')) else lod(hs,t)) if x in M);cand.append((URUT[kat],-dim,len(cand),(int((bb[0]+bb[3])/2//T),int((bb[1]+bb[4])/2//T)),h,t[32:62]))
    raise SystemExit
    cand.sort(key=lambda c:(0 if re.search('BARR|CHEVR|FENCE',M[c[4]][0]) else 1,c[:3]));cache={}
    print('kandidat',len(cand),flush=True)
    for n,(_,__,___,tk,h,raw) in enumerate(cand):
        if n%5000==0: print('objek',n,flush=True)
        if h not in cache:
            off,ln=M[h][1:];cache[h]=model(A[off:off+ln])[1]
        ps=cache[h];nt=sum(len(x[1]) for x in ps)
        if isi[tk]+nt>CAP and PN[___]!=h: h=PN[___];ps=cache.get(h) or model(A[M[h][1]:M[h][1]+M[h][2]])[1];cache[h]=ps;nt=sum(len(x[1]) for x in ps)
        bb=struct.unpack('<6f',KC[___][1])
        if max(bb[0]--2,-2-bb[3],0)<600 and max(bb[1]-4168,4168-bb[4],0)<600: print('DEKAT','BUANG' if isi[tk]+nt>CAP and not M[h][0].startswith(('XO_CONTAINERPILE','XB_BUILDINGWALKWAY','XO_BUSES','XB_CITYEAST_4STORY2U','XW_FDBRICK8MFENCE','PAN')) else 'MASUK',M[h][0],'z',int(bb[2]),int(bb[5]),flush=True)
        if isi[tk]+nt>CAP and not M[h][0].startswith(('XO_CONTAINERPILE','XB_BUILDINGWALKWAY','XO_BUSES','XB_CITYEAST_4STORY2U','XW_FDBRICK8MFENCE','PAN')): continue
        isi[tk]+=nt
        pv=np.array(struct.unpack_from('<3f',raw,0),np.float32)
        m=np.array(struct.unpack_from('<9h',raw,12),np.float32).reshape(3,3)/8192
        for W,tri,th in ps:
            V=W.copy();V[:,3:6]=W[:,3:6]@m+pv;pasang(V,tri,th,('k',KC[___]))
    raise SystemExit
    print('bagian',st['bagian'],'bertekstur %.1f%%'%(100*st['bertekstur']/max(st['bagian'],1)),flush=True)
    fp=np.array([W[0,3:6] for W,_,_ in parts]);mid=np.median(fp,0)
    n0=len(parts);parts=[x for x,q in zip(parts,fp) if np.all(np.abs(q-mid)[:2]<6000)];print('saring',n0,'buang',n0-len(parts),'mid',mid[:2],'min',fp.min(0)[:2],'max',fp.max(0)[:2],flush=True)
    mn=np.min([W[:,3:6].min(0) for W,_,_ in parts],0);mx=np.max([W[:,3:6].max(0) for W,_,_ in parts],0)
    Cc=np.array((4222.398438,3430.005859,133.847565),np.float32)
    TL=[x for x in parts if id(x[0]) in tol];parts=[x for x in parts if id(x[0]) not in tol]
    gid={frozenset():0};GW={};ro=[0,0]
    for W,_,_ in parts:
        t,v=kunci_w[id(W)]
        x=frozenset(seksi.get(asal.get(v),())) if t=='o' else frozenset(sk[v])
        if t=='o': ro[0]+=1;ro[1]+=bool(x)
        GW[id(W)]=gid.setdefault(x,len(gid))|(32768 if t=='k' and M[v[0]][0].startswith('PAN') else 0)
    print('jalan bersesi',ro[1],'dari',ro[0],flush=True)
    assert ro[1]>=0.9*ro[0],'GAGAL: seksi jalan tidak cocok'
    tiles=collections.defaultdict(lambda:collections.defaultdict(list))
    for W,tri,h in parts:
        tt=np.floor(W[tri,3:5].mean(1)/T).astype(int)
        u,inv=np.unique(tt,axis=0,return_inverse=True);inv=inv.ravel()
        for k in range(len(u)): tiles[(int(u[k][0]),int(u[k][1]))][h].append((W,tri[inv==k]))
    txm=min(k[0] for k in tiles);tym=min(k[1] for k in tiles)
    shutil.rmtree(OUT,ignore_errors=True);os.makedirs(OUT)
    G=[];K=collections.defaultdict(list)
    for W,tri,h in TL:
        V=W[tri.ravel()].copy();V[:,3:6]=(V[:,3:6]-Cc)*SC;X=V.reshape(-1,3,6)
        c=np.floor(X[:,:,3:5].mean(1)/20).astype(int)
        for k in np.unique(c,axis=0): K[(h,int(k[0]),int(k[1]))].append(X[np.all(c==k,axis=1)].reshape(-1,6))
    for key,lst in K.items():
        V=np.concatenate(lst)
        for i in range(0,len(V),30000): G.append((key[0],V[i:i+30000]))
    assert len(G)<=1024,'GAGAL: potongan tol terlalu banyak %d'%len(G)
    with open(OUT+'/tol.bin','wb') as w:
        w.write(b'MWTL'+struct.pack('<I',len(G)))
        for h,V in G:
            lo=V[:,3:5].min(0);hi=V[:,3:5].max(0)
            w.write(struct.pack('<4f2I',lo[0],hi[0],lo[1],hi[1],h,len(V))+V.astype('<f4').tobytes())
    print('tol potongan',len(G),'segitiga',sum(len(V) for _,V in G)//3)
    L=[];mg=0
    for (tx,ty),g in sorted(tiles.items()):
        if len(g)>200:
            urut=sorted(g,key=lambda h:-sum(len(t) for _,t in g[h]))
            for h in urut[199:]:
                if h: g[0]+=g.pop(h)
        G=[];RR=[]
        for h,lst in g.items():
            cv=[];ci=[];cr=[];n=0;ni=0
            for W,tri in sorted(lst,key=lambda x:GW[id(x[0])]):
                u,inv=np.unique(tri,return_inverse=True);inv=inv.ravel()
                if cv and (n+len(u)>60000 or ni+tri.size>60000):
                    G.append((h,np.concatenate(cv),np.concatenate(ci)));RR.append(lari(cr));cv=[];ci=[];cr=[];n=0;ni=0
                V=W[u].copy();V[:,3:6]=(V[:,3:6]-Cc)*SC
                cv.append(V);ci.append((inv+n).astype('<u2'));n+=len(u);ni+=tri.size;cr+=[GW[id(W)]]*(tri.size//3)
            G.append((h,np.concatenate(cv),np.concatenate(ci)));RR.append(lari(cr))
        G=G[:256];RR=RR[:256];mg=max(mg,len(G))
        nm='t_%d_%d.bin'%(tx-txm,ty-tym)
        with open(OUT+'/'+nm,'wb') as w:
            w.write(b'MWCR'+struct.pack('<2I',2,len(G)))
            for _,V,I in G: w.write(struct.pack('<2I',len(V),len(I)))
            for _,V,I in G: w.write(V.astype('<f4').tobytes());w.write(I.tobytes())
            w.write(struct.pack('<%dI'%len(G),*[h for h,_,_ in G]))
            w.write(ekor(RR))
        L.append((nm,tx-txm,ty-tym,sum(len(I) for _,_,I in G)//3,os.path.getsize(OUT+'/'+nm)))
    with open(OUT+'/tiles.txt','w') as h:
        h.write('C %f %f %f SC %f T %f txmin %d tymin %d\n'%(Cc[0],Cc[1],Cc[2],SC,T,txm,tym))
        for x in L: h.write('%s %d %d %d %d\n'%x)
    tulis_tampak(OUT,gid,Cc)
    print('tile',len(L),'MB %.1f'%(sum(x[4] for x in L)/1e6),'segitiga',sum(x[3] for x in L),'bagian maks',mg)
def ids(path):
    d=open(path,'rb').read();p=8;s=set()
    for _ in range(struct.unpack_from('<I',d,4)[0]):
        h,w,ht,f,n=struct.unpack_from('<I2H2I',d,p);s.add(h);p+=16+n
    return s
if __name__=='__main__':
    base={}
    for l in open(E('~/mw_list.txt')):
        m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
        if m: base[int(m.group(1))]=int(l.split()[1])
    r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
    f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
    f.seek((base[int(r[1])]+int(r[2]))*2048);A=f.read(int(r[3]))
    Z=zipfile.ZipFile(E('~/penempatan.zip'))
    buat(A,Z.read('sections.bin'),list(csv.DictReader(Z.read('models.csv').decode().splitlines())),E('~/tiles'),ids(E('~/texkota.bin')))
