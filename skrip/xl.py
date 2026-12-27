import struct,sys
f=open(sys.argv[1],'rb')
f.seek(65536);h=f.read(2048)
assert h[:20]==b'MICROSOFT*XBOX*MEDIA'
rs,rz=struct.unpack('<II',h[20:28])
out=[]
def walk(sec,size,p):
    f.seek(sec*2048);d=f.read(size)
    def rd(o):
        if o*4+14>len(d):return
        l,r,s,z,a,n=struct.unpack('<HHIIBB',d[o*4:o*4+14])
        if l==0xFFFF and r==0xFFFF:return
        nm=d[o*4+14:o*4+14+n].decode('latin1')
        if l:rd(l)
        if a&0x10:
            out.append((p+nm+'/',0,s));walk(s,z,p+nm+'/')
        else:out.append((p+nm,z,s))
        if r:rd(r)
    rd(0)
walk(rs,rz,'')
for p,z,s in sorted(out):print(z,s,p)
