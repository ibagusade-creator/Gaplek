import struct,os
E=os.path.expanduser
D=open(E('~/gtpk0.bin'),'rb').read()
def ch(t):
    s=D.find(struct.pack('<I',t));z=struct.unpack_from('<I',D,s+4)[0];return D[s+8:s+8+z]
A=ch(0x33310004);B=ch(0x33320002)
good={'INTERCOOLER','RADIATOR','TRAFFIC_TIRE','SOFTEDGE_BOX','MINIMAP_BACKING_COLOR','BLACK_CIRCLE_BASE'}
bad={'MILESTONE_RACING','COPS_TAKENOUT_ICON','DAMAGE0','BOUNTY_ICON_COASTAL','MODE_ICON_DRAG','GENERIC_AUTOSAVE'}
bmw={'cc772afb','4c95c6f8','721aff7c','bd1f0e0a','d195be56'}
for i in range(len(A)//124):
    r=A[124*i:124*i+124];w=struct.unpack('<31I',r);h='%08x'%w[9]
    nm=r[12:36].split(b'\0')[0].decode('latin1')
    t='BAIK' if nm in good else 'BURUK' if nm in bad else 'BMW' if h in bmw else None
    if not t: continue
    W,H=struct.unpack_from('<HH',r,68)
    print(t,nm[:18],h,W,H,'sz',w[14],'| w15-23:',' '.join('%x'%x for x in w[15:24]),'| data:',B[w[12]:w[12]+8].hex())
