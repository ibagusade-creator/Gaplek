import os,sys
p=os.path.expanduser('~/e10.py');s=open(p).read()
for a,b in (("in ('SHD','PAN'): continue","in ('SHD','PAN','RFL') or 'CHEVRONTALL' in mn: continue"),
            ("if kat not in URUT: continue","if kat not in URUT or 'CHEVRONTALL' in M[hs[0]][0]: continue")):
    if s.count(a)!=1: sys.exit('GAGAL: '+a)
    s=s.replace(a,b)
open(p,'w').write(s);print('OK')
