import os,re,sys
def P(x): return r'\s*'.join(map(re.escape,re.findall(r'\w+|[^\w\s]',x)))
def muat(path):
    global s,nama
    nama=path;s=open(path).read()
def ganti(pola,baru,jumlah=1):
    global s
    n=len(re.findall(pola,s,re.S))
    if n!=jumlah: sys.exit('GAGAL %s (%d): %s'%(nama,n,pola[:70]))
    s=re.sub(pola,lambda m:baru,s,flags=re.S)
e10=os.path.expanduser('~/e10.py')
muat(e10)
ganti(P('T=500.0;SC=0.05;CAP=30000'),'T=250.0;SC=0.05;CAP=12000')
baru_e10=s
muat('main.c')
ganti(P('#define MAXS 128'),'#define MAXS 256')
ganti(r'\b700\b','3000',4)
ganti(P('static void update_tiles'),'''// tingkat detail per cincin: 0-1 penuh (bertekstur), 2 = a, 3-4 = b, 5-6 = c
static const int LR[7] = { 0, 0, 1, 2, 2, 3, 3 };
static void update_tiles''')
ganti(P('if (r > 3 || (t->lv != r && t->lv != 3))'),'if (r > 6 || (t->lv != LR[r] && t->lv != 3))')
ganti(P('ps < 4;'),'ps < 8;')
ganti(P('if (tfail[e] || r > 3) continue;'),'if (tfail[e] || r > 6) continue;')
ganti(P('if (ps == 0 ? t->lv != 3 : (r != ps - 1 || t->lv != r)) continue;'),
      'if (ps == 0 ? t->lv != 3 : (r != ps - 1 || t->lv == 3 || t->lv != LR[r])) continue;')
ganti(P('loads >= 2'),'loads >= 3')
kanan=P('(fabsf(dx) > tw || fabsf(dy) > tw)) continue;')
ganti(kanan,'''(fabsf(dx) > tw || fabsf(dy) > tw)) continue;
        // buang tile jauh di samping pandangan
        if (fabsf(dx * fy - dy * fx) > dx * fx + dy * fy + 1.5f * tw && (fabsf(dx) > tw || fabsf(dy) > tw)) continue;''')
ganti(P('if (t->lv == 3 && m[q] >= 0) m[q] = -2; else if (m[q] >= 0) extra -= slot_tri(&sls[m[q]]);'),
'''if (t->lv == 3 && m[q] >= 0) m[q] = -2;
        else if (m[q] >= 0) extra -= slot_tri(&sls[m[q]]);
        else if (t->lv == 3) { extra -= slot_tri(&sls[order[q]]); m[q] = -3; }''')
ganti(P('if (first || beda <= extra) extra -= beda; else if (m[q] >= 0) sl = &sls[m[q]]; else continue; first = 0;'),
'''if (m[q] != -3) {
            if (first || beda <= extra) extra -= beda;
            else if (m[q] >= 0) sl = &sls[m[q]];
            else continue;
            first = 0;
        }''')
open('main.c','w').write(s);open(e10,'w').write(baru_e10)
print('OK')
