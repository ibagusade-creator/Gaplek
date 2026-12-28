p='/data/data/com.termux/files/home/e10.py';s=open(p).read()
a="""    G=[]
    for W,tri,h in TL:
        V=W[tri.ravel()].copy();V[:,3:6]=(V[:,3:6]-Cc)*SC
        for i in range(0,len(V),30000): G.append((h,V[i:i+30000]))
"""
b="""    G=[];K=collections.defaultdict(list)
    for W,tri,h in TL:
        V=W[tri.ravel()].copy();V[:,3:6]=(V[:,3:6]-Cc)*SC;X=V.reshape(-1,3,6)
        c=np.floor(X[:,:,3:5].mean(1)/20).astype(int)
        for k in np.unique(c,axis=0): K[(h,int(k[0]),int(k[1]))].append(X[np.all(c==k,axis=1)].reshape(-1,6))
    for key,lst in K.items():
        V=np.concatenate(lst)
        for i in range(0,len(V),30000): G.append((key[0],V[i:i+30000]))
"""
assert s.count(a)==1,'GAGAL: titik sisip tidak pas'
open(p,'w').write(s.replace(a,b));print('OK gabung')
