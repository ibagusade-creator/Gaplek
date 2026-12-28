# tampilkan model PAN_/PANORAMA_ (pemandangan jauh), tanpa tabrakan
import shutil
H='/data/data/com.termux/files/home/';pe=H+'e10.py';pm=H+'NFSMW-PSP/main.c'
e=open(pe).read();s=open(pm).read()
assert 'tulis_tampak' in e and 'gambar_bagian' in s,'GAGAL: tampak.py belum terpasang'
assert 'panorama(' not in s and "'PANORAMA':" not in e,'GAGAL: sudah pernah dipasang'
def ganti(t,a,b,n=1):
    assert t.count(a)==n,'GAGAL: titik sisip tidak pas: '+a.strip()[:60]
    return t.replace(a,b)
e=ganti(e,"'XS':4,'XO':5}","'XS':4,'XO':5,'PAN':6,'PANORAMA':7}")
e=ganti(e,"'XW_FDBRICK8MFENCE'))","'XW_FDBRICK8MFENCE','PAN'))",2)
e=ganti(e,"('XO_CONTAINERPILE','XB_BUILDINGWALKWAY'))","('XO_CONTAINERPILE','XB_BUILDINGWALKWAY','PAN'))")
e=ganti(e,'        GW[id(W)]=gid.setdefault(x,len(gid))\n',"        GW[id(W)]=gid.setdefault(x,len(gid))|(32768 if t=='k' and M[v[0]][0].startswith('PAN') else 0)\n")

s=ganti(s,'(l->g < tampak_n && !(tampak_bit[l->g >> 5] & (1u << (l->g & 31))))','((l->g & 0x7fff) < tampak_n && !(tampak_bit[(l->g & 0x7fff) >> 5] & (1u << (l->g & 31))))')
a='static void tanah(float x, float y, float *z) {\n'
s=ganti(s,a,'''/* segitiga pemandangan jauh tidak ikut tabrakan */
static int panorama(const TPart *p, unsigned int i) {
    for (unsigned int j = 0; j < p->nl; j++)
        if (i >= p->l[j].a && i < p->l[j].a + p->l[j].n) return p->l[j].g & 0x8000;
    return 0;
}
'''+a)
a='                float d = (b->y - c->y) * (a->x - c->x) + (c->x - b->x) * (a->y - c->y);\n'
s=ganti(s,a,'                if (panorama(p, i)) continue;\n'+a)
a='                if (nz * nz > 0.25f * (nx * nx + ny * ny + nz * nz)) continue;\n'
s=ganti(s,a,'                if (panorama(p, i)) continue;\n'+a)
compile(e,'e10','exec')
shutil.copy(pe,H+'e10_sebelum_panorama.py')
open(pe,'w').write(e);open(pm,'w').write(s)
print('OK panorama')
