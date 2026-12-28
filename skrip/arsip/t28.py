import os
d=open(os.path.expanduser('~/huff_tire.bin'),'rb').read()[16:]
print('hdr',d[:5].hex(),'size',int.from_bytes(d[2:5],'big'))
def rp(d,p,n):
    o=bytearray()
    while p<len(d) and len(o)<n:
        b=d[p]
        if b<0x80:
            b1=d[p+1];pl=b&3;cl=((b&0x1c)>>2)+3;of=((b&0x60)<<3)+b1+1;p+=2
        elif b<0xc0:
            b1,b2=d[p+1],d[p+2];pl=(b1>>6)&3;cl=(b&0x3f)+4;of=((b1&0x3f)<<8)+b2+1;p+=3
        elif b<0xe0:
            b1,b2,b3=d[p+1:p+4];pl=b&3;cl=((b&0x0c)<<6)+b3+5;of=((b&0x10)<<12)+(b1<<8)+b2+1;p+=4
        elif b<0xfc:
            pl=((b&0x1f)<<2)+4;cl=0;of=0;p+=1
        else:
            pl=b&3;cl=0;of=0;p+=1
        o+=d[p:p+pl];p+=pl
        if cl:
            if of>len(o): return o,'offset %d > keluaran %d di op %02x'%(of,len(o),b)
            for _ in range(cl):o.append(o[-of])
    return o,'selesai'
o,m=rp(d,5,17592)
print(m,'panjang',len(o))
print('ASCII akhir:',bytes(o[-184:]).split(b'\0')[0][:40] if len(o)>184 else '-')
