import re
H = '/data/data/com.termux/files/home/'
ISO = '/storage/emulated/0/MostWanted/NFSBLACKp.iso'
lst = [l.split(None, 2) for l in open(H + 'mw_list.txt') if len(l.split(None, 2)) == 3]
base = {}
for s, lba, p in lst:
    m = re.match(r'NFS/ZZDATA(\d+)\.BIN', p.strip())
    if m: base[int(m[1])] = int(lba) * 2048
found = [(p.strip(), int(lba) * 2048, int(s)) for s, lba, p in lst if 'ATTRIB' in p.upper()]
rows = {l.split(',')[0]: l.strip().split(',') for l in open(H + 'mw_idx.csv')}
for nm in ('GLOBAL\\ATTRIBUTES.BIN', 'GLOBAL\\attributes.bin'):
    v = 0xFFFFFFFF
    for c in nm.encode(): v = (v * 33 + c) & 0xFFFFFFFF
    r = rows.get('%08x' % v)
    if r: found.append((nm, base[int(r[1])] + int(r[2]) * 2048, int(r[3])))
print('berkas:', found)
for name, off, size in found:
    with open(ISO, 'rb') as f:
        f.seek(off); d = f.read(size)
    print(name, len(d), d[:8])
    s = [x.decode() for x in re.findall(rb'[ -~]{3,}', d)]
    hit = [i for i, x in enumerate(s) if re.search(r'GIN_BMW|CAR_49|m3gtr', x, re.I)]
    print('cocok:', len(hit))
    for i in hit[:25]:
        print(i, s[max(0, i-3):i+4])
