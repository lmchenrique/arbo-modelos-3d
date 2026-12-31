import numpy as np,cv2,itertools
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
P=np.load('../pares2.npz'); f0=2658.; c=np.array([2000.,1126.])
# trilhas por células de 2,5 px
cel={};pos=[];img=[]
def no(i,p):
    k=(i,round(p[0]/4),round(p[1]/4))
    for dx in (0,-1,1):
        for dy in (0,-1,1):
            q=(k[0],k[1]+dx,k[2]+dy)
            if q in cel and np.hypot(*(pos[cel[q]]-p))<3: return cel[q]
    cel[k]=len(pos);pos.append(np.array(p,float));img.append(i);return cel[k]
pai=[]
def raiz(a):
    while pai[a]!=a: pai[a]=pai[pai[a]];a=pai[a]
    return a
ar=[]
for k in P:
    i,j=map(int,k.split('_'))
    for r in P[k]: ar.append((no(i,r[:2]),no(j,r[2:])))
pai=list(range(len(pos)))
for a,b in ar: pai[raiz(a)]=raiz(b)
T={}
for n in range(len(pos)): T.setdefault(raiz(n),[]).append(n)
def junta(t):
    d={}
    for n in t: d.setdefault(img[n],[]).append(pos[n])
    if len(d)<2 or any(np.ptp(np.array(v),axis=0).max()>7 for v in d.values()): return None
    return {a:np.mean(v,0) for a,v in d.items()}
T=[t for t in map(junta,T.values()) if t]
print('trilhas',len(T),np.bincount([len(t) for t in T]))
K=np.array([[f0,0,c[0]],[0,f0,c[1]],[0,0,1]])
cam={}
def comuns(i,j): return [t for t in range(len(T)) if i in T[t] and j in T[t]]
i,j=2,3
ii=comuns(i,j);p=np.array([T[t][i] for t in ii]);q=np.array([T[t][j] for t in ii])
E,m=cv2.findEssentialMat(p,q,K,cv2.USAC_MAGSAC,.9999,2.);_,R,t,m2=cv2.recoverPose(E,p,q,K,mask=m)
cam[i]=(np.zeros(3),np.zeros(3));cam[j]=(cv2.Rodrigues(R)[0].ravel(),t.ravel()); print('par inicial',int((m2>0).sum()),len(ii))
X={}
def proj(rv,t,X,f,k): 
    Y=cv2.Rodrigues(rv)[0]@X.T+t[:,None]; u=Y[:2]/Y[2]; r=(u**2).sum(0); return (f*u*(1+k[0]*r+k[1]*r*r)).T+c,Y[2]
F=[f0,0.,0.]
def tri():
    for n,t in enumerate(T):
        v=[a for a in t if a in cam]
        if len(v)<2: continue
        A=[]
        for a in v:
            M=np.hstack([cv2.Rodrigues(cam[a][0])[0],cam[a][1][:,None]]);u=(t[a]-c)/F[0]
            A+=[u[0]*M[2]-M[0],u[1]*M[2]-M[1]]
        x=np.linalg.svd(np.array(A))[2][-1];x=x[:3]/x[3]
        C=[-cv2.Rodrigues(cam[a][0])[0].T@cam[a][1] for a in v]
        ang=max(np.degrees(np.arccos(np.clip(np.dot((x-A1)/np.linalg.norm(x-A1),(x-B1)/np.linalg.norm(x-B1)),-1,1))) for A1,B1 in itertools.combinations(C,2))
        e=[proj(cam[a][0],cam[a][1],x[None],F[0],F[1:]) for a in v]
        if all(z[0]>0 for _,z in e) and max(np.hypot(*(y[0]-t[a])) for (y,_),a in zip(e,v))<lim and ang>1.5: X[n]=x
        else: X.pop(n,None)
def ba(liv):
    cs=sorted(cam);xs=sorted(X);ci={a:k for k,a in enumerate(cs)}
    ob=[(ci[a],k,T[n][a]) for k,n in enumerate(xs) for a in T[n] if a in cam]
    I=np.array([o[0] for o in ob]);J=np.array([o[1] for o in ob]);U=np.array([o[2] for o in ob]);nc=len(cs)
    x0=np.r_[np.log(F[0]/f0),F[1],F[2],np.concatenate([np.r_[cam[a][0],cam[a][1]] for a in cs]),np.concatenate([X[n] for n in xs])]
    def res(v):
        f=f0*np.exp(v[0]);C=v[3:3+6*nc].reshape(-1,6);Q=v[3+6*nc:].reshape(-1,3)[J]
        Rm=np.array([cv2.Rodrigues(r[:3])[0] for r in C]);Y=np.einsum('nij,nj->ni',Rm[I],Q)+C[I,3:]
        u=Y[:,:2]/Y[:,2:];r=(u**2).sum(1);e=(f*u*(1+v[1]*r+v[2]*r*r)[:,None]+c-U)
        return np.r_[e.ravel(),(v[0])*200,v[1]*200,v[2]*200,(np.linalg.norm(C[1,3:])-1)*1e3,C[0]*1e4]
    s=lil_matrix((2*len(ob)+10,len(x0)),dtype=int);n=np.arange(len(ob))
    for d in range(2):
        s[2*n+d,0]=s[2*n+d,1]=s[2*n+d,2]=1
        for k in range(6): s[2*n+d,3+6*I+k]=1
        for k in range(3): s[2*n+d,3+6*nc+3*J+k]=1
    for d in range(10): s[2*len(ob)+d,:3+6*nc]=1
    r=least_squares(res,x0,jac_sparsity=s,loss='soft_l1',f_scale=1.5,method='trf',max_nfev=2*liv,x_scale='jac')
    v=r.x;F[:]=[f0*np.exp(v[0]),v[1],v[2]]
    for k,a in enumerate(cs): cam[a]=(v[3+6*k:6+6*k],v[6+6*k:9+6*k])
    for k,n in enumerate(xs): X[n]=v[3+6*nc+3*k:6+6*nc+3*k]
    e=np.hypot(*(res(v)[:2*len(ob)].reshape(-1,2).T));print('cams',[a+1 for a in cs],'pts',len(xs),'erro mediano',round(np.median(e),2),'p90',round(np.percentile(e,90),2),'f',round(F[0]),np.round(F[1:],3),flush=True)
lim=12;tri();ba(15)
for a in (4,0,1,5):
    n=[k for k in X if a in T[k]];ok,rv,tv,inl=cv2.solvePnPRansac(np.array([X[k] for k in n]),np.array([T[k][a] for k in n]),np.array([[F[0],0,c[0]],[0,F[0],c[1]],[0,0,1]]),np.array([F[1],F[2],0,0]),iterationsCount=20000,reprojectionError=10,flags=cv2.SOLVEPNP_SQPNP)
    print('foto',a+1,len(n),0 if inl is None else len(inl)); cam[a]=(rv.ravel(),tv.ravel());lim=12;tri();ba(12)
lim=8;tri();ba(25);lim=6;tri();ba(30)
np.savez('../sfm.npz',f=F,cam=np.array([np.r_[cam[a][0],cam[a][1]] for a in range(6)]),X=np.array([X[n] for n in sorted(X)]),uv=np.array([[T[n].get(a,[np.nan]*2) for a in range(6)] for n in sorted(X)]))
