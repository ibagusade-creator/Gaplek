import struct,os,mmap,collections
p=os.path.expanduser('~/out/ZZDATA7.BIN')
f=open(p,'rb'); b=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ); N=len(b)
T=[5067119,5070700,6941027,90875567,91993327]
c=collections.Counter(); o=0; k=0; aneh=0
while o+8<=N:
    i,s=struct.unpack_from('<II',b,o)
    if i==0:
        o+=4; continue
    if s>N-o-8 or s>0x4000000:
        aneh+=1
        if aneh<=20: print('aneh off',o,'id=%08X'%i,'size',s)
        o+=4; continue
    c['%08X'%i]+=1
    for t in T:
        if o<=t<o+8+s:
            print('TARGET',t,'chunk',k,'off',o,'id=%08X'%i,'size',s,'end',o+8+s)
    o+=8+s; k+=1
print('RINGKAS total chunk',k,'aneh',aneh,'akhir',o)
print('RINGKAS',c.most_common(15))
