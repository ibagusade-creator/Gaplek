H = '/data/data/com.termux/files/home/'
rows = {l.split(',')[0]: l.strip().split(',') for l in open(H + 'mw_idx.csv')}
def h(s):
    v = 0xFFFFFFFF
    for c in s.encode(): v = (v * 33 + c) & 0xFFFFFFFF
    return '%08x' % v
known = {'68806d05': 'GIN_GALLARDO', '33e4a507': 'GIN_MURCIELAGO'}
found = 0
for d in ('', 'SOUND\\', 'SOUND\\ENGINE\\', 'SOUND\\GIN\\', 'SOUND\\ENGINE\\GIN\\', 'SOUND\\GINSU\\'):
    for case in (str, str.upper, str.lower):
        for ext in ('.gin', '.GIN', '.Gin'):
            for want, nm in known.items():
                for dd in (d, d.lower()):
                    if h(dd + case(nm) + ext) == want:
                        t = h(dd + case('GIN_TVR_Cerbera') + ext)
                        print('pola:', repr(dd), case.__name__, ext, '-> Cerbera', t, rows.get(t))
                        found += 1
print('cocok:', found)
