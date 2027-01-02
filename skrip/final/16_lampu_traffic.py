# pakai: python3 -B 16_lampu_traffic.py folder_hasil -> lampu_traffic.bin (urutan = daftar di muat_taksi)
import os,sys,struct
OUT=sys.argv[1]
p=os.path.dirname(os.path.abspath(__file__))+'/12_taksi.py'
sys.argv=[p,'-']; s=open(p).read(); g={'__file__':p}
exec(s.split('# tekstur')[0],g)
exec(s[s.index('def kids'):s.index('top=next')],g)
def k(t):
    v=0xffffffff
    for c in t.encode(): v=(v*33+c)&0xffffffff
    return v
H={k('LEFT_HEADLIGHT'),k('RIGHT_HEADLIGHT')}
out=b''
for n in 'TRAFTAXI TRAFHA TRAFPICKUPA TRAFNEWS TRAFFICCOUP TRAFSTWAG TRAF4DSEDA TRAF4DSEDC TRAFCOURT TRAFSUVA TRAFVANB TRAFPIZZA COPSPORT TRAFMINIVAN TRAFAMB TRAFCEMTR TRAFDMPTR TRAFFIRE TRAFGARB SEMI COPMIDSIZE COPSUV COPGTO COPSPORTHENCH'.split():
    x=(0.0,0.0,0.0)
    try:
        d=g['d']=g['rekaman']('b1e3aa56' if n=='TRAFTAXI' else '%08x'%k('CARS\\%s\\GEOMETRY.BIN'%n))
        def jalan(a,z):
            global x
            for i,b,l in g['kids'](a,a+z):
                if i==0x13401A:
                    for o in range(b+l%80,b+l,80):
                        if struct.unpack_from('<I',d,o)[0] in H:
                            q=struct.unpack_from('<3f',d,o+64); x=(q[0],abs(q[1]),q[2])
                elif i&0x80000000: jalan(b,l)
        jalan(0,len(d))
    except Exception as e: print(n,'GAGAL',e)
    print(n,*['%.2f'%v for v in x])
    out+=struct.pack('<3f',*x)
open(OUT+'/lampu_traffic.bin','wb').write(out)
