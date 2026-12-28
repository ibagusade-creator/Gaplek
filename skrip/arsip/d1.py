import csv,re,struct,os,collections,sys
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
R={r[0]:r for r in csv.reader(open(E('~/mw_idx.csv'))) if len(r)>4}
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
for h in ('a7539b87','0d83357d'):
    r=R[h];o=(base[int(r[1])]+int(r[2]))*2048;sz=int(r[3])
    f.seek(o);print(h,'arsip',r[1],'ukuran',sz,f.read(16).hex())
    p=0;c=collections.Counter();k=0;first=[]
    while p+8<=sz and k<20000:
        f.seek(o+p);i,l=struct.unpack('<II',f.read(8))
        if l>sz: break
        c[i]+=1;k+=1
        if i and len(first)<14: first.append('+%d %08x/%d'%(p,i,l))
        p+=8+l
    print(' ',' | '.join(first));print('  HIST',' '.join('%08x:%d'%x for x in c.most_common(10)))
