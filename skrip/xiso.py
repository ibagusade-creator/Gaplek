import sys,struct
sys.setrecursionlimit(10000)
f=open(sys.argv[1],'rb')
base=None
for o in [0,0xFD90000,0x2090000,0x18300000]:
    f.seek(o+0x10000)
    if f.read(20)==b'MICROSOFT*XBOX*MEDIA':
        base=o;break
if base is None: sys.exit('XDVDFS tidak ketemu')
root,size=struct.unpack('<II',f.read(8))
files={}
def walk(sec,size,path):
    f.seek(base+sec*2048); data=f.read(size)
    def node(off):
        if off*4+14>len(data): return
        l,r,s,sz,a,n=struct.unpack_from('<HHIIBB',data,off*4)
        if s==0xFFFFFFFF: return
        name=data[off*4+14:off*4+14+n].decode('latin1')
        p=path+'/'+name
        if a&0x10:
            print(p+'/')
            if sz: walk(s,sz,p)
        else:
            print(p,sz); files[p.lower()]=(s,sz,p)
        if l: node(l)
        if r: node(r)
    node(0)
walk(root,size,'')
if len(sys.argv)>3:
    s,sz,p=files[sys.argv[2].lower()]
    f.seek(base+s*2048)
    with open(sys.argv[3],'wb') as o:
        left=sz
        while left>0:
            c=f.read(min(left,1<<20)); o.write(c); left-=len(c)
