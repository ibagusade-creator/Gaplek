# pakai: python3 -B 17_pasang_traffic.py folder_hasil folder_tujuan (setelah 14 dan 15)
import os,sys,shutil
H,G=sys.argv[1],sys.argv[2]
P='''taksi:TRAFTAXI ha:TRAFHA pickupa:TRAFPICKUPA news:TRAFNEWS coup:TRAFFICCOUP stwag:TRAFSTWAG
sed_a:TRAF4DSEDA sed_c:TRAF4DSEDC court:TRAFCOURT suva:TRAFSUVA vanb:TRAFVANB pizza:TRAFPIZZA
copsport:COPSPORT copmidsize:COPMIDSIZE copsuv:COPSUV copgto:COPGTO copsporthench:COPSPORTHENCH minivan:TRAFMINIVAN amb:TRAFAMB cemtr:TRAFCEMTR dmptr:TRAFDMPTR fire:TRAFFIRE
garb:TRAFGARB semi:SEMI trailerlog:TRAILERLOG'''.split()
daftar=[]
for p in P:
    a,n=p.split(':')
    t='takstex' if a=='taksi' else a+'tex'
    for asal,nama in (('model.bin',a+'.bin'),('tex.bin',t+'.bin')):
        daftar.append((os.path.join(H,'traffic',n,asal),os.path.join(G,nama)))
hilang=[x for x,_ in daftar if not os.path.isfile(x)]
assert not hilang,'GAGAL, tidak ada: '+' '.join(hilang)
os.makedirs(G,exist_ok=True)
for x,y in daftar: shutil.copyfile(x,y)
print('TERPASANG',len(daftar),'berkas')
