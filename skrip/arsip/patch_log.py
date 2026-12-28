s = open('main.c').read()
if 'gagal_mem' in s: raise SystemExit('sudah dipatch')
def ganti(a, b):
    global s
    if s.count(a) != 1: raise SystemExit('GAGAL (%d): %s' % (s.count(a), a))
    s = s.replace(a, b)
ganti('static int load_tile(', 'static volatile int gagal_mem = 0;\nstatic int load_tile(')
ganti('if (!s->p[k].v || !s->p[k].i) {', 'if (!s->p[k].v || !s->p[k].i) { gagal_mem = 1;')
ganti('sls[s].job = load_tile(pth, &sls[s]) ? 2 : 3;', '''gagal_mem = 0;
            int hasil = load_tile(pth, &sls[s]);
            if (!hasil) {
                char lp[300]; snprintf(lp, sizeof lp, "%slog.txt", tdir);
                FILE *lf = fopen(lp, "a");
                if (lf) { fprintf(lf, "GAGAL %s mem %d pakai %d\\n", tle[sls[s].je].nm, gagal_mem, (int)mallinfo().uordblks); fclose(lf); }
            }
            sls[s].job = hasil ? 2 : 3;''')
open('main.c', 'w').write(s)
print('OK')
