import os,sys
def patch(path,pairs):
    s=open(path).read()
    for a,b in pairs:
        if s.count(a)!=1: sys.exit('GAGAL %s (%d): %s'%(path,s.count(a),a[:40]))
        s=s.replace(a,b)
    return s
t=os.path.expanduser('~/t2.py')
# byte +85: 1 = potongan (cutout), byte +86: 1 = campur (blend); selain itu padat
a=patch(t,[("r[12:36].split(b'\\0')[0])","r[12:36].split(b'\\0')[0],1 if r[85]==1 or r[86]==1 else 0)"),
           ("w,ht,f,d,_=T[h]","w,ht,f,d,_,m=T[h]"),
           ("ht,f,len(b))+b)","ht,f|m<<8,len(b))+b)")])
b=patch('main.c',[("sceGuEnable(GU_ALPHA_TEST);\n                sceGuTexMode(tx->f == 34 ?",
 "if (tx->f >> 8) sceGuEnable(GU_ALPHA_TEST); else sceGuDisable(GU_ALPHA_TEST);\n                sceGuTexMode((tx->f & 255) == 34 ?")])
open(t,'w').write(a);open('main.c','w').write(b)
print('OK')
