import csv,re,struct
iso='/storage/emulated/0/MostWanted/NFSBLACKp.iso'
base={}
for l in open('/root/mw_list.txt' if False else __import__('os').path.expanduser('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m:
        p=l.split(); base[int(m.group(1))]=int(p[1])
f=open(iso,'rb'); out=open(__import__('os').path.expanduser('~/chunk0_map.txt'),'w')
for r in csv.reader(open(__import__('os').path.expanduser('~/mw_idx.csv'))):
    try: h,a,s,sz,b4=r[:5]
    except: continue
    if b4.replace(' ','').lower()[:8]!='00000000': continue
    a=int(a);s=int(s);sz=int(sz)
    off=(base[a]+s)*2048
    out.write('hash=%s arsip=%d ukuran=%d\n'%(h,a,sz))
    pos=0;n=0
    while pos+8<=sz and n<40:
        f.seek(off+pos);i,l=struct.unpack('<II',f.read(8))
        out.write('  +%d id=%08x len=%d\n'%(pos,i,l))
        if l==0 or l>sz: break
        pos+=8+l;n+=1
out.close()
