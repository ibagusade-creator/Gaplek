exec(open('/data/data/com.termux/files/home/rx7cek.py').read().split("print('MOBIL')")[0])
cars = {d[12+i*20+16] for i in range(46)}
used = {d[12+46*20+4+e*16+j*4] for e in cars for j in range(4)}
bank = lambda k: struct.unpack_from('<H', d, 12+46*20+4+33*16+4+k*80+32)[0]
ub = {bank(k) for k in used}
print('baris kosong (baris, bank):', [(k, bank(k)) for k in range(43) if k not in used])
print('bank tidak dipakai:', sorted({int(k[5:-5]) for k in items if k.startswith('aems-')} - ub))
