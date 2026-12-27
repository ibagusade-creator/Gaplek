import csv,re,struct,os
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
H=['cc772afb','1b049702','4c95c6f8','3617dcfc','bd1f0e0a','721aff7c','70768157','4cdebfca','7b220ddf','0ab88f5d','e7e4ef49','60f8b13c','d195be56']
P={bytes.fromhex(h)[::-1]:h for h in H}
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
nt=0
for r in csv.reader(open(E('~/mw_idx.csv'))):
    try: o=(base[int(r[1])]+int(r[2]))*2048
    except: continue
    f.seek(o);b=f.read(8)
    if len(b)<8 or b[:4]!=b'\x00\x00\x30\xb3': continue
    nt+=1;z=struct.unpack('<I',b[4:])[0]+8
    f.seek(o);d=f.read(min(z,200000))
    got=sorted({h for k,h in P.items() if k in d})
    if got: print(r[0],'arsip',r[1],'ukuran',z,got)
print('TPK dipindai',nt)
