import sys,csv,re,struct,collections
H='/data/data/com.termux/files/home';sys.path.insert(0,H)
import numpy as np, e10
# POS dan ARAH dari screenshot
pos=np.array([-33.4,-17.9,-5.7]);a=-7.13
base={int(m.group(1)):int(l.split()[1]) for l in open(H+'/mw_list.txt') for m in [re.search(r'ZZDATA(\d+)\.BIN',l,re.I)] if m}
r=[x for x in csv.reader(open(H+'/mw_idx.csv')) if x[0]=='4b91a993'][0]
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
f.seek((base[int(r[1])]+int(r[2]))*2048);A=f.read(int(r[3]))
Cc=np.array([float(v) for v in open(H+'/tiles/tiles.txt').readline().split()[1:4]])
fw=np.array([np.sin(a),np.cos(a),0.0])
mata=Cc+pos*20-fw*6+np.array([0,0,2.2])
L=collections.Counter();J={};Z={}
for i,s,l in e10.kids(A,0,len(A)):
    if i!=0x80134000: continue
    nm=re.findall(rb'Scenery_([A-Za-z0-9_]+)',A[s+16:s+316])
    if not(nm and b'Road' in nm[0]): continue
    for j,s2,l2 in e10.kids(A,s,s+l):
        if j!=0x80134010: continue
        mn,ps=e10.model(A[s2-8:s2+l2])
        if mn.split('_')[0] in ('SHD','PAN','RFL') or 'TRACKBARRIER' in mn: continue
        if not ps: continue
        zb=min(float(W[:,5].min()) for W,_,_ in ps)
        if mn.startswith('TRN_CT_PROPS_HIGHWAY1') and zb>100: continue
        Z[mn]=min(Z.get(mn,1e9),zb)
        for W,tri,h in ps:
            P=W[tri,3:6].astype(np.float64)
            if np.linalg.norm(P-np.roll(P,1,axis=1),axis=2).max()>150: continue
            c=P.mean(1)-mata;d=np.linalg.norm(c,axis=1)+1e-6
            az=np.arccos(np.clip((c[:,0]*fw[0]+c[:,1]*fw[1])/(np.hypot(c[:,0],c[:,1])+1e-6),-1,1))
            el=np.degrees(np.arctan2(c[:,2],np.hypot(c[:,0],c[:,1])))
            ok=(az<np.radians(35))&(el>1)&(el<30)
            if not ok.any(): continue
            n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])
            sudut=np.abs((n*c).sum(1))/2/d**3
            L[mn]+=float(sudut[ok].sum())
            jr=float(d[ok].min());tg=float(c[ok,2].max())
            x=J.get(mn,(1e9,-1e9));J[mn]=(min(x[0],jr),max(x[1],tg))
for mn,v in [x for x in L.most_common() if J[x[0]][0]>300 and J[x[0]][1]>50][:25]:
    print('%s dasar %.0f luas %.4f jarak %.0f tinggi %+.0f'%(mn.replace('TRN_',''),Z[mn],v,*J[mn]))
