"""Foto 1 da mesa de 220: entra com foco e distorção já calculados, pelos cantos e pelo veio comum com a foto 2 e a 6."""
import numpy as np,cv2
from scipy.optimize import least_squares
from plano2 import Cam
C=Cam('mj220');a=2+6*C.ids.index(1);w,c=C.P['c'][1];c=np.array(c,float);k=C.I[1].shape[1]/w;v=C.v.copy()
K=np.array([[C.f0,0,C.ctr[1][0]],[0,C.f0,C.ctr[1][1]],[0,0,1]]);_,rv,tv=cv2.solvePnP(np.c_[c[:,2:],np.zeros(4)],c[:,:2]*k,K,None,flags=cv2.SOLVEPNP_IPPE);v[a:a+3]=rv.ravel();v[a+3:a+6]=tv.ravel()/100
def r0(z): q=v.copy();q[a:a+6]=z;return ((C.proj(1,np.c_[c[:,2:],np.zeros(4)],q)-c[:,:2]*k)).ravel()
v[a:a+6]=least_squares(r0,v[a:a+6],x_scale='jac').x;C.v=v
e=1300/1150*5.;vis=np.array([[38,25],[48,533],[1300,548],[1268,55]])/e-[5,9]
px=C.proj(1,np.c_[vis,np.zeros(4)]);c=np.c_[px/k,[[0,0],[0,90],[220,90],[220,0]]]
v[a:a+6]=least_squares(r0,v[a:a+6],x_scale='jac').x;C.v=v;print('cantos',np.abs(r0(v[a:a+6])).max().round(1))
s=9.;m=5.;L,W=220.,90.;sf=cv2.SIFT_create(12000,contrastThreshold=.01)
def des(i):
    g=cv2.cvtColor(C.ret(i,C.grade(-m,L+m,-m,W+m,s)),cv2.COLOR_BGR2GRAY).astype('f4');b=cv2.GaussianBlur(g,(0,0),12);sd=np.sqrt(cv2.GaussianBlur((g-b)**2,(0,0),16))+2;return sf.detectAndCompute(np.clip(128+(g-b)/sd*42,0,255).astype(np.uint8),None)
D={j:des(j) for j in (2,3,6)}
for lim in (4.,2.5,1.8):
    ka,da=des(1);S=[]
    for j in D:
        kb,db=D[j];p=[];q=[]
        for l in cv2.BFMatcher().knnMatch(da,db,8):
            l=[e for e in l if np.hypot(*(np.array(ka[e.queryIdx].pt)-kb[e.trainIdx].pt))<lim*s]
            if l and l[0].distance<240 and (len(l)<2 or l[0].distance<.86*l[1].distance): p.append(ka[l[0].queryIdx].pt);q.append(kb[l[0].trainIdx].pt)
        p,q=np.array(p),np.array(q);h,mk=cv2.findHomography(p.astype('f4'),q.astype('f4'),cv2.USAC_MAGSAC,4,maxIters=20000,confidence=.9999);mk=mk.ravel()>0;print(lim,j,len(p),mk.sum())
        if mk.sum()>=16 and mk.mean()>.12: S.append((C.proj(1,np.c_[(p[mk]+.5)/s-m,np.zeros(mk.sum())]),np.c_[(q[mk]+.5)/s-m,np.zeros(mk.sum())]))
    if not S: print('sem par');break
    p=np.vstack([x[0] for x in S]);X=np.vstack([x[1] for x in S])
    def r1(z): q=C.v.copy();q[a:a+6]=z;return np.r_[(C.proj(1,X,q)-p).ravel(),r0(z)*.1]
    C.v[a:a+6]=least_squares(r1,C.v[a:a+6],loss='soft_l1',f_scale=3,x_scale='jac').x;print('erro px mediano',np.median(np.hypot(*(C.proj(1,X)-p).T)).round(1),'câmera',np.round(-C.cam(C.v,1)[0].T@C.cam(C.v,1)[1]))
np.savez('cam-mj220.npz',v=C.v,ids=C.ids,f0=C.f0);cv2.imwrite('c1.jpg',np.vstack([C.ret(i,C.grade(-5,L+5,-9,W+9,5.)) for i in (1,2)]))
