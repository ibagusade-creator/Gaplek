import sys,csv,re,struct,collections
H='/data/data/com.termux/files/home';sys.path.insert(0,H)
import numpy as np, e10
base={int(m.group(1)):int(l.split()[1]) for l in open(H+'/mw_list.txt') for m in [re.search(r'ZZDATA(\d+)\.BIN',l,re.I)] if m}
r=[x for x in csv.reader(open(H+'/mw_idx.csv')) if x[0]=='4b91a993'][0]
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
f.seek((base[int(r[1])]+int(r[2]))*2048);A=f.read(int(r[3]))
M=[]
for i,s,l in e10.kids(A,0,len(A)):
    if i!=0x80134000: continue
    nm=re.findall(rb'Scenery_([A-Za-z0-9_]+)',A[s+16:s+316])
    if not(nm and b'Road' in nm[0]): continue
    for j,s2,l2 in e10.kids(A,s,s+l):
        if j!=0x80134010: continue
        mn,ps=e10.model(A[s2-8:s2+l2])
        if mn.split('_')[0] in ('SHD','PAN','RFL') or 'TRACKBARRIER' in mn: continue
        for W,tri,h in ps:
            P=W[tri,3:6].astype(np.float64)
            buang=np.linalg.norm(P-np.roll(P,1,axis=1),axis=2).max()>150
            M.append((mn,P.reshape(-1,3),bool(buang)))
print('POTONGAN',len(M),'dibuang karena sisi > 150 m:',sum(b for _,_,b in M))
for t in ('HIGHWAY1_01_CHOP_G25_6','HIGHWAY1_03_CHOP_G15_0_DEINST1_G81','HIGHWAY1_03_CHOP_G25_4','HIGHWAY1_05_CHOP_G25_1','HIGHWAY1_02_CHOP_Q8_0'):
    n='TRN_CT_PROPS_'+t
    V=[P for m,P,b in M if m==n]
    if not V: print(t,'tidak ketemu');continue
    V=np.concatenate(V);lo=V.min(0);hi=V.max(0)
    D=[(m,P,b) for m,P,b in M if m!=n and np.all(P.max(0)[:2]>lo[:2]) and np.all(P.min(0)[:2]<hi[:2]) and P[:,2].min()<lo[2]]
    print(t,'tinggi %.0f..%.0f lebar %.0fx%.0f m'%(lo[2],hi[2],hi[0]-lo[0],hi[1]-lo[1]))
    print('  di bawahnya: potongan %d, terendah %.0f, tertinggi %.0f, dibuang %s'%(len(D),min([P[:,2].min() for _,P,_ in D],default=0),max([P[:,2].max() for _,P,_ in D],default=0),sorted(set(m for m,_,b in D if b))[:4]))
