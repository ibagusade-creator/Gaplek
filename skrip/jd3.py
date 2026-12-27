import struct,os,sys
E=os.path.expanduser
for k in (0,1,2):
    D=open(E('~/gtpk%d.bin'%k),'rb').read()
    def ch(t):
        s=D.find(struct.pack('<I',t));z=struct.unpack_from('<I',D,s+4)[0];return D[s+8:s+8+z]
    A=ch(0x33310004);B=ch(0x33320002)
    n=len(A)//124;od=E('~/tex_gtpk%d'%k);os.makedirs(od,exist_ok=True)
    bad=0;fm={}
    for i in range(n):
        r=A[124*i:124*i+124];w=struct.unpack('<31I',r)
        h=w[9];off=w[12];sz=w[14];W,H=struct.unpack_from('<HH',r,68);f=r[74]
        fm[f]=fm.get(f,0)+1
        exp={0x22:W*H//2,0x24:W*H}.get(f)
        if off+sz>len(B) or (exp and exp!=sz): bad+=1;print('ANEH',k,i,'%08x'%h,W,H,hex(f),sz,off);continue
        if f not in (0x22,0x24): continue
        cc=b'DXT1' if f==0x22 else b'DXT3'
        hd=b'DDS '+struct.pack('<7I',124,0x81007,H,W,sz,0,1)+b'\0'*44+struct.pack('<2I4s5I',32,4,cc,0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)
        open('%s/%08x.dds'%(od,h),'wb').write(hd+B[off:off+sz])
    print('gtpk%d'%k,'rekaman',n,'aneh',bad,'format',{hex(a):b for a,b in fm.items()})
