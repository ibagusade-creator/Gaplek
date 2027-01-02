# pakai: python3 -B 15_polisi.py folder_hasil -> traffic/NAMA/model.bin, tex.bin, lihat.png
# perlu mw_list.txt, mw_idx.csv di HOME; posisi roda dari ISO (rekaman ecar)
import os,re,sys,struct,io,contextlib
D=os.path.dirname(os.path.abspath(__file__));OUT=sys.argv[1];F=D+'/12_taksi.py'
I={}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(D+'/../arsip/traffic_pola.py').read().split('nama=')[0],I)
m,h,W,P,VLT,PT,BIN=(I[k] for k in ('m','h','W','P','VLT','PT','BIN'))
def roda(n):
    for a in range(VLT,PT,4):
        if W(a)!=h(n.lower().encode()) or W(a+4)!=h(b'ecar'): continue
        for o in range(a+8,a+0x40,4):
            if o in P and P[o][0]==1:
                f=struct.unpack_from('<16f',m,BIN+P[o][1])
                if -7<f[12]<=f[4]<4 and f[4]!=0 and 0.5<f[5]<1.5 and 0.2<f[7]<0.7: return f
def ekstra(n):
    for a in range(VLT,PT,4):
        if W(a)!=h(n.lower().encode()) or W(a+4)!=h(b'ecar'): continue
        for o in range(a+8,a+0x80,4):
            if W(o+4)==h(b'ecar'): break
            if W(o)==h(b'ExtraRearTireOffset'): return struct.unpack('<f',struct.pack('<I',W(o+4)))[0]
    return 0.0
def kunci(s):
    k=0xffffffff
    for c in s.encode(): k=(k*33+c)&0xffffffff
    return '%08x'%k
src0=open(F).read().replace("'DRIVER' in nm","'DRIVER' in nm or 'DAMAGE1' in nm or '_BRAKE_' in nm")
TAMBAH=r"""def _mor(x,y,w,h):
    i=s=0;b=1
    while b<w or b<h:
        if b<w: i|=((x//b)&1)<<s; s+=1
        if b<h: i|=((y//b)&1)<<s; s+=1
        b*=2
    return i
for _hs in ('03c906ef','e38806e3'):
    _q=[_I[i:i+124] for i in range(0,len(_I),124) if _I[i+36:i+40]==struct.pack('<I',int(_hs,16))]
    assert len(_q)==1,'GAGAL: tekstur ban'
    _o,_po,_n,_pn=struct.unpack_from('<4I',_q[0],48);_w,_h=struct.unpack_from('<HH',_q[0],68)
    assert _n==_w*_h and _pn==1024,'GAGAL: ukuran ban'
    _P=_B[_po:_po+_pn];_px=_B[_o:_o+_n]
    _d=b''.join(_P[4*v:4*v+4] for v in (_px[_mor(x,y,_w,_h)] for y in range(_h) for x in range(_w)))
    texid[_hs]=len(texdat); texdat.append(Image.frombytes('RGBA',(_w,_h),_d,'raw','BGRA'))
def tembus(k,V,t,a,b,g):
    if k!=texid['e38806e3']: return True
    A=np.asarray(texdat[k])[:,:,3]; uv=V[t,0:2]
    u=a*uv[0,0]+b*uv[1,0]+g*uv[2,0]; v=a*uv[0,1]+b*uv[1,1]+g*uv[2,1]
    return A[np.floor(v*A.shape[0]).astype(int)%A.shape[0],np.floor(u*A.shape[1]).astype(int)%A.shape[1]]>127
"""
for x,y in (('badan=[]; ban=[]',TAMBAH+'badan=[]; ban=[]'),
    ("convert('RGB')) if k>=0","convert('RGBA')) if k>=0"),
    ('zb[gy[m],gx[m]]=z[m]','m=m&tembus(k,V,t,a,b,g); zb[gy[m],gx[m]]=z[m]'),
    ('%tw]','%tw,:3]')):
    assert src0.count(x)==1,'GAGAL: titik sisip '+x
    src0=src0.replace(x,y)
RODA=r"""_h=sorted(set(t for _,_,_,t in ban))
assert len(_h)<=4 and all(t in texid for t in _h),'GAGAL: tekstur roda'
_A=Image.new('RGBA',(256,256),(0,0,0,255)); _kt={}
for i,t in enumerate(_h):
    im=texdat[texid[t]].resize((128,128))
    if t!='e38806e3': im.putalpha(255)
    ox,oy=128*(i%2),128*(i//2); _A.paste(im,(ox,oy)); _kt[t]=(ox,oy)
texid['roda']=len(texdat); texdat.append(_A)
_baru=[]
for nm,V,ids,th in ban:
    ox,oy=_kt[th]
    U=[tuple(q[:3])+((ox+.5+min(max(q[3],0.),1.)*127)/256.,(oy+.5+min(max(q[4],0.),1.)*127)/256.)+tuple(q[5:]) for q in V]
    _baru.append((nm,U,ids,'roda'))
ban[:]=_baru
"""
def satukan(s):
    m=re.search(r"for nm,V,ids,th in ban:\n    (for x,HY in [^\n]*:)\n",s)
    assert m,'titik sisip: roda'
    return s[:m.start()]+RODA+m.group(1)+"\n    for nm,V,ids,th in ban:\n"+s[m.end():]
def lampu(s,n):
    a='badan=[]; ban=[]'; assert s.count(a)==1,'GAGAL: titik sisip lampu'
    L=(('HEADLIGHT','HEADLIGHT_ON'),('HEADLIGHT_GLASS','HEADLIGHT_GLASS_ON'),('BRAKELIGHT','BRAKELIGHT_OFF'))
    P=[(kunci(x+y),kunci(n+'_KIT00_'+t)) for x,t in L for y in ('_LEFT','_RIGHT')]
    t="for a,b in %r:\n    if b in texid: texid[a]=texid[b]\n    else: sys.__stderr__.write('TIDAK %s '+a+' '+b+chr(10))\n"%(P,n)
    b="(ban if 'TIRE' in nm else badan).append"; assert s.count(b)==1,'GAGAL: titik sisip kaca'
    G=[kunci('HEADLIGHT_GLASS'+y) for y in ('_LEFT','_RIGHT')]
    return s.replace(a,t+"texid['1b049702']=len(texdat); texdat.append(Image.new('RGBA',(32,32),(45,45,45,255)));texid['7b220ddf']=-3\n"+a).replace(b,"if th not in %r and not (th=='721aff7c' and 'HEADLIGHT' in nm): "%G+b)
ok,gagal=[],[]
for n in 'COPMIDSIZE COPSPORT COPSUV COPGTO COPSPORTHENCH'.split():
    try:
        f=roda(n); assert f,'roda tidak ketemu'
        fy,ry=f[5]-0.23,abs(f[13])-0.23
        ex=ekstra(n)
        if ex: print(n,'gandar tambahan',round(ex,2))
        s=src0
        for a,b in (("rekaman('8d6ecace')","rekaman('%s')"%kunci('CARS\\%s\\TEXTURES.BIN'%n)),
            ("rekaman('b1e3aa56')","rekaman('%s')"%kunci('CARS\\%s\\GEOMETRY.BIN'%n)),
            ("rb'TRAFTAXI_","rb'%s_"%n),
            ("(ban if 'TIRE' in nm else badan).append((nm,V,ids,th))","if 'TIRE' in nm and texid.get(th,-99)==-99: th='896efc91'\n        (ban if 'TIRE' in nm else badan).append((nm,V,ids,th))"),
            ("endswith('_C')","endswith('_%s')"%('B' if n=='COPSPORT' else 'D')),
            ("FX,RX,HY,WZ=hi[0]-0.72,lo[0]+0.95,hi[1]-0.36,lo[2]+0.1","FX,RX,HY,WZ=%f,%f,%f,lo[2]+%.1f; K=%f/th_[0]"%(f[4],f[12],fy,.2 if n in ('COPSPORT','COPSPORTHENCH') else .1,f[7])),
            ("for x in (FX,RX):","for x,HY in [(FX,%f),(RX,%f)][:%d]+%s:"%(fy,ry,1 if abs(f[4]-f[12])<0.01 else 2,'[(RX+(%f),%f)]'%(ex,ry) if ex else '[]')),
            ("-s[6],s[7],s[0]+x,HY+0.23-s[1],s[2]+WZ)","-s[6],s[7],s[0]*K+x,HY+0.23-s[1],s[2]*K+WZ)"),
            ("s[6],s[7],s[0]+x,s[1]-HY-0.23,s[2]+WZ)","s[6],s[7],s[0]*K+x,s[1]-HY-0.23,s[2]*K+WZ)")):
            assert src0.count(a)==1,'titik sisip: '+a
            s=s.replace(a,b)
        s=lampu(s,n)
        if n in ('COPSPORT','COPSPORTHENCH','COPMIDSIZE','COPSUV','COPGTO'): s=satukan(s)
        o=OUT+'/traffic/'+n;sys.argv=[F,o]
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(s,F,'exec'),{'__file__':F,'__name__':'__main__'})
        for a,b in (('taksi.bin','model.bin'),('takstex.bin','tex.bin'),('taksi.png','lihat.png')):
            os.replace(o+'/'+a,o+'/'+b)
        ok.append(n)
    except Exception as e:
        gagal.append((n,str(e) or type(e).__name__))
print('JADI',len(ok),' '.join(ok))
for g in gagal: print('GAGAL',*g)
