import sys;sys.path.insert(0,'..')
import numpy as np,cv2
from scipy.interpolate import PchipInterpolator as PI
from scipy.ndimage import gaussian_filter1d as gf
from scipy.optimize import least_squares
k=.0016835;m=np.load('../mos.npz');s=m['s'];y=m['y'];o=cv2.imread('mos.png')
A=[(0,66),(60,42),(130,15),(180,3),(230,0),(300,6),(360,14),(430,22),(480,36),(520,48),(560,62),(620,75),(680,72),(740,85),(790,95),(830,102),(900,112),(960,120),(1020,124),(1100,128),(1170,133),(1250,140),(1320,150),(1400,157),(1480,163),(1560,163),(1640,165),(1720,168),(1800,170),(1900,172),(2000,173)]
B=[(0,676),(60,687),(130,688),(200,686),(300,684),(400,680),(440,668),(480,655),(520,652),(600,647),(700,640),(800,630),(900,622),(1000,615),(1100,610),(1200,605),(1300,595),(1400,588),(1500,580),(1600,570),(1700,563),(1800,558),(1900,555),(2000,557)]
A=[(a/1.6835,(b*.001-.08)/k) for a,b in [(0,190),(20,188),(45,184),(100,156),(150,143),(200,131),(260,109),(320,94),(400,88),(480,86),(520,98),(620,112),(740,122),(800,134)]]+[q for q in A if q[0]>=520]
B=[(a/1.6835,(b*.001-.08)/k) for a,b in [(0,1212),(20,1219),(60,1232),(120,1235),(200,1235),(300,1238),(400,1240),(500,1239),(600,1236),(660,1228),(710,1215),(760,1201),(830,1184)]]+[q for q in B if q[0]>=600]
lab=cv2.GaussianBlur(cv2.cvtColor(o,cv2.COLOR_BGR2LAB).astype('f4'),(0,0),2.5);E=[]
for P,lado in ((A,-1),(B,1)):
    P=np.array(P)*k;y0=PI(P[:,0],P[:,1]-.78)(s);R=14;of=np.arange(-R,R+1)
    rows=((y0[None]+of[:,None]*.001-y[0])/.001).astype('f4');cols=np.tile(np.arange(len(s),dtype='f4'),(len(of),1))
    d=6;a=cv2.remap(lab,cols,rows-lado*d,1,borderMode=cv2.BORDER_REPLICATE);b=cv2.remap(lab,cols,rows+lado*d,1,borderMode=cv2.BORDER_REPLICATE)
    g=(a[...,0]-b[...,0])+.6*(a[...,2]-b[...,2]);g=cv2.GaussianBlur(np.maximum(g,0),(0,0),sigmaX=3,sigmaY=.8);c=-g/ (g.max(0)+15)+np.where(s<.72,.03,.0012)[None]*of[:,None]**2
    D=c.copy();T=np.zeros(c.shape,int)
    for j in range(1,len(s)):
        z=np.stack([np.r_[np.inf,D[:-1,j-1]]+.12,D[:,j-1],np.r_[D[1:,j-1],np.inf]+.12]);q=z.argmin(0);D[:,j]+=z.min(0);T[:,j]=q-1
    i=D[:,-1].argmin();w=[i]
    for j in range(len(s)-1,0,-1): i=i+T[i,j];w.append(i)
    E.append(gf(y0+of[np.array(w[::-1])]*.001,3))
E=np.array(E);print('largura máx face',(E[1]-E[0]).max().round(3),'piso',(E[1]-E[0])[3].round(3),'mín',(E[1]-E[0]).min().round(3),'fim',(E[1]-E[0])[-5].round(3))
# bordas de baixo
Ba=np.array([(.302,-.738),(.5,-.732),(.7,-.674),(.9,-.626),(1.1,-.615),(1.3,-.607),(1.5,-.603),(1.7,-.586),(1.9,-.576),(2.1,-.567),(2.3,-.568),(2.5,-.569),(2.7,-.562)])
Bb=np.array([(.310,.336),(.5,.337),(.7,.329),(.9,.319),(1.1,.303),(1.3,.284),(1.5,.268),(1.7,.260),(1.9,.249),(2.1,.239),(2.3,.229),(2.5,.215),(2.7,.209)])
from orto import d,f
def pr(i,P):
    Y=P@d['R'][i].T+d['t'][i];u=Y[...,:2]/Y[...,2:];r=(u**2).sum(-1,keepdims=True);return f[0]*u*(1+f[1]*r+f[2]*r*r)+np.array([2000.,1126.])
xi=lambda z:.205+.102*z/.70
def perna(i,uu,y0): return np.array([least_squares(lambda q:pr(i,np.array([[xi(q[1]),q[0],q[1]]]))[0]-np.array(u),[y0,.3]).x for u in uu])
La=perna(2,[(a*4000/1300,b*4000/1300) for a,b in [(672,362),(667,400),(663,440),(658,490),(655,530),(655,570),(648,600),(630,625),(597,660)]],-.7)
Lb=perna(4,[(1500+a,900+b) for a,b in [(178,145),(185,360),(212,560),(225,760),(240,950),(270,1100)]],.35)
print('perna y-',La.round(3).tolist());print('perna y+',Lb.round(3).tolist())
np.savez('../contorno.npz',s=s,E=E,Ba=Ba,Bb=Bb,La=La,Lb=Lb)
v=o.copy()
for e in E: cv2.polylines(v,[np.stack([np.arange(len(s)),(e-y[0])/.001],-1).astype(int)],False,(255,0,255),2)
cv2.imwrite('ctn.jpg',np.vstack([v[:330,:1690],v[1000:1360,:1690]]))
