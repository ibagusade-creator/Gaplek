import re,sys
s=open('main.c').read()
def P(x): return r'\s*'.join(map(re.escape,re.findall(r'\w+|[^\w\s]',x)))
def ganti(pola,baru):
    global s
    n=len(re.findall(pola,s,re.S))
    if n!=1: sys.exit('GAGAL (%d): %s'%(n,pola[:60]))
    s=re.sub(pola,lambda m:baru,s,flags=re.S)
ganti(P('#define MAXS 64'),'#define MAXS 128')
ganti(P('t->lv != r) free_slot'),'(t->lv != r && t->lv != 3)) free_slot')
ganti(P('int loads = 0, pend = 0;')+'.*?'+P('loads++; }'),'''int loads = 0, cl = 0, pend = 0;
    for (int ps = 0; ps < 4; ps++) for (int e = 0; e < ntle; e++) {
        TEnt *t = &tle[e];
        int dx = abs(t->tx - ctx), dy = abs(t->ty - cty), r = dx > dy ? dx : dy;
        if (tfail[e] || r > 3) continue;
        if (ps == 0 ? t->lv != 3 : (r != ps - 1 || t->lv != r)) continue;
        int have = 0, fr = -1;
        for (int s = 0; s < MAXS; s++) { if (sls[s].e == e) have = 1; if (sls[s].e < 0 && fr < 0) fr = s; }
        if (have) continue;
        if (fr < 0 || (ps ? loads >= 2 : cl >= 4)) { if (r <= 1) pend++; continue; }
        char pth[300]; snprintf(pth, sizeof pth, "%s%s", tdir, t->nm);
        if (load_tile(pth, &sls[fr])) sls[fr].e = e; else tfail[e] = 1;
        if (ps) loads++; else cl++;
    }''')
ganti(P('static void draw_tiles'),'''static int slot_tri(const Slot *s) {
    int n = 0;
    for (unsigned int k = 0; k < s->np; k++) n += s->p[k].ni / 3;
    return n;
}
static void draw_tiles''')
ganti(P('int budget = 48000;')+'.*?'+P('budget -= ntri;'),'''int extra = 48000, m[MAXS], first = 1;
    for (int q = 0; q < n; q++) {
        TEnt *t = &tle[sls[order[q]].e];
        m[q] = -1;
        for (int j = 0; j < n; j++) {
            TEnt *u = &tle[sls[order[j]].e];
            if (u->tx == t->tx && u->ty == t->ty && u->lv != t->lv) m[q] = order[j];
        }
        if (t->lv == 3 && m[q] >= 0) m[q] = -2;
        else if (m[q] >= 0) extra -= slot_tri(&sls[m[q]]);
    }
    for (int q = 0; q < n; q++) {
        if (m[q] == -2) continue;
        Slot *sl = &sls[order[q]];
        int beda = slot_tri(sl) - (m[q] >= 0 ? slot_tri(&sls[m[q]]) : 0);
        if (first || beda <= extra) extra -= beda;
        else if (m[q] >= 0) sl = &sls[m[q]];
        else continue;
        first = 0;''')
open('main.c','w').write(s)
print('OK')
