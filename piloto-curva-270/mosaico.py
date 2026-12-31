import sys;sys.path.insert(0,'..')
from orto import *
from concurrent.futures import ThreadPoolExecutor
q=np.load('../perfil.npz');p=float(sys.argv[1]) if len(sys.argv)>1 else .001
s=np.arange(0,q['s'][-1],p);yv=np.arange(-.86,.50,p);x=np.interp(s,q['s'],q['x']);z=np.interp(s,q['s'],q['z'])
G=np.stack([np.tile(x,(len(yv),1)),np.tile(yv[:,None],(1,len(s))),np.tile(z,(len(yv),1))],-1)
dx=np.gradient(x,s);dz=np.gradient(z,s);N=np.stack([-dz,0*dx,dx],-1)[None]
V=[];Wt=[]
for i in range(6):
    C=-d['R'][i].T@d['t'][i];v=C-G;D=np.linalg.norm(v,axis=-1);co=((v/D[...,None])*N).sum(-1)
    m=pr(i,G);dentro=(m[...,0]>12)&(m[...,0]<3987)&(m[...,1]>12)&(m[...,1]<2239)
    V.append(cv2.remap(F[i],m[...,0],m[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE));Wt.append((np.where(dentro&(co>.12),(co/D**2),0)).astype('f4'))
hp=lambda a:(lambda g:cv2.GaussianBlur(g,(0,0),.0012/p)-cv2.GaussianBlur(g,(0,0),.02/p))(np.log(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype('f4')+8))
def mult(imgs,ws,n=6):
    ws=np.stack(ws);A=0;res=None
    L=[];
    for im in imgs:
        g=[im.astype('f4')]
        for _ in range(n): g.append(cv2.pyrDown(g[-1]))
        L.append([g[k]-cv2.pyrUp(g[k+1],dstsize=g[k].shape[1::-1]) for k in range(n)]+[g[n]])
    b=ws.argmax(0);gw=[]
    for i in range(len(imgs)):
        g=[((b==i)&(ws[i]>0)).astype('f4')]
        for _ in range(n): g.append(cv2.pyrDown(g[-1]))
        gw.append(g)
    out=None
    for k in range(n,-1,-1):
        t=sum(gw[i][k] for i in range(len(imgs)))+1e-6
        lv=sum(L[i][k]*(gw[i][k]/t)[...,None] for i in range(len(imgs)))
        out=lv if out is None else cv2.pyrUp(out,dstsize=lv.shape[1::-1])+lv
    return out
if __name__=='__main__':
    # alinhamento fino: cada foto contra a média das demais
    grade=np.stack(np.meshgrid(np.arange(len(s)),np.arange(len(yv))),-1).astype('f4');Fl=[np.zeros_like(grade) for _ in V]
    H=[hp(a) for a in V]
    for volta in range(2):
        A=[cv2.remap(H[i],grade+Fl[i],None,cv2.INTER_LINEAR) for i in range(6)]
        w=np.stack([np.where(a>0,a**1.5,0) for a in Wt]);ref=(np.stack(A)*w).sum(0)/(w.sum(0)+1e-9)
        u8=lambda a:(np.clip(a*260+128,0,255)).astype('u1')
        def fl(i):
            D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);D.setPatchSize(16);D.setFinestScale(2)
            f=D.calc(u8(ref),u8(A[i]),None);f=cv2.GaussianBlur(np.clip(f,-.012/p,.012/p),(0,0),.03/p);return f
        for i,f in enumerate(ThreadPoolExecutor(3).map(fl,range(6))): Fl[i]+=f;print(i+1,'desvio mm p50/p95',(np.percentile(np.linalg.norm(Fl[i],axis=-1)[Wt[i]>0],[50,95])*p*1000).round(1),end=' | ')
        print()
    V=[cv2.remap(V[i],grade+Fl[i],None,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE) for i in range(6)]
    np.savez('../mos.npz',V=np.stack(V),W=np.stack(Wt).astype('f2'),s=s,y=yv)
    o=mult(V,[cv2.GaussianBlur(a,(0,0),.01/p)*(a>0) for a in Wt]).clip(0,255).astype('u1');cv2.imwrite('mos.png',o);cv2.imwrite('mos.jpg',cv2.resize(o,None,fx=2000/o.shape[1],fy=2000/o.shape[1],interpolation=cv2.INTER_AREA))
