import os,struct
d=open(os.path.expanduser('~/BMWM3GTR_GEOM.BIN'),'rb').read()
o0=28544
i,s=struct.unpack('<II',d[o0:o0+8])
seen={}
def walk(o,e,dp):
    while o+8<=e:
        i,s=struct.unpack('<II',d[o:o+8]);b=o+8
        if i:
            print('  '*dp+'%08x'%i,s,'@',o)
            if i not in seen:seen[i]=(b,min(s,64))
            if i&0x80000000 and b+s<=e:walk(b,b+s,dp+1)
        o=b+s
print('%08x'%i,s)
walk(o0+8,o0+8+s,1)
for i,(b,n) in sorted(seen.items()):
    if i in (0x134011,0x134012,0x134013,0x134b00,0x134b01,0x134b02,0x134b03):
        print('%08x'%i);print(d[b:b+n].hex(' '))
