# pakai: HOME=folder_hasil python3 -B 14_traffic.py folder_hasil -> traffic/NAMA/model.bin, tex.bin, lihat.png
# perlu mw_list.txt, mw_idx.csv di HOME; posisi roda dari ISO (rekaman ecar)
import os,sys,struct,io,contextlib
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
src0=open(F).read()
ok,gagal=[],[]
for n in 'TRAFTAXI TRAFPIZZA TRAFHA TRAFFICCOUP TRAFSTWAG TRAF4DSEDA TRAF4DSEDB TRAF4DSEDC TRAFCOURT TRAFMINIVAN TRAFSUVA TRAFPICKUPA TRAFVANB TRAFNEWS TRAFCAMPER TRAFCEMTR TRAFDMPTR TRAFFIRE TRAFGARB TRAFAMB SEMI TRAILERA TRAILERB TRAILERCMT TRAILERCON TRAILERCRATE TRAILERLOG'.split():
    try:
        f=roda(n); assert f,'roda tidak ketemu'
        fy,ry=f[5]-0.23,abs(f[13])-0.23
        ban='D' if n in ('TRAFPICKUPA','TRAFMINIVAN','TRAFSUVA') else 'C'
        ex=ekstra(n)
        if ex: print(n,'gandar tambahan',round(ex,2))
        s=src0
        for a,b in (("rekaman('8d6ecace')","rekaman('%s')"%kunci('CARS\\%s\\TEXTURES.BIN'%n)),
            ("rekaman('b1e3aa56')","rekaman('%s')"%kunci('CARS\\%s\\GEOMETRY.BIN'%n)),
            ("rb'TRAFTAXI_","rb'%s_"%n),
            ("endswith('_C')","endswith('_D')"),
            ("FX,RX,HY,WZ=hi[0]-0.72,lo[0]+0.95,hi[1]-0.36,lo[2]+0.1","FX,RX,HY,WZ=%f,%f,%f,lo[2]+0.1; K=%f/th_[0]"%(f[4],f[12],fy,f[7])),
            ("for x in (FX,RX):","for x,HY in [(FX,%f),(RX,%f)][:%d]+%s:"%(fy,ry,1 if abs(f[4]-f[12])<0.01 else 2,'[(RX+(%f),%f)]'%(ex,ry) if ex else '[]')),
            ("-s[6],s[7],s[0]+x,HY+0.23-s[1],s[2]+WZ)","-s[6],s[7],s[0]*K+x,HY+0.23-s[1],s[2]*K+WZ)"),
            ("s[6],s[7],s[0]+x,s[1]-HY-0.23,s[2]+WZ)","s[6],s[7],s[0]*K+x,s[1]-HY-0.23,s[2]*K+WZ)")):
            assert src0.count(a)==1,'titik sisip: '+a
            s=s.replace(a,b)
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
