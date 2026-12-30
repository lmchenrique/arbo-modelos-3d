import numpy as np
from scipy.interpolate import UnivariateSpline,PchipInterpolator
W=np.load('../mundo.npz')['W'];cx,cz=.22,.52
M=(W[:,0]<.45)&(W[:,0]>-.06)&(W[:,2]>.2)&(W[:,2]<.8)&(W[:,1]>-.62)&(W[:,1]<.42)
P=W[M];th=np.degrees(np.arctan2(P[:,2]-cz,-(P[:,0]-cx)));r=np.hypot(P[:,0]-cx,P[:,2]-cz)
bt=np.arange(-50,141,5.);c=[];q=[]
for a in bt:
    k=abs(th-a)<4
    if k.sum()>7:c.append(a);q.append(np.median(r[k]))
c=np.array(c);q=np.array(q);sp=UnivariateSpline(c,q,s=len(c)*(.0012)**2,k=3)
e=r-sp(th);k=abs(e)<.03;print('n',k.sum(),'resíduo mm p50/p90',np.percentile(abs(e[k])*1000,[50,90]).round(1))
for y0 in np.arange(-.55,.35,.12):
    j=k&(abs(P[:,1]-y0)<.06);print(round(y0,2),j.sum(),[ (int(a),round(np.median(e[j&(abs(th-a)<12)])*1000,1)) for a in (0,25,50,75,100) if (j&(abs(th-a)<12)).sum()>4])
t=np.radians(np.linspace(c[0],c[-1],400));R=sp(np.degrees(t));x=cx-R*np.cos(t);z=cz+R*np.sin(t)
print([(round(a,3),round(b,3)) for a,b in zip(x[::25],z[::25])])
m=(z>.40)&(x<.25);xx=np.r_[np.full(40,x[m][0]),x[m]];zz=np.r_[np.linspace(0,z[m][0]-.004,40),z[m]]
zz=np.where(xx>.18,.77-(.77-zz)*np.clip((.25-xx)/.07,0,1),zz);xx=np.r_[xx,np.linspace(.26,2.702,60)];zz=np.r_[np.minimum(zz,.77),np.full(60,.77)]
s=np.r_[0,np.cumsum(np.hypot(np.diff(xx),np.diff(zz)))]
fx=PchipInterpolator(s,xx);fz=PchipInterpolator(s,zz);S=np.arange(0,s[-1],.001)
from scipy.ndimage import gaussian_filter1d as gf
gx=gf(fx(S),12,mode='nearest');gz=gf(fz(S),12,mode='nearest');gx[-40:]=fx(S[-40:]);gz[:40]=fz(S[:40]);gz=np.minimum(gz,.77)
np.savez('../perfil.npz',s=S,x=gx,z=gz);print('desenvolvido',S[-1])
