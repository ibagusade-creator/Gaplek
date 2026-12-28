# daun.py : tekstur daun tidak lagi menahan mobil. Jalankan di ~/NFSMW-PSP
import struct, re, glob
D = '/storage/emulated/0/IDM/PSP/GAME/MWVIEW/tiles/'
ISO = '/storage/emulated/0/MostWanted/NFSBLACKp.iso'
s = open('main.c').read()
assert 'static int daun(' not in s, 'GAGAL: sudah terpasang'
def ganti(s, a, b):
    assert s.count(a) == 1, 'GAGAL: titik sisip tidak pas: ' + a
    return s.replace(a, b)
ada = set()
for nm in glob.glob(D + 't_*.bin'):
    f = open(nm, 'rb')
    if f.read(4) != b'MWCR': continue
    n = struct.unpack('<2I', f.read(8))[1]; c = struct.unpack('<%dI' % (2*n), f.read(8*n))
    f.seek(sum(24*c[2*k] + 2*c[2*k+1] for k in range(n)), 1)
    ada.update(struct.unpack('<%dI' % n, f.read(4*n)))
print('mencari nama daun di ISO, tunggu...')
R = re.compile(rb'[A-Z0-9_]{0,20}(?:TREETOP|LEAF|LEAVES|FOLIAGE|BUSH|FALLTREE)[A-Z0-9_]{0,20}')
H = {0xc874ac8f: 'ORG_CT_FALLTREETOP1'}; sisa = b''
with open(ISO, 'rb') as f:
    while True:
        b = f.read(1 << 24)
        if not b: break
        d = sisa + b
        for m in R.finditer(d):
            a = m.start(); x = d[a:a+28]; n = m.group()
            if len(x) == 28 and len(n) < 24 and not x[len(n):24].strip(b'\0'):
                k = struct.unpack_from('<I', x, 24)[0]
                if k in ada and b'TRUNK' not in n: H[k] = n.decode()
        sisa = d[-64:]
print('DAUN', len(H), sorted(H.values()))
F = ('/* tekstur daun: tembus */\nstatic int daun(unsigned int h) {\n    static const unsigned int J[] = { '
     + ', '.join('0x%08xu' % k for k in sorted(H)) +
     ' };\n    for (unsigned int i = 0; i < sizeof J / sizeof J[0]; i++) if (J[i] == h) return 1;\n    return 0;\n}\n')
s = ganti(s, 'static int tabrak(', F + 'static int tabrak(')
a = '            TPart *p = &sls[s].p[k];\n            const float *kb = kotak(s, k);'
i = s.index(a, s.index('static int tabrak('))  # hanya di tabrakan, bukan di pijakan tanah
s = s[:i] + '            if (daun(sls[s].tid[k])) continue;\n' + s[i:]
open('main.c', 'w').write(s)
print('OK daun')
