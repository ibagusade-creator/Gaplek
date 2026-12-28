exec(open('/data/data/com.termux/files/home/rx7cek.py').read().split("print('MOBIL')")[0])
use, ub = {}, set()
for i in range(46):
    r = d[12+i*20:32+i*20]
    for j in range(4):
        k = d[12+46*20+4+r[16]*16+j*4]
        use.setdefault(k, []).append('%s:%d' % (r[:12].split(b'\0')[0].decode(), j+1))
for k in range(43):
    b = d[12+46*20+4+33*16+4+k*80+32]
    if k in use: ub.add(b)
    print(k, 'bank', b, ' '.join(use.get(k, [])))
print('bank tidak dipakai:', sorted({int(k[5:-5]) for k in items if k.startswith('aems-')} - ub))
