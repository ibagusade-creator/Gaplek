import csv,re,struct,os
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='a7539b87'][0]
o=(base[int(r[1])]+int(r[2]))*2048;sz=int(r[3])
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
def hd(p):
    f.seek(o+p);return struct.unpack('<II',f.read(8))
want={}
def walk(p,e,d,lim):
    n=0
    while p+8<=e and n<lim:
        i,l=hd(p)
        if i==0: p+=8+l;continue
        if p+8+l>e+8: break
        print('  '*d+'+%d %08x len=%d'%(p,i,l));n+=1
        if i in(0x34110,0x34108,0x34146,0x34113,0x34191) and i not in want: want[i]=(p,l)
        if i&0x80000000 and d<2: walk(p+8,p+8+l,d+1,12)
        p+=8+l
walk(0,sz,0,40)
for i,(p,l) in want.items():
    f.seek(o+p+8);print('%08x len=%d'%(i,l),f.read(64).hex())
