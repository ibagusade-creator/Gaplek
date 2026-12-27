import csv,re,struct,os,zipfile
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
o=(base[int(r[1])]+int(r[2]))*2048
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
Z=zipfile.ZipFile(E('~/penempatan.zip'))
A=Z.read('sections.bin')
M={int(x['hash'],16):x for x in csv.DictReader(Z.read('models.csv').decode().splitlines())}
p=0;seen=set();rows=[];need=set()
while p<len(A):
    d=[]
    for k in range(4):
        l=struct.unpack_from('<I',A,p)[0];d.append(A[p+4:p+4+l]);p+=4+l
    O=d[1][len(d[1])%72:];I=d[2][len(d[2])%64:]
    for q in range(0,len(I),64):
        t=I[q:q+64]
        b=struct.unpack_from('<6f',t)
        if abs((b[0]+b[3])/2-3400)>200 or abs((b[1]+b[4])/2-1000)>200: continue
        k=struct.unpack_from('<H',t,62)[0]
        h=struct.unpack_from('<I',O,72*k+28)[0]
        key=(h,t[:24],t[32:44])
        if h not in M or key in seen: continue
        seen.add(key);need.add(h)
        rows.append([h,*struct.unpack_from('<3f',t,32),*struct.unpack_from('<9h',t,44),*b])
mesh=bytearray()
for h in need:
    f.seek(o+int(M[h]['objek']));c=f.read(int(M[h]['panjang']))
    mesh+=struct.pack('<II',h,len(c))+c
with zipfile.ZipFile(E('~/area.zip'),'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('mesh.bin',bytes(mesh))
    z.writestr('inst.csv',''.join(','.join(map(str,x))+','+M[x[0]]['nama']+'\n' for x in rows))
print('instans',len(rows),'model',len(need))
