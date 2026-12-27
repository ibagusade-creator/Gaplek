import sys
p='/data/data/com.termux/files/home/NFSMW-PSP/main.c'
s=open(p).read()
if 'mata = ey' in s: sys.exit('BATAL, sudah dipatch')
ganti=[
('float laju = 0.0f, ca = 0.0f;','float laju = 0.0f, ca = 0.0f; ScePspFVector3 mata = { 0.0f, 0.0f, 0.0f };'),
('            sceGumLookAt(&ey, &ce, &up);\n            sceGumMatrixMode(GU_MODEL);\n',
'''            mata = ey;
            ScePspFVector3 nol = { 0.0f, 0.0f, 0.0f }, arahk = { ce.x - ey.x, ce.y - ey.y, ce.z - ey.z }, geser = { -ey.x, -ey.y, -ey.z };
            sceGumLookAt(&nol, &arahk, &up);
            sceGumMatrixMode(GU_MODEL);
            sceGumTranslate(&geser);
'''),
('ScePspFVector3 pm = { cx, cy, kz };','ScePspFVector3 pm = { cx - mata.x, cy - mata.y, kz - mata.z };')]
for a,b in ganti:
    if s.count(a)!=1: sys.exit('BATAL, titik sisip %d kali: %s'%(s.count(a),a[:50]))
for a,b in ganti: s=s.replace(a,b)
open(p,'w').write(s);print('getar diperbaiki')
