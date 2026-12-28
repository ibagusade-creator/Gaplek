import re, sys, struct, wave, importlib
H = '/data/data/com.termux/files/home/'
sys.path.insert(0, H + 'OpenUG2-PSP-040/tools')
ISO = '/storage/emulated/0/MostWanted/NFSBLACKp.iso'
OUT = '/storage/emulated/0/Download/CarreraGT/bankmw/'
base = {}
for l in open(H + 'mw_list.txt'):
    m = re.match(r'(\d+) (\d+) NFS/ZZDATA(\d+)\.BIN', l)
    if m: base[int(m[3])] = int(m[2]) * 2048
rows = {l.split(',')[0]: l.strip().split(',') for l in open(H + 'mw_idx.csv')}

def bank(n):
    for ext in ('ABK', 'abk'):
        v = 0xFFFFFFFF
        for c in ('SOUND\\ENGINE\\CAR_%02d_ENG_MB_EE.%s' % (n, ext)).encode():
            v = (v * 33 + c) & 0xFFFFFFFF
        r = rows.get('%08x' % v)
        if r:
            with open(ISO, 'rb') as f:
                f.seek(base[int(r[1])] + int(r[2]) * 2048)
                return f.read(int(r[3]))

def build(mod, n):
    data = bank(n)
    if data is None: raise ValueError('bank EE tidak ada di indeks')
    mod.archived = lambda game, path: data
    return mod.aems_bank(None, n)[0]

ca = None
for name in ('convert_audio', 'convert_audio_fb'):
    try:
        mod = importlib.import_module(name)
        size = len(build(mod, 62))
        print(name, 'CAR_62 =', size, 'B')
        if size == 93703: ca = mod; break
    except Exception as e:
        print(name, 'gagal:', e)
if ca is None: sys.exit('tidak ada converter yang cocok, berhenti')

for n in (49, 51, 53):
    try:
        b = build(ca, n)
        nl = struct.unpack_from('<4s2I3f', b, 0)[2]
        ds, out = 24 + 20 * nl, []
        for i in range(nl):
            rate, ns, rev, o, sz = struct.unpack_from('<2IfII', b, 24 + 20 * i)
            pcm = ca.decode_xa(b, ds + o, ds + o + sz, ns, [0, 0])
            if not pcm: continue
            if abs(rate - 16000) > 800:
                pcm = [pcm[min(int(k * rate / 16000), len(pcm) - 1)] for k in range(int(len(pcm) * 16000 / rate))]
                rate = 16000
            out += (pcm * (int(2.5 * rate) // len(pcm) + 1))[:int(2.5 * rate)] + [0] * int(0.4 * rate)
        with wave.open(OUT + 'CAR_%02d_EE.wav' % n, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
            w.writeframes(struct.pack('<%dh' % len(out), *out))
        print('CAR_%02d' % n, 'loop', nl, len(b), 'B, WAV jadi')
    except Exception as e:
        print('CAR_%02d' % n, 'gagal:', e)
