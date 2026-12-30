"""Atlas da E8310: tampo+face (desenvolvido), casca y-, casca y+, corte. Tudo projetado das seis fotos."""
import sys;sys.path.insert(0,'..')
from orto import *
from mult import mult
from concurrent.futures import ThreadPoolExecutor
from scipy.interpolate import PchipInterpolator as PI
from scipy.ndimage import gaussian_filter1d as gf
Q=np.load('../perfil.npz');K=np.load('../contorno.npz');LARG=int(sys.argv[1]) if len(sys.argv)>1 else 4096
ppm=LARG/3.40;p=1/ppm;S0=.011
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
blur=lambda a,sx,sy=None:cv2.GaussianBlur(a,(0,0),sigmaX=sx,sigmaY=sy or sx,borderType=cv2.BORDER_REFLECT)
def blurg(a,sx,sy):   # desfoque largo em escala reduzida
    k=max(1,int(min(sx,sy)/4));h,w=a.shape[:2];b=cv2.resize(a,(max(8,w//k),max(8,h//k)),interpolation=cv2.INTER_AREA);b=blur(b,sx/k,sy/k);return cv2.resize(b,(w,h),interpolation=cv2.INTER_CUBIC)
def fundir(G,N,vistas,mask,alvo,sig,forca,alinhar=True,pref={}):
    H,W=G.shape[:2];V=[];Wt=[]
    for i in vistas:
        C=-d['R'][i].T@d['t'][i];v=C-G;D=np.linalg.norm(v,axis=-1);co=((v/D[...,None])*N).sum(-1);m=pr(i,G)
        dentro=(m[...,0]>12)&(m[...,0]<3987)&(m[...,1]>12)&(m[...,1]<2239)
        V.append(cv2.remap(F[i],m[...,0],m[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE));Wt.append(np.where(dentro&(co>.08),co/D**2*pref.get(i,1),0).astype('f4'))
    if alinhar and len(vistas)>1:
        gr=np.stack(np.meshgrid(np.arange(W),np.arange(H)),-1).astype('f4');Fl=[np.zeros_like(gr) for _ in V]
        hp=[(lambda g:blur(g,.0012/p)-blur(g,.02/p))(np.log(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype('f4')+8))*mask for a in V]
        u8=lambda a:np.clip(a*260+128,0,255).astype('u1')
        for _ in range(2):
            A=[cv2.remap(h,gr+f_,None,cv2.INTER_LINEAR) for h,f_ in zip(hp,Fl)];w=np.stack([a**1.5 for a in Wt]);ref=(np.stack(A)*w).sum(0)/(w.sum(0)+1e-9)
            def fl(i):
                D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);D.setPatchSize(16);D.setFinestScale(2 if LARG<5000 else 3);q=D.calc(u8(ref),u8(A[i]),None);return blur(np.clip(q,-.012/p,.012/p),.03/p)
            for i,q in enumerate(ThreadPoolExecutor(3).map(fl,range(len(V)))): Fl[i]+=q
        V=[cv2.remap(v,gr+q,None,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE) for v,q in zip(V,Fl)]
    global CRU;ii=np.stack(Wt).argmax(0);CRU=np.take_along_axis(np.stack(V),ii[None,...,None],0)[0].astype('f4')
    out=[];sx,sy=sig[0]/p,sig[1]/p;cr=[]
    for v,w in zip(V,Wt):
        L=lin(v[...,::-1].astype('f4')/255).astype('f4');g=L.mean(-1);loc=blurg(g*mask,.03/p,.03/p)/(blurg(mask,.03/p,.03/p)+1e-4);claro=((g>.45*loc)&(w>0)).astype('f4')*mask
        base=blurg(L*claro[...,None],sx,sy)/(blurg(claro,sx,sy)[...,None]+1e-4);base=np.maximum(base,.004)
        md=np.median(base[(mask>0)&(w>0)],axis=0);alv=alvo*(base/md)**(1-forca)
        R=L*(alv/base);
        hb=np.log(g+.004);mb=(blur(hb,.004/p)-blur(hb,.03/p));z=(mask>0)&(w>0)&(claro>0);cr.append(mb[z].std());out.append(R)
    print('contraste por foto',dict(zip([i+1 for i in vistas],np.round(cr,3))))
    cmax=np.percentile(cr,70)
    for j in range(len(out)):
        g_=np.clip(cmax/cr[j],1,1.45);bl=np.maximum(blurg(out[j],.05/p,.05/p),.003);out[j]=bl*(np.maximum(out[j],.0008)/bl)**g_
    o=mult([np.log(np.maximum(a,.0008)) for a in out],[blur(w,.01/p)*(w>0) for w in Wt],n=6 if min(H,W)>150 else 4);return srgb(np.clip(np.exp(o),0,1))
def sangra(im,mask):
    m=(mask>0).astype('u1');_,ix=cv2.distanceTransformWithLabels(1-m,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.nonzero(m);t=np.zeros(ix.max()+1,int);t[ix[yy,xx]]=np.arange(len(yy));k=t[ix];return im[yy[k],xx[k]]
def reflete(R,ok):
    ok=ok.astype('u1');h_,w_=ok.shape;_,ixx=cv2.distanceTransformWithLabels(1-ok,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.nonzero(ok);t_=np.zeros(ixx.max()+1,int);t_[ixx[yy,xx]]=np.arange(len(yy));kk=t_[ixx];Y_,X_=np.indices(ok.shape)
    ry=2*yy[kk]-Y_;rx=2*xx[kk]-X_;dd=(ry>=0)&(ry<h_)&(rx>=0)&(rx<w_);ry=np.where(dd,ry,yy[kk]);rx=np.where(dd,rx,xx[kk]);bom=ok[ry,rx]>0;return R[np.where(bom,ry,yy[kk]),np.where(bom,rx,xx[kk])]
hexl=lambda *c:lin(np.array(c,'f4')/255)
# ---------- tampo
s=S0+(np.arange(LARG)+.5)*p-.004;s=np.clip(s,0,Q['s'][-1]);H=int(1.2*ppm);yv=-.80+(np.arange(H)+.5)*p
fx=lambda u:np.interp(u,Q['s'],Q['x']);fz=lambda u:np.interp(u,Q['s'],Q['z']);e0=np.interp(s,K['s'],K['E'][0]);e1=np.interp(s,K['s'],K['E'][1])
x,z=fx(s),fz(s);t=np.stack([fx(s+.004)-fx(s-.004),fz(s+.004)-fz(s-.004)],-1);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9
G=np.stack([np.tile(x,(H,1)),np.tile(yv[:,None],(1,LARG)),np.tile(z,(H,1))],-1);N=np.stack([-t[:,1],0*x,t[:,0]],-1)[None]
sf=S0+(np.arange(LARG)+.5)*p-.004;mask=((yv[:,None]>e0+.002)&(yv[:,None]<e1-.002)&(sf>S0+.002)&(sf<3.352)).astype('f4')
w=np.clip((s-.50)/.42,0,1);w=w*w*(3-2*w);al=(hexl(157,98,52)*(1-w[:,None])+hexl(193,136,77)*w[:,None])[None].astype('f4')
import os
if os.path.exists(f'../t-{LARG}.npy') and '--rapido' in sys.argv: T=np.load(f'../t-{LARG}.npy')
else: print('tampo');T=sangra(fundir(G,N,range(6),mask,al,(.13,.30),.93),mask);np.save(f'../t-{LARG}.npy',T.astype('f4'))
# ---------- cascas: superfície regrada da borda de cima à de baixo
def pts_baixo(lado):
    B=K['Ba'] if lado==0 else K['Bb'];L=K['La'] if lado==0 else K['Lb'];L=L[np.argsort(L[:,1])];zz=np.linspace(0,.69,60);yl=gf(np.interp(zz,L[:,1],L[:,0]),4)
    c=B[0,1];yl=yl+(c-yl[-1])*np.linspace(0,1,60)**3;P1=np.stack([.205+.102*zz/.70,yl,zz],-1);xx=np.linspace(B[0,0]+.004,2.70,200);P2=np.stack([xx,PI(B[:,0],B[:,1])(xx),0*xx+.70],-1);return P1,P2
def casca(lado):
    P1,P2=pts_baixo(lado);e=lambda u:np.interp(u,K['s'],K['E'][lado])
    # correspondência: piso->canto por comprimento, depois x igual a partir de x=0,62
    sc=np.interp(.62,Q['x'][600:],Q['s'][600:]);q=np.r_[P1,P2];a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    u=np.linspace(S0,3.352,1400);ix=np.argmin(abs(q[60:,0]-.62))+60;alvo=np.where(u<sc,(u-S0)/(sc-S0)*a[ix],0);xa=fx(u);alvo=np.where(u>=sc,np.interp(xa,q[60:,0],a[60:]),alvo);alvo=gf(alvo,18,mode='nearest');alvo[0]=0;alvo[-1]=a[-1]
    Bx=np.stack([np.interp(alvo,a,q[:,k]) for k in range(3)],-1);E=np.stack([fx(u),e(u),fz(u)],-1);return u,E,Bx
np.savez('../cascas.npz',**{f'{n}{l}':v for l in (0,1) for n,v in zip('uEB',casca(l))})
HC=int(230/4096*LARG);C=[]
for l,vs in ((0,(1,2,0)),(1,(4,5))):
    u,E,B=casca(l);us=np.clip(sf,S0,3.352);E=np.stack([np.interp(us,u,E[:,k]) for k in range(3)],-1);B=np.stack([np.interp(us,u,B[:,k]) for k in range(3)],-1)
    v=((np.arange(HC)+.5)/HC)[:,None,None];ab=.012*4*v*(1-v);G=E[None]*(1-v)+B[None]*v
    du=np.gradient(G,axis=1);dv=np.gradient(G,axis=0);N=np.cross(du,dv);N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9
    if (N[...,1].mean()>0)!=(l==1): N=-N
    G=G+N*ab;mk=np.ones((HC,LARG),'f4');mk[:,(sf<S0+.004)|(sf>3.348)]=0;mk[:max(2,HC//50)]=0;mk[-max(3,HC//25):]=0
    print('casca',l);R=fundir(G,N,vs,mk,hexl(118,78,47)[None,None].astype('f4'),(.25,.25),.72,alinhar=False,pref={0:.15})
    b=blurg(CRU,.004/p,.004/p);cinza=((b[...,2]-b[...,0])<.50*b[...,2])&(b.max(-1)>20);cinza|=(b.max(-1)<22)&(np.arange(HC)[:,None]>.88*HC);cinza=cv2.morphologyEx(cinza.astype('u1'),cv2.MORPH_OPEN,np.ones((5,5),'u1'));n_,lb,st,_=cv2.connectedComponentsWithStats(cinza)
    ruim=np.zeros_like(cinza)
    for q_ in range(1,n_):
        x0_,y0_,w_,h_,a_=st[q_]
        if a_>(.02/p)**2 and (y0_+h_>HC*.90 or x0_<.02/p): ruim[lb==q_]=1
    ruim=cv2.dilate(ruim,np.ones((int(.012/p)|1,)*2,'u1'));print('  piso visto como casca:',round(ruim.mean()*100,1),'%')
    C.append(reflete(R,(1-ruim)*(mk>0)))
# ---------- corte
HE=int(100/4096*LARG);WE=int(.80*ppm);yy=-.58+(np.arange(WE)+.5)*p;zz=.772-(np.arange(HE)+.5)*p
G=np.stack([0*np.tile(yy,(HE,1))+2.702,np.tile(yy,(HE,1)),np.tile(zz[:,None],(1,WE))],-1);v=(.77-zz)/.07
ea=K['E'][0][-6]*(1-v)+K['Ba'][-1,1]*v;eb=K['E'][1][-6]*(1-v)+K['Bb'][-1,1]*v;mk=((yy[None]>ea[:,None]+.004)&(yy[None]<eb[:,None]-.004)&(zz[:,None]<.766)&(zz[:,None]>.707+.016*np.clip((yy[None]+.55)/.75,0,1))).astype('f4')
print('corte');X=fundir(G,np.array([1.,0,0])[None,None],(0,1,5),mk,hexl(150,95,54)[None,None].astype('f4'),(.2,.2),.8,alinhar=False);lx=lin(X.clip(0,1)).mean(-1,keepdims=True);hz=hexl(150,92,50);X=srgb((.25*lin(X.clip(0,1))+.75*lx*hz/hz.mean()).clip(0,1));mk=cv2.erode(mk,np.ones((int(.008/p)|1,)*2,'u1'));X=reflete(X.clip(0,1),mk>0)
A=np.zeros((LARG//2,LARG,3),'f4');gp=int(8/4096*LARG);r=0;reg={}
for n,im in (('tampo',T),('casca0',C[0]),('casca1',C[1]),('corte',X)):
    A[r:r+im.shape[0],:im.shape[1]]=im;
    if im.shape[1]<LARG: A[r:r+im.shape[0],im.shape[1]:]=im[:,-1:]
    reg[n]=[r/(LARG//2),im.shape[0]/(LARG//2)];A[r+im.shape[0]:r+im.shape[0]+gp]=im[-1:].mean(1,keepdims=True) if im.shape[1]<LARG else im[-1:];r+=im.shape[0]+gp
print(r,'de',LARG//2,reg);import json;json.dump(dict(reg=reg,p=p,S0=S0,larg=LARG),open('../atlas.json','w'))
cv2.imwrite(f'../cor-{LARG}.png',(A[...,::-1]*255).round().clip(0,255).astype('u1'));cv2.imwrite('casc.jpg',cv2.resize((A[r-int(620*LARG/4096):,:,::-1]*255).clip(0,255).astype('u1'),None,fx=2000/LARG,fy=2000/LARG,interpolation=cv2.INTER_AREA));cv2.imwrite('atl.jpg',cv2.resize((A[...,::-1]*255).clip(0,255).astype('u1'),(2000,1000),interpolation=cv2.INTER_AREA))

# ---------- relevo, rugosidade e oclusão
lum=A.mean(-1).astype('f4');lg=np.log(lum+.02);r1=[int(v[0]*LARG/2) for v in reg.values()]
fino=blur(lg,.0008/p)-blur(lg,.006/p);loc=blurg(lum,.03/p,.03/p);esc_=np.clip((.62*loc-lum)/(.35*loc+1e-3),0,1);esc_=blur(esc_,.0008/p);hh=np.where(np.arange(LARG//2)[:,None]<r1[1],.10*fino-2.6*blur(esc_,.0015/p),np.where(np.arange(LARG//2)[:,None]<r1[3],1.5*(blur(lg,.001/p)-blur(lg,.012/p))-1.0*esc_,.08*fino-1.0*esc_)).astype('f4')
gx=cv2.Sobel(hh,cv2.CV_32F,1,0,ksize=3)/8/(p*1000);gy=cv2.Sobel(hh,cv2.CV_32F,0,1,ksize=3)/8/(p*1000);n=np.stack([-gx,gy,np.ones_like(gx)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
cv2.imwrite(f'../normal-{LARG}.png',((n[...,::-1]*.5+.5)*255).round().astype('u1'))
rg=np.where(np.arange(LARG//2)[:,None]<r1[1],.43-.25*np.clip(fino,-.3,.3)+.45*esc_,np.where(np.arange(LARG//2)[:,None]<r1[3],.80,.50));ao=1-.45*blur(esc_,.002/p)
cv2.imwrite(f'../orm-{LARG}.png',np.stack([0*rg,rg.clip(0,1)*255,ao*255],-1).astype('u1'));np.save(f'../buraco-{LARG}.npy',cv2.resize(esc_,(2048,1024),interpolation=cv2.INTER_AREA))
