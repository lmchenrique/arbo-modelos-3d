"""Liga os dois grupos de fotos da mesa de 240 pelos nós da madeira (centros escuros) e reajusta as câmeras."""
import numpy as np,cv2,itertools
from scipy.optimize import least_squares
from plano2 import Cam
C=Cam('mj240');L,W=C.P['L'],C.P['W'];s=9.;k=644/1440*6;m=5.
A=[(30,151),(123,91),(149,104),(192,101),(310,103),(481,81),(484,104),(555,83),(634,87),(577,245)]
B=[(40,157),(125,100),(151,112),(188,109),(298,109),(456,88),(459,110),(527,91),(598,95),(549,243)]
def cm(p): return np.array([p[0]/k-m,p[1]/k-m-4])
G=C.grade(-m-4,L+m+4,-m-4,W+m+4,s);N={}
for i in C.ids:
    R=cv2.GaussianBlur(cv2.cvtColor(C.ret(i,G),cv2.COLOR_BGR2GRAY).astype('f4'),(0,0),1.6);N[i]={}
    for n,p in enumerate(A if i<4 else B):
        x,y=cm(p);u,v=(x+m+4)*s,(y+m+4)*s;r=int(3.6*s);a,b=int(max(u-r,0)),int(max(v-r,0));Q=R[b:int(v+r),a:int(u+r)]
        if min(Q.shape)<20: continue
        md=np.median(Q);q=np.unravel_index(Q.argmin(),Q.shape)
        if md-Q.min()<28: continue
        yy,xx=np.mgrid[:Q.shape[0],:Q.shape[1]];w=np.clip(md-Q-.45*(md-Q.min()),0,None)*(np.hypot(yy-q[0],xx-q[1])<1.1*s);c=np.array([(w*xx).sum(),(w*yy).sum()])/w.sum();N[i][n]=C.proj(i,np.array([[(a+c[0]+.5)/s-m-4,(b+c[1]+.5)/s-m-4,0]]))[0]
    print(i,{n:np.round(C.volta(i,p[None])[0,:2],1).tolist() for n,p in N[i].items()})
np.save('nos.npy',N,allow_pickle=True)
