import numpy as np,cv2
d=np.load('../sfm.npz');X=d['X'];cam=d['cam'];f=d['f'];rng=np.random.default_rng(1)
exec(open('../mundo.py').read().split("def plano")[1].join(['def plano','']).split('C=np')[0])
C=np.array([-cv2.Rodrigues(a[:3])[0].T@a[3:] for a in cam])
c,n,b=plano(X,.004)
for _ in range(5):
    m=abs((X-c)@n)<.008;c=X[m].mean(0);n=np.linalg.svd(X[m]-c)[2][2]
if (C.mean(0)-c)@n<0:n=-n
h=(X-c)@n;g=h[(h<-.55)&(h>-.72)];piso=np.median(g);esc=.77/-piso
print('tampo',m.sum(),'rms mm',round((h[m]*esc*1000).std(),2),'piso',len(g),'mm p5/p50/p95',np.percentile(g*esc*1000,[5,50,95]).round(0),'escala',round(esc,4))
B=X[(h<-.12)&(h>-.45)];cv,nv,bv=plano(B,.006);print('face',bv.sum(),'ângulo com tampo',round(np.degrees(np.arccos(abs(nv@n))),2))
z=n;xa=nv-(nv@z)*z;xa/=np.linalg.norm(xa)
if (c-cv)@xa<0:xa=-xa
y=np.cross(z,xa);R=np.stack([xa,y,z]);o=cv+((c+piso*n-cv)@z)*z
W=((X-o)@R.T)*esc
cs=[]
for a in cam:
    Rc=cv2.Rodrigues(a[:3])[0];cs.append((Rc@R.T,(Rc@o+a[3:])*esc))
np.savez('../mundo.npz',W=W,f=f,R=np.array([a for a,_ in cs]),t=np.array([b for _,b in cs]))
print('câmeras',[(-(a.T@b)).round(2).tolist() for a,b in cs])
F=(W[:,2]>.05)&(abs(W[:,0])<.12)&(W[:,2]<.77)
for a in np.arange(.15,.78,.05):
    k=F&(abs(W[:,2]-a)<.025); print(round(a,2),k.sum(),(np.percentile(W[k,0],[20,50,80])*1000).round(0) if k.sum()>4 else '',end=' | ')
