import math,struct,collections,sys
M=sys.argv[1] if len(sys.argv)>1 else '/storage/emulated/0/IDM/PSP/GAME/MWVIEW/tiles/'
p=[l.split() for l in open(M+'log.txt') if ' pos ' in l][-1]
i=p.index('pos');cx,cy,ang=float(p[i+1]),float(p[i+2]),float(p[i+4])
L=open(M+'tiles.txt').read().split('\n');h=L[0].split()
C=(float(h[1]),float(h[2]));SC=float(h[5]);T=float(h[7]);X0,Y0=int(h[9]),int(h[11])
fx,fy=math.sin(ang),math.cos(ang)
lantai=collections.defaultdict(set);tegak={}
for l in L[1:]:
    if not l: continue
    nm,tx,ty=l.split()[:3]
    dx=abs(((int(tx)+X0+.5)*T-C[0])*SC-cx);dy=abs(((int(ty)+Y0+.5)*T-C[1])*SC-cy);tw=T*SC
    if max(dx,dy)>1.6*tw: continue
    jauh=max(dx,dy)>0.8*tw
    D=open(M+nm,'rb').read();n=struct.unpack_from('<I',D,8)[0];q=12+8*n
    for k in range(n):
        nv,ni=struct.unpack_from('<2I',D,12+8*k)
        V=[struct.unpack_from('<3f',D,q+24*j+12) for j in range(nv)];q+=24*nv
        I=struct.unpack_from('<%dH'%ni,D,q);q+=2*ni
        for t in range(0,ni-2,3):
            P=[V[I[t+j]] for j in range(3)]
            R=[(((v[0]-cx)*fx+(v[1]-cy)*fy)/SC,((v[0]-cx)*fy-(v[1]-cy)*fx)/SC,v[2]/SC) for v in P]
            if max(r[0] for r in R)<-2 or min(r[0] for r in R)>12 or max(r[1] for r in R)<-1 or min(r[1] for r in R)>1: continue
            a=[R[1][j]-R[0][j] for j in range(3)];b=[R[2][j]-R[0][j] for j in range(3)]
            N=(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]);nl=math.sqrt(sum(c*c for c in N))
            if nl<1e-6: continue
            if abs(N[2])>0.5*nl:
                det=a[0]*b[1]-b[0]*a[1]
                for d in range(-2,13):
                    u=((d-R[0][0])*b[1]-b[0]*(0-R[0][1]))/det;w=(a[0]*(0-R[0][1])-(d-R[0][0])*a[1])/det
                    if u>=-.001 and w>=-.001 and u+w<=1.001: lantai[d].add((round(R[0][2]+u*a[2]+w*b[2],1),'*' if jauh else ''))
            else:
                for o in (-0.9,0,0.9):
                    s=[r[1]-o for r in R];X=[]
                    for e,f in ((0,1),(1,2),(2,0)):
                        if (s[e]<0)!=(s[f]<0):
                            g=s[e]/(s[e]-s[f]);X.append((R[e][0]+g*(R[f][0]-R[e][0]),R[e][2]+g*(R[f][2]-R[e][2])))
                    if len(X)!=2: continue
                    d=round(min(X[0][0],X[1][0]))
                    if -2<=d<=12:
                        z=[X[0][1],X[1][1]];old=tegak.get(d,(1e9,-1e9))
                        tegak[d]=(min(old[0],*z),max(old[1],*z))
print('pos %.2f %.2f ang %.2f'%(cx,cy,ang))
for d in range(-2,13):
    s=' '.join('%.1f%s'%x for x in sorted(lantai[d]))
    t=' | TEGAK %.1f..%.1f'%tegak[d] if d in tegak else ''
    print('%3d m: %s%s'%(d,s,t))
G=open(M+'garis.bin','rb').read()
for k in range(struct.unpack_from('<I',G,4)[0]):
    ax,ay,bx,by,z=struct.unpack_from('<5f',G,8+20*k)
    a=((ax-cx)*fx+(ay-cy)*fy)/SC;al=((ax-cx)*fy-(ay-cy)*fx)/SC
    b=((bx-cx)*fx+(by-cy)*fy)/SC;bl=((bx-cx)*fy-(by-cy)*fx)/SC
    for o in (-0.9,0,0.9):
        if (al<o)!=(bl<o):
            d=a+(o-al)/(bl-al)*(b-a)
            if -2<=d<=12: print('GARIS %.1f m z %.1f'%(d,z/SC));break
