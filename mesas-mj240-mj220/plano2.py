"""Segunda passada: retifica com as câmeras já calculadas, casa o veio de novo (deslocamento pequeno) e prende as bordas retas."""
import numpy as np,cv2,sys,itertools
from scipy.optimize import least_squares
from plano import carrega
class Cam:
    def __init__(s,n):
        s.P,s.I=carrega(n);d=np.load(f'cam-{n}.npz');s.v=d['v'];s.ids=[int(i) for i in d['ids']];s.f0=float(d['f0']);s.ctr={i:np.array(s.I[i].shape[1::-1])/2 for i in s.ids}
    def cam(s,v,i): a=2+6*s.ids.index(i);return cv2.Rodrigues(v[a:a+3])[0],v[a+3:a+6]*100
    def proj(s,i,X,v=None):
        v=s.v if v is None else v;R,t=s.cam(v,i);Y=X@R.T+t;u=Y[...,:2]/Y[...,2:];r=(u**2).sum(-1);return s.f0*np.exp(v[0])*u*(1+v[1]*r)[...,None]+s.ctr[i]
    def volta(s,i,p,v=None):
        v=s.v if v is None else v;R,t=s.cam(v,i);u=(p-s.ctr[i])/(s.f0*np.exp(v[0]));w=u.copy()
        for _ in range(5): w=u/(1+v[1]*(w**2).sum(1))[:,None]
        d=np.c_[w,np.ones(len(w))]@R;o=-R.T@t;return o+d*(-o[2]/d[:,2])[:,None]
    def grade(s,x0,x1,y0,y1,e,z=0.):
        X,Y=np.meshgrid(np.arange(x0,x1,1/e)+.5/e,np.arange(y0,y1,1/e)+.5/e);return np.stack([X,Y,np.full_like(X,z)],-1)
    def ret(s,i,G,sup=1):
        p=s.proj(i,G).astype('f4');J=np.abs(np.gradient(p[...,0],axis=1));return cv2.remap(s.I[i],p[...,0]-.5,p[...,1]-.5,cv2.INTER_CUBIC,borderValue=(0,0,0))
if __name__=='__main__':
    n=sys.argv[1];C=Cam(n);L,W=C.P['L'],C.P['W'];s=9.;m=5.;x0,y0=-m,-m;sf=cv2.SIFT_create(12000,contrastThreshold=.010)
    for volta_ in range(3):
        lim=([9.,4.,2.] if n=='mj240' else [5.,2.5,1.5])[volta_];G=C.grade(-m,L+m,-m,W+m,s);D={};Rz={}
        for i in C.ids:
            R=C.ret(i,G);Rz[i]=R;g=cv2.cvtColor(R,cv2.COLOR_BGR2GRAY).astype('f4');b=cv2.GaussianBlur(g,(0,0),12);sd=np.sqrt(cv2.GaussianBlur((g-b)**2,(0,0),16))+2;g=np.clip(128+(g-b)/sd*42,0,255).astype(np.uint8);D[i]=sf.detectAndCompute(g,None)
        M={}
        for i,j in itertools.combinations(C.ids,2):
            ka,da=D[i];kb,db=D[j];r=cv2.BFMatcher().knnMatch(da,db,6);p=[];q=[]
            for l in r:   # vizinho melhor entre os que estão perto
                l=[a for a in l if np.hypot(*(np.array(ka[a.queryIdx].pt)-kb[a.trainIdx].pt))<lim*s]
                if l and l[0].distance<235 and (len(l)<2 or l[0].distance<.86*l[1].distance): p.append(ka[l[0].queryIdx].pt);q.append(kb[l[0].trainIdx].pt)
            if len(p)<15: continue
            p,q=np.array(p),np.array(q);h,mk=cv2.findHomography(p.astype('f4'),q.astype('f4'),cv2.USAC_MAGSAC,3.5,maxIters=20000,confidence=.9999);mk=mk.ravel()>0
            if mk.sum()<(12 if n=='mj240' else 16) or mk.mean()<(.18 if n=='mj240' else .25): continue
            f=lambda a,k:C.proj(k,np.c_[(a+.5)/s-m,np.zeros(len(a))]);M[i,j]=(f(p[mk],i),f(q[mk],j))
        B=[]   # bordas retas: maior degrau de luz a até 2,5 cm da borda prevista
        lados=[('x',0.),('x',L)]+([('y',0.),('y',W)] if n=='mj220' else [])
        for i in C.ids:
            R,t=C.cam(C.v,i);o=-R.T@t;g=cv2.GaussianBlur(cv2.cvtColor(Rz[i],cv2.COLOR_BGR2LAB).astype('f4'),(0,0),1.2)
            for e,val in lados:
                if e=='x' and ((val==0)!=(o[0]<L/2)): continue
                if e=='y' and not ((val==0 and o[1]<-10) or (val==W and o[1]>W+10)): continue
                k=int(([4.8,3,2] if n=='mj240' else [2.5]*3)[volta_]*s);c=int((val+m)*s);A=(g[:,c-k:c+k] if e=='x' else g[c-k:c+k].transpose(1,0,2));df=np.linalg.norm(A[:,3:]-A[:,:-3],axis=-1);N=A.shape[0];a0,a1=int((m+4)*s),int(N-(m+4)*s);pk=df.argmax(1)+1.5;t_=np.arange(N);pts=np.c_[t_,pk][a0:a1:4];pts=pts[df.max(1)[a0:a1:4]>(7 if n=='mj240' else 14)]
                if len(pts)<30: continue
                best=None;rg=np.random.default_rng(0)
                for _ in range(600):
                    a,b=pts[rg.choice(len(pts),2,False)]
                    if abs(a[0]-b[0])<40: continue
                    sl=(b[1]-a[1])/(b[0]-a[0]);d=np.abs(pts[:,1]-a[1]-sl*(pts[:,0]-a[0]))<1.6
                    if best is None or d.sum()>best.sum(): best=d
                u=pts[best];w=np.c_[(u[:,1]+.5+c-k)/s-m,(u[:,0]+.5)/s-m] if e=='x' else np.c_[(u[:,0]+.5)/s-m,(u[:,1]+.5+c-k)/s-m];B.append((i,e,val,C.proj(i,np.c_[w,np.zeros(len(w))])));print('borda',i,e,val,len(u),'de',len(pts),'desvio cm',round(float((w[:,0] if e=='x' else w[:,1]).mean()-val),2))
        def res(v):
            r=[v[0]*300,v[1]*200]
            for (i,j),(p,q) in M.items():
                pe=min(1,(200/len(p))**.5);r+=list(((C.proj(j,C.volta(i,p,v),v)-q)*pe).ravel());r+=list(((C.proj(i,C.volta(j,q,v),v)-p)*pe).ravel())
            for i,e,val,p in B: r+=list((C.volta(i,p,v)[:,0 if e=='x' else 1]-val)*10*min(1,(60/len(p))**.5)*1.)
            if n=='mj240':
                for i,(w,c) in C.P['c'].items():
                    c=np.array(c,float);k=C.I[i].shape[1]/w;r+=list(((C.proj(i,np.c_[c[:,2:],np.zeros(4)],v)-c[:,:2]*k)*(.12 if w==1500 else .02)).ravel())
            return np.array(r)
        r=least_squares(res,C.v,loss='soft_l1',f_scale=1.5,x_scale='jac',max_nfev=50);C.v=r.x;np.savez(f'cam-{n}.npz',v=C.v,ids=C.ids,f0=C.f0)
        print('PASSO',volta_,{k:(len(p),*np.round(np.percentile(np.hypot(*(C.proj(k[1],C.volta(k[0],p))-q).T),[50,90]),1).tolist()) for k,(p,q) in M.items()},'f',round(C.f0*np.exp(C.v[0])),'k1',round(C.v[1],3),flush=True)
    G=C.grade(-m,L+m,-m-4,W+m+4,6.)
    cv2.imwrite(f'pil-{n}.jpg',np.vstack([C.ret(i,G) for i in C.ids]))
