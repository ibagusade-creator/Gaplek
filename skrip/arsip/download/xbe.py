# keluarkan default.xbe dari ISO Xbox (ISO hanya dibaca)
import struct
ISO='/storage/emulated/0/MostWanted/NFSBLACKp.iso'
OUT='/storage/emulated/0/Gapleknfs/default.xbe'
f=open(ISO,'rb')
for B in (0,0x18300000,0x2080000,0xFD90000):
    f.seek(B+0x10000);h=f.read(28)
    if h[:20]==b'MICROSOFT*XBOX*MEDIA': break
else: raise SystemExit('GAGAL: bukan susunan ISO Xbox yang dikenal')
s,n=struct.unpack_from('<2I',h,20);f.seek(B+s*2048);D=f.read(n)
antre=[0];sudah=set()
while antre:
    p=antre.pop()
    if p in sudah or p+14>len(D): continue
    sudah.add(p)
    l,r,sek,uk,at,k=struct.unpack_from('<HHIIBB',D,p)
    if l==0xFFFF: continue
    antre+=[x*4 for x in (l,r) if x]
    if D[p+14:p+14+k].lower()==b'default.xbe':
        f.seek(B+sek*2048);d=f.read(uk);open(OUT,'wb').write(d)
        print('OK default.xbe %d byte = %.2f MB, tanda %s'%(len(d),len(d)/1048576,d[:4].decode('latin1')));break
else: raise SystemExit('GAGAL: default.xbe tidak ada di folder utama')
