# cari benda di depan mobil pada posisi SELECT terakhir (hanya membaca)
import os,sys,zipfile,struct,csv,re,math
os.chdir('/data/data/com.termux/files/home');sys.path.insert(0,os.getcwd())
import e10
l=[x for x in open('/storage/emulated/0/IDM/PSP/GAME/MWVIEW/tiles/log.txt',errors='ignore') if ' pos ' in x][-1].split()
i=l.index('pos');x,y,a=float(l[i+1]),float(l[i+2]),float(l[i+4])
px,py=x/0.05+4222.398+3*math.sin(a),y/0.05+3430.006+3*math.cos(a)
Z=zipfile.ZipFile('penempatan.zip')
M={int(r['hash'],16):r['nama'] for r in csv.DictReader(Z.read('models.csv').decode().splitlines())}
s=Z.read('sections.bin');p=0;R={}
while p<len(s):
    d=[]
    for k in range(4):
        n=struct.unpack_from('<I',s,p)[0];d.append(s[p+4:p+4+n]);p+=4+n
    O=d[1][len(d[1])%72:];I=d[2][len(d[2])%64:]
    for q in range(0,len(I),64):
        k=struct.unpack_from('<H',I,q+62)[0];nm=M.get(struct.unpack_from('<I',O,72*k+28)[0])
        x0,y0,z0,x1,y1,z1=struct.unpack_from('<6f',I,q)
        j=math.hypot(max(x0-px,px-x1,0),max(y0-py,py-y1,0))
        if nm and j<5 and x1-x0<15 and y1-y0<15: R[(nm,round(x0),round(y0),round(z0))]=(j,max(x1-x0,y1-y0),z1-z0,z0)
print('POS %.1f %.1f'%(x,y))
for k,v in sorted(R.items(),key=lambda t:t[1][:2])[:10]:
    print(k[0],'jarak %.1f lebar %.1f tinggi %.1f z %.0f'%v,'ROBOH' if re.search(e10.BENDA,k[0]) else 'mati')
