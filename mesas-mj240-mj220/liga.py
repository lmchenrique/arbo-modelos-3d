import numpy as np,cv2,itertools
from scipy.optimize import least_squares
from plano2 import Cam
C=Cam('mj240');L,W=C.P['L'],C.P['W'];N=np.load('nos.npy',allow_pickle=True).item();c0=C.v.copy()
# bordas retas x=0 (fotos 1-3) e x=L (4-6), amostradas com as câmeras atuais
B=[(i,(0. if i<4 else L),C.proj(i,np.c_[np.full(12,0. if i<4 else L),np.linspace(6,94,12),np.zeros(12)])) for i in C.ids]
K=sorted({n for i in N for n in N[i]});ini=np.array([np.mean([C.volta(i,N[i][n][None])[0,:2] for i in N if n in N[i]],0) for n in K])
def res(x):
    v=x[:len(c0)];P=x[len(c0):].reshape(-1,2)*100;r=[v[0]*300,v[1]*150]
    for i in N:
        for a,n in enumerate(K):
            if n in N[i]: r+=list(C.proj(i,np.r_[P[a],0][None],v)[0]-N[i][n])
    r=[r[0],r[1]]+[q*.6 for q in r[2:]]
    for i,val,p in B: r+=list((C.volta(i,p,v)[:,0]-val)*6)
    r+=[(np.mean([C.volta(i,C.proj(i,np.array([[60.,50,0]]),c0),v)[0,1] for i in C.ids])-50)*3]
    return np.array(r)
r=least_squares(res,np.r_[c0,ini.ravel()/100],loss='soft_l1',f_scale=3,x_scale='jac',max_nfev=200);C.v=r.x[:len(c0)];np.savez('cam-mj240.npz',v=C.v,ids=C.ids,f0=C.f0);P=r.x[len(c0):].reshape(-1,2)*100
for i in N: print(i,'erro cm',{n:np.round(np.hypot(*(C.volta(i,N[i][n][None])[0,:2]-P[K.index(n)])),1) for n in N[i]})
print('f',C.f0*np.exp(C.v[0]),C.v[1]);[print(i,'câmera',np.round(-C.cam(C.v,i)[0].T@C.cam(C.v,i)[1])) for i in C.ids]
cv2.imwrite('pil-mj240.jpg',np.vstack([C.ret(i,C.grade(-5,L+5,-9,W+9,6.)) for i in C.ids]))
