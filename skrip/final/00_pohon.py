import sys,re,os,bisect
p='12_taksi.py'
sys.argv=[p,'-']; s=open(p).read(); g={'__file__':p}
exec(s.split('# tekstur')[0],g)
ISO=os.environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso')
OUT=os.environ.get('OUT','/storage/emulated/0/MostWanted/pohon')
os.makedirs(OUT,exist_ok=True)
N=re.compile(rb'[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+')
KEL=[('HUD','HUD|TACH|MINIMAP|RADAR|SPEEDO'),
 ('KEJAR','PURSUIT|^COP|_COP|HEAT|BOUNTY|BUSTED|ROADBLOCK|SPIKE|HELI'),
 ('BALAPAN','RACE|SPRINT|CIRCUIT|DRAG|CHECKPOINT|TOLLBOOTH|SPEEDTRAP|BLACKLIST|RIVAL'),
 ('TOKO','SHOP|SAFEHOUSE|CARLOT|UPGRADE|UNLOCK|PRICE'),
 ('MENU','MENU|^FE_|FENG|SCREEN|BUTTON|LOADING'),
 ('EFEK','^FX_|SMOKE|SPARK|NITR|STREAK|FLARE|RAIN'),
 ('PERFORMA','ENGINE|TRANSMISSION|SUSPENSION|CHASSIS|TURBO|INDUCTION|PVEHICLE|TORQUE'),
 ('SUARA','SOUND|MUSIC|AUDIO|SFX'),
 ('PETA','^(TRN|SHD|XB|XO|XS|XT|XW)_|ROAD|SCENERY'),
 ('MOBIL','KIT[0W]|BODY|WHEEL|BRAKELIGHT|HEADLIGHT|SPOILER|ROOF|HOOD|VINYL|^CAR')]
KEL=[(a,re.compile(b)) for a,b in KEL]
T={}
def cari(P,asal,geser=None):
    for m in N.finditer(P):
        if not 6<=m.end()-m.start()<=64: continue
        n=m.group().decode()
        v=T.get(n)
        if v: v[0]+=1
        else: T[n]=[1,asal if geser is None else asal(geser+m.start())]
nr=0
with open(OUT+'/rekaman.tsv','w') as f:
    for k,key in enumerate(g['idx']):
        if k%500==0: print('... rekaman',k,len(g['idx']),file=sys.stderr)
        try:
            P=g['rekaman'](key); cap=P[:4]
            if cap==b'JDLZ': P=g['jdlz'](P)
            cari(P,'rek:'+key)
            nama=sorted({m.group().decode() for m in N.finditer(P) if len(m.group())>=6})
            f.write('%s\t%s\t%d\t%s\t%s\n'%(key,'JDLZ' if cap==b'JDLZ' else P[:4].hex(),len(P),len(nama),' '.join(nama[:6]))); nr+=1
        except Exception as e:
            f.write('%s\tGAGAL %s\n'%(key,type(e).__name__))
L=sorted((int(l.split()[1])*2048,l.split()[-1]) for l in open(os.path.expanduser('~/mw_list.txt')) if len(l.split())>2 and l.split()[1].isdigit())
awal=[a for a,_ in L]
def berkas(o):
    i=bisect.bisect_right(awal,o)-1
    return 'iso:%d %s'%(o,L[i][1] if i>=0 else '?')
with open(ISO,'rb') as f:
    o=0;k=0;sisa=b''
    while True:
        P=f.read(1<<24)
        if not P: break
        B=sisa+P
        potong=len(B) if len(P)<(1<<24) else len(B)-64
        while potong<len(B) and potong>0 and (B[potong-1:potong].isalnum() or B[potong-1:potong]==b'_'): potong-=1
        cari(B[:potong],berkas,o-len(sisa))
        sisa=B[potong:];o+=len(P);k+=1
        if k%32==0: print('... iso',k*16,'MB',file=sys.stderr)
K={}
for n,v in T.items():
    a=next((a for a,r in KEL if r.search(n)),'LAIN'); K.setdefault(a,[]).append((n,v))
for a,x in K.items():
    with open(OUT+'/'+a+'.tsv','w') as f:
        for n,(c,asal) in sorted(x): f.write('%s\t%d\t%s\n'%(n,c,asal))
print('SELESAI rekaman',nr,'nama',len(T),*['%s=%d'%(a,len(K[a])) for a in sorted(K)])
