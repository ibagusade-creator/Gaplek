import re
s = open('main.c').read()
if 'loader_thread' in s: raise SystemExit('sudah dipatch')

def ganti(pola, isi):
    global s
    n = len(re.findall(pola, s, re.S))
    if n != 1: raise SystemExit('GAGAL (%d): %s' % (n, pola))
    s = re.sub(pola, lambda m: isi(m.group(0)), s, flags=re.S)

ganti(r'unsigned int tid\[256\]; \} Slot;',
      lambda m: 'unsigned int tid[256]; volatile int job; int je; } Slot;')

ganti(r'static void update_tiles\(', lambda m: '''static SceUID lsema = -1;
static int loader_thread(SceSize args, void *argp) {
    for (;;) {
        sceKernelWaitSema(lsema, 1, NULL);
        for (int s = 0; s < MAXS; s++) if (sls[s].job == 1) {
            char pth[300]; snprintf(pth, sizeof pth, "%s%s", tdir, tle[sls[s].je].nm);
            sls[s].job = load_tile(pth, &sls[s]) ? 2 : 3;
            break;
        }
    }
    return 0;
}
''' + m)

ganti(r'int cty = [^;]*;', lambda m: m + '''
    if (lsema < 0) {
        lsema = sceKernelCreateSema("muat", 0, 0, MAXS, NULL);
        SceUID th = sceKernelCreateThread("muat", loader_thread, 0x18, 0x8000, PSP_THREAD_ATTR_USER, NULL);
        if (th >= 0) sceKernelStartThread(th, 0, NULL);
    }
    for (int s = 0; s < MAXS; s++) {
        if (sls[s].job == 2) { sls[s].e = sls[s].je; sls[s].job = 0; }
        else if (sls[s].job == 3) { tfail[sls[s].je] = 1; sls[s].job = 0; }
    }''')

ganti(r'if \(r > 6 \|\| \(t->lv != LR\[r\] && t->lv != 3\)\) free_slot\(&sls\[s\]\);',
      lambda m: '''int buang = r > 6;
        if (!buang && t->lv != LR[r] && t->lv != 3)
            for (int q = 0; q < MAXS; q++) if (sls[q].e >= 0) {
                TEnt *u = &tle[sls[q].e];
                if (u->tx == t->tx && u->ty == t->ty && u->lv == LR[r]) { buang = 1; break; }
            }
        if (buang) free_slot(&sls[s]);''')

ganti(r'int loads = 0, cl = 0, pend = 0;',
      lambda m: 'int fly = 0, pend = 0;\n    for (int s = 0; s < MAXS; s++) if (sls[s].job) fly++;')

ganti(r'for \(int s = 0; s < MAXS; s\+\+\) \{ if \(sls\[s\]\.e == e\) have = 1;[^}]*\}',
      lambda m: '''for (int s = 0; s < MAXS; s++) {
            if (sls[s].e == e) have = 1;
            if (sls[s].job && sls[s].je == e) { have = 1; if (r <= 1) pend++; }
            if (sls[s].e < 0 && !sls[s].job && fr < 0) fr = s;
        }''')

ganti(r'if \(fr < 0 \|\| \(ps \? loads.*?if \(ps\) loads\+\+; else cl\+\+;',
      lambda m: '''if (r <= 1) pend++;
        if (fr < 0 || fly >= 2) continue;
        sls[fr].je = e; sls[fr].job = 1; fly++;
        sceKernelSignalSema(lsema, 1);''')

open('main.c', 'w').write(s)
print('OK')
