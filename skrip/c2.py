import csv,re,struct,sys,os
H,P=sys.argv[1],int(sys.argv[2]);E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
for r in csv.reader(open(E('~/mw_idx.csv'))):
    if r[0]==H: a,s=int(r[1]),int(r[2])
o=(base[a]+s)*2048
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
n=[0]
def walk(p,e,d):
    while p+8<=e and n[0]<45:
        f.seek(o+p);i,l=struct.unpack('<II',f.read(8))
        if i==0: p+=8+l;continue
        n[0]+=1
        print('  '*d+'%08x len=%d'%(i,l))
        if i==0x00134011:
            f.seek(o+p+8);print('  '*d+'  hex:',f.read(0x60).hex())
        if i&0x80000000 and d<3: walk(p+8,p+8+l,d+1)
        p+=8+l
f.seek(o+P);i,l=struct.unpack('<II',f.read(8))
print('ROOT %08x len=%d'%(i,l));walk(P+8,P+8+l,1)
