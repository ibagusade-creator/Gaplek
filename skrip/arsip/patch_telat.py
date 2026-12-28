s = open('main.c').read()
def ganti(a, b):
    global s
    if s.count(a) != 1: raise SystemExit('GAGAL (%d): %s' % (s.count(a), a))
    s = s.replace(a, b)
ganti('a_muat, a_gambar, a_gpu, st_n;', 'a_muat, a_gambar, a_gpu, st_n;\nstatic unsigned int f_muat, f_gambar, f_gpu, telat, mdt, mm, mg, mp, mi;')
for x in ('muat', 'gambar', 'gpu'):
    ganti('a_%s += sceKernelGetSystemTimeLow() - t0;' % x, 'f_%s = sceKernelGetSystemTimeLow() - t0; a_%s += f_%s;' % (x, x, x))
ganti(r'%.3f %.2f\n"', r'%.3f %.2f telat %u maks %u m %u g %u p %u ke %u\n"')
ganti('cx, cy, cz, ang); fclose(lf);', 'cx, cy, cz, ang, telat, mdt, mm, mg, mp, mi); fclose(lf);')
ganti('st_n = a_muat = a_gambar = a_gpu = 0;', 'st_n = a_muat = a_gambar = a_gpu = telat = mdt = 0;')
ganti('sceGuSwapBuffers();', '''sceGuSwapBuffers();
        { static unsigned int lalu = 0; unsigned int kini = sceKernelGetSystemTimeLow(), dt = kini - lalu;
          if (lalu && trk) { if (dt > 38000) telat++; if (dt > mdt) { mdt = dt; mm = f_muat; mg = f_gambar; mp = f_gpu; mi = st_n; } }
          lalu = kini; }''')
open('main.c', 'w').write(s)
print('OK')
