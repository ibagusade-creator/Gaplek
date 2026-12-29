# data jalan traffic (RNgp) dari ISO -> rn.bin
import os,sys,struct
with open(os.environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso'),'rb') as f:
    f.seek(545110128); d=f.read(340076)
assert len(d)==340076 and struct.unpack('<6H',d[:12])==(710,4385,6538,0,1308,0), 'GAGAL: data jalan tidak cocok'
open(sys.argv[1],'wb').write(d)
print('OK rn.bin',len(d))
