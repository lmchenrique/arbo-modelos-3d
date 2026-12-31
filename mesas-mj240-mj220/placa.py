"""Texturas de um tampo plano a partir das fotos: face, bordas e cortes, em medida real. Uso: placa.py mj240|mj220 LARGURA"""
import sys,json;sys.path.insert(0,'..')
import numpy as np,cv2
from plano2 import Cam
from mult import mult
from concurrent.futures import ThreadPoolExecutor
from scipy.interpolate import PchipInterpolator as PI
from scipy.ndimage import gaussian_filter1d as gf
cv2.setNumThreads(6)
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).astype('f4');srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055).astype('f4')
hexl=lambda *c:lin(np.array(c,'f4')/255)
blur=lambda a,sx,sy=None:cv2.GaussianBlur(a,(0,0),sigmaX=sx,sigmaY=sy or sx,borderType=cv2.BORDER_REFLECT)
def blurg(a,sx,sy=None):
    sy=sy or sx;k=max(1,int(min(sx,sy)/4));h,w=a.shape[:2];b=cv2.resize(a,(max(8,w//k),max(8,h//k)),interpolation=cv2.INTER_AREA);b=blur(b,sx/k,sy/k);return cv2.resize(b,(w,h),interpolation=cv2.INTER_CUBIC)
def sangra(im,mask):
    m=(mask>0).astype('u1');_,ix=cv2.distanceTransformWithLabels(1-m,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.nonzero(m);t=np.zeros(ix.max()+1,int);t[ix[yy,xx]]=np.arange(len(yy));k=t[ix];return im[yy[k],xx[k]]
def ajusta(im,mask,v,a,b):
    # borda reta: a faixa visível nas fotos cobre a espessura toda (escala até 1,34), sem repetir pixel. v = cm por coluna, a..b = extensão real
    r=np.nonzero(mask.any(1))[0];c=np.nonzero(mask.any(0))[0];H=len(mask);y=r[0]+(np.arange(H)+.5)/H*(r[-1]-r[0]);x=np.interp(v,[a,b],[c[0],c[-1]]);xx,yy=np.meshgrid(x.astype('f4'),y.astype('f4'));return cv2.remap(im.astype('f4'),xx,yy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1)
def sem_veu(R,mask,p):
    # reflexo claro no corte = luz branca somada; sai pela sobra de azul em relação à cor da madeira
    l=lin(R);r,b=l[...,0],l[...,2];q=float(np.median((b/(r+1e-4))[mask>0]));v=np.clip((b-q*1.04*r)/(1-q),0,None)*mask;v=blurg(v.astype('f4'),.22*p);print('   véu máximo',round(float(v.max()),3));return srgb(np.clip(l-v[...,None]*1.15,.002,1))
# contorno da prancha com casca (cm nas fotos): E = fim da madeira lisa, F = fim da borda
_c=lambda x,y,b:PI(np.array(x,float),b+np.array(y,float)/10)
CONT=dict(F0=_c([-3,10,20,40,60,74,85,100,110,115,130,145,155,163,170,180,187,193,200,210,217,222,233],[118,115,114,112,110,110,108,102,98,97,95,84,85,89,88,75,68,66,68,69,72,76,81],-9),
 E0=_c([-3,14,33,45,57,70,80,100,115,125,140,150,159,170,180,190,200,212,222,233],[147,144,143,136,131,121,121,117,118,112,104,96,99,91,86,86,89,91,89,88],-9),
 E1=_c([-3,8,30,60,100,115,125,138,150,165,185,200,215,233],[118,113,109,107,107,109,113,117,119,124,125,129,132,134],84),
 F1=_c([-3,8,30,55,70,85,92,100,115,125,135,141,150,160,180,190,207,233],[137,133,132,131,128,124,125,127,127.5,133,130,128,138,140,135,145,153,156],84))
# até onde a casca aparece em cada foto, em cm para fora da borda (lido nas faixas ampliadas)
VIS=[PI([-3,0,15,19,35,52,60,66,75,90,115,127,140,154,165,175,181,190,200,210,220,230,233],[2.1,2.1,2.1,2.4,2.75,3.3,3.5,3.4,3.9,3.9,3.0,3.0,2.6,3.0,2.4,2.0,2.2,2.6,2.5,2.6,2.9,3.4,3.4]),PI([-3,0,10,20,42,47,69,81,100,110,118],[2.4,2.4,2.25,2.1,2.0,1.9,1.5,1.9,2.0,1.8,1.6])]
def mult2(imgs,ws,n=8,macio=2):
    # níveis finos: uma foto por ponto; níveis largos: passagem gradual (o brilho do veio muda com o ângulo da foto)
    ws=np.stack(ws);b=ws.argmax(0);w2=ws**2.2;w2=w2/(w2.sum(0)+1e-30);n=min(n,int(np.log2(min(b.shape)))-2);out=None;P=[]
    for i,im in enumerate(imgs):
        g=[im.astype('f4')];h=[((b==i)&(ws[i]>0)).astype('f4')];q=[(w2[i]*(ws[i]>0)).astype('f4')]
        for _ in range(n): g.append(cv2.pyrDown(g[-1]));h.append(cv2.pyrDown(h[-1]));q.append(cv2.pyrDown(q[-1]))
        P.append(([g[k]-cv2.pyrUp(g[k+1],dstsize=g[k].shape[1::-1]) for k in range(n)]+[g[n]],h,q))
    for k in range(n,-1,-1):
        f=np.clip((k-macio+1)/2,0,1);m=[p[1][k]*(1-f)+p[2][k]*f for p in P];t=sum(m)+1e-6;lv=sum(p[0][k]*(a/t)[...,None] for p,a in zip(P,m));out=lv if out is None else cv2.pyrUp(out,dstsize=lv.shape[1::-1])+lv
    return out
CFG={'mj240':dict(L=230.,W=100.,T=6.5,topo=(1,2,3,4,5,6),alvo=(190,131,88),lat=((0,(1,5)),(1,(2,))),alvolat=(112,84,62),fim=((0.,(3,1,2)),(230.,(4,5,6))),alvofim=(150,92,56)),
     'mj220':dict(L=220.,W=90.,T=6.,topo=(2,3,1,4,5,6),alvo=(202,143,90),lat=((0,(3,6)),(1,(1,4))),alvolat=(196,130,72),fim=((0.,(2,3,1)),(220.,(6,4))),alvofim=(168,102,56))}
class Placa:
    def __init__(s,n,larg):
        s.n=n;s.k=CFG[n];s.C=Cam(n);s.larg=larg;s.pc=larg/256.;s.casca=n=='mj240';s.L,s.W,s.T=s.k['L'],s.k['W'],s.k['T']
    def funde(s,G,N,vs,mask,alvo,tend=.85,alinha=True,sat=1.,pluma=0):
        C=s.C;p=s.pc;V=[];Wt=[]
        for i in vs:
            R,t=C.cam(C.v,i);o=-R.T@t;v=o-G;D=np.linalg.norm(v,axis=-1);co=((v/D[...,None])*N).sum(-1);m=C.proj(i,G).astype('f4');h,w=C.I[i].shape[:2];ok=(m[...,0]>8)&(m[...,0]<w-9)&(m[...,1]>8)&(m[...,1]<h-9)
            V.append(cv2.remap(C.I[i],m[...,0]-.5,m[...,1]-.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE));q=1. if not pluma else np.clip(np.minimum(np.minimum(m[...,0]-8,w-9-m[...,0]),np.minimum(m[...,1]-8,h-9-m[...,1]))/(pluma*w),1e-3,1)
            Wt.append(np.where(ok&(co>.06),np.clip(co,0,1)**1.3/D**2*q,0).astype('f4'))
        if alinha and len(V)>1:
            H,Wd=G.shape[:2];gr=np.stack(np.meshgrid(np.arange(Wd),np.arange(H)),-1).astype('f4');Fl=[np.zeros_like(gr) for _ in V]
            def hp(a): g=np.log(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype('f4')+8);return (blur(g,.10*p)-blurg(g,2.*p))*mask
            hs=[hp(a) for a in V];u8=lambda a:np.clip(a*330+128,0,255).astype('u1')
            for _ in range(3):
                A=[cv2.remap(h,gr+f_,None,cv2.INTER_LINEAR) for h,f_ in zip(hs,Fl)];w=np.stack([a**1.5 for a in Wt]);ref=(np.stack(A)*w).sum(0)/(w.sum(0)+1e-12)
                def fl(i):
                    D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);D.setPatchSize(16);D.setFinestScale(2 if s.larg<5000 else 3);q=D.calc(u8(ref),u8(A[i]),None);return blurg(np.clip(q,-1.2*p,1.2*p),2.5*p)
                for i,q in enumerate(ThreadPoolExecutor(3).map(fl,range(len(V)))): Fl[i]=blurg(np.clip(Fl[i]+q,-.8*p,.8*p),4*p)
            print('   ajuste fino cm (p95 por foto)',[round(float(np.percentile(np.linalg.norm(f[mask>0],axis=-1),95)/p),2) for f in Fl])
            V=[cv2.remap(v,gr+q,None,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE) for v,q in zip(V,Fl)]
        # luz: cada foto = madeira × variação suave (quadrática); a madeira é o que as fotos têm em comum
        Ln=[lin(v[...,::-1].astype('f4')/255) for v in V];k=max(1,int(p*1.2));red=lambda a:cv2.resize(a,(max(12,a.shape[1]//k),max(4,a.shape[0]//k)),interpolation=cv2.INTER_AREA)
        lo=[np.log(np.maximum(red(l),.002)) for l in Ln];m0=red(mask.astype('f4'))>.9;ws=[red(w)*m0 for w in Wt];h,w=m0.shape;yy,xx=np.mgrid[:h,:w];x_,y_=xx/w*2-1,yy/max(h-1,1)*2-1
        B=np.stack([np.ones_like(x_),x_,y_,x_*x_,x_*y_,y_*y_],-1) if h>14 else np.stack([np.ones_like(x_),x_,x_*x_],-1);P=[np.zeros((B.shape[-1],3)) for _ in V]
        for _ in range(12):
            W=sum(ws)+1e-12;Mm=sum(w_[...,None]*(l-B@c) for w_,l,c in zip(ws,lo,P))/W[...,None]
            for i in range(len(V)):
                z=(ws[i]>0)&(W>1e-11);sw=np.sqrt(ws[i][z]/ws[i].max())[:,None];P[i]=np.linalg.lstsq(B[z]*sw,(lo[i]-Mm)[z]*sw,rcond=None)[0]
        z=m0&(sum(ws)>0);bt=B[z][:,:3] if h>14 else B[z];tr=np.linalg.lstsq(bt,Mm[z],rcond=None)[0];med=np.median(Mm[z]-(bt@tr)*tend,0);print('   mediana original sRGB',(srgb(np.exp(np.median(lo[0][ws[0]>0],0)))*255).round().astype(int))
        H,Wd=mask.shape;yy,xx=np.mgrid[:H,:Wd].astype('f4');X_,Y_=xx/Wd*2-1,yy/max(H-1,1)*2-1;Bg=[np.ones_like(X_),X_,Y_,X_*X_,X_*Y_,Y_*Y_] if h>14 else [np.ones_like(X_),X_,X_*X_]
        out=[]
        for i in range(len(V)):
            c=P[i].copy();c[:len(tr)]+=tr*tend;g=sum(b[...,None]*c[j].astype('f4') for j,b in enumerate(Bg));out.append(np.log(np.maximum(Ln[i],.0006))-g-med.astype('f4')+np.log(alvo))
        # foto mais distante perde contraste fino: iguala à mais nítida, com limite
        hb=[ (lambda a:(blur(a,.05*p)-blur(a,.8*p)))(o_.mean(-1)) for o_ in out];cont=[np.sqrt(blurg((b*b)*mask,6*p)/(blurg(mask.astype('f4'),6*p)+1e-3)) for b in hb];mx=np.max(np.stack([np.where(w>0,c,0) for c,w in zip(cont,Wt)]),0)
        for i in range(len(V)):
            if min(H,Wd)<60*p: break
            ga=np.clip(mx/(cont[i]+1e-4),1,1.5)[...,None];bs=np.stack([blurg(out[i][...,c],2.5*p) for c in range(3)],-1);out[i]=bs+(out[i]-bs)*ga
        o=mult2(out,[blur(w,.6*p)*(w>0) for w in Wt],macio=-1 if pluma and Wd>150*p else 2 if s.larg<5000 else 3);o=np.exp(o)
        if sat!=1: y=o.mean(-1,keepdims=True);o=np.maximum(y+(o-y)*sat,0)
        return srgb(np.clip(o,0,1))
    def roda(s):
        p=s.pc;L,W,T=s.L,s.W,s.T;k=s.k;A=np.zeros((s.larg//2,s.larg,3),'f4');reg={};r=0;gp=int(.5*p)
        x=(np.arange(s.larg)+.5)/p-(256-L)/2;H=int((W+(3.4 if s.casca else 2))*p);y0=-3. if s.casca else -1.;y=y0+(np.arange(H)+.5)/p;G=np.stack([np.tile(x,(H,1)),np.tile(y[:,None],(1,len(x))),np.zeros((H,len(x)))],-1)
        xc=np.clip(x,-2,L+2)
        if s.casca: F0,F1,E0,E1=(CONT[c](xc) for c in('F0','F1','E0','E1'))
        else: F0=E0=0*x;F1=E1=0*x+W
        dx=(x>.12)&(x<L-.12);mask=((y[:,None]>F0+(.35 if s.casca else .45))&(y[:,None]<F1-(.35 if s.casca else .45))&dx).astype('f4')
        print('face');R=s.funde(G,np.array([0,0,-1.]),k['topo'],mask,hexl(*k['alvo']))
        if s.casca:   # halo claro de lixa em volta dos nós: marca de produção, sai com o óleo; mantém o nó e o veio
            lg=np.log(lin(R)+.003);bs=np.stack([blurg(lg[...,c],.45*p) for c in range(3)],-1);fx_=((y[:,None]>17)&(y[:,None]<41)&(x>2)&(x<L-1)).astype('f4');ref=np.stack([blurg(lg[...,c],9*p,2.2*p) for c in range(3)],-1)
            for _ in range(3):
                d=(bs-ref)[...,2];h_=(np.clip((d-.10)/.12,0,1)*fx_).astype('f4');h_=cv2.dilate(h_,np.ones((int(1.5*p)|1,)*2,'u1'));h_=blurg(h_,.6*p);bo=((1-h_)>.6).astype('f4')*mask;ref=np.stack([blurg(np.where(bo>0,lg[...,c],0).astype('f4'),7*p,1.8*p)/(blurg(bo,7*p,1.8*p)+1e-3) for c in range(3)],-1)
            dl=np.clip(bs-ref,0,None);lg=lg-dl*h_[...,None]*.92;R=srgb(np.clip(np.exp(lg)-.003,0,1));print('   halo corrigido em % da face',round(float((h_[mask>0]>.3).mean()*100),1))
        A[:H]=sangra(R,mask);reg['topo']=[0,H,y0];r=H+gp
        def borda(l):
            if s.casca:
                a,ins=(F0,np.interp(x,[0,L],[5.7,3.8])) if l==0 else (F1,-np.interp(x,[0,L],[6.1,6.1]));z0=.6
            else: a,ins=(0*x,0*x) if l==0 else (0*x+W,0*x);z0=0.
            return a,a+ins*(.95 if s.casca else 1),z0
        s.b=[borda(0),borda(1)];hb=int((7.6 if s.casca else T)*p)
        for l,vs in k['lat']:
            a,b,z0=s.b[l];t=((np.arange(hb)+.5)/hb)[:,None];Gb=np.stack([np.tile(x,(hb,1)),a*(1-t)+b*t,np.tile(z0*(1-t)+T*t,(1,len(x)))],-1);n=np.array([0,-1.,0])
            if s.casca: xs=x if l==0 else np.where(x>115,230-x,x);af=CONT['F0' if l==0 else 'F1'](xs.clip(-2,232));Gb=np.stack([np.tile(xs,(hb,1)),af+(-1 if l==0 else 1)*(.05+t*(VIS[l](xs.clip(-3,233))-.25)),np.zeros((hb,len(x)))],-1);n=np.array([0,0,-1.])
            if l==1:n=n*[1,-1,1]
            mk=np.repeat(((x>1.)&(x<L-1.))[None],hb,0)&(t>(.05 if l==0 or not s.casca else .16))&(t<(.95 if s.casca else .80));print('borda',l);R=s.funde(Gb,n,vs,mk.astype('f4'),hexl(*k['alvolat']),tend=.6,alinha=False,pluma=0 if s.casca else .18);
            if s.casca and l==1:   # lado na sombra: recupera o contraste do relevo
                q=np.log(lin(R)+.004);m_=np.stack([blurg(q[...,c],6*p,2*p) for c in range(3)],-1);R=srgb(np.clip(np.exp(m_+(q-m_)*2.0)-.004,0,1))
            A[r:r+hb]=sangra(R,mk) if s.casca else ajusta(R,mk,x,0,L);reg[f'borda{l}']=[r,hb,0.];r+=hb+gp
        he=int(T*p);lw=int(104*p)
        for j,(xx,vs) in enumerate(k['fim']):
            yy=-2+(np.arange(lw)+.5)/p;t=((np.arange(he)+.5)/he)[:,None];Ge=np.stack([np.full((he,lw),xx),np.tile(yy,(he,1)),np.tile(t*T,(1,lw))],-1);ix=np.abs(x-xx).argmin();lo_=s.b[0];hi_=s.b[1];za=np.clip((t*T-lo_[2])/(T-lo_[2]),0,1);ya=lo_[0][ix]*(1-za)+lo_[1][ix]*za;yb=hi_[0][ix]*(1-za)+hi_[1][ix]*za
            mk=(yy[None]>ya+(.3 if s.casca else 1.))&(yy[None]<yb-(.3 if s.casca else 1.))&(t>.09)&(t<(.92 if s.casca else .84));print('corte',xx);R=s.funde(Ge,np.array([-1. if j==0 else 1.,0,0]),vs,mk.astype('f4'),hexl(*k['alvofim']),tend=.7,alinha=False,pluma=0 if s.casca else .18);c0=j*(s.larg//2);R=R if s.casca else sem_veu(R,mk.astype('f4'),p);A[r:r+he,c0:c0+lw]=sangra(R,mk) if s.casca else ajusta(R,mk,yy,0,W);reg[f'fim{j}']=[r,he,c0]
        r+=he;print('altura usada',r,'de',s.larg//2);assert r<=s.larg//2;A[r:]=A[r-1:r]
        json.dump(dict(reg=reg,pc=p,larg=s.larg,x0=-(256-L)/2,L=L,W=W,T=T),open(f'atlas-{s.n}-{s.larg}.json','w'));cv2.imwrite(f'cor-{s.n}-{s.larg}.png',(A[...,::-1]*255).round().clip(0,255).astype('u1'))
        lum=A.mean(-1);lg=np.log(lum+.02);fino=blur(lg,.08*p)-blur(lg,.6*p);loc=blurg(lum,3*p);fd=blur(np.clip((.60*loc-lum)/(.35*loc+1e-3),0,1),.08*p);rr=np.arange(s.larg//2)[:,None];rb=(rr>=reg['borda0'][0])&(rr<reg['fim0'][0]-gp) if s.casca else rr<0
        lp=np.zeros_like(lum)   # faixa rústica na beira da face também é casca
        if s.casca: lp[:H]=np.clip(np.maximum(E0-y[:,None],y[:,None]-E1)/.4+.5,0,1)
        lp=np.maximum(lp,rb);hh=(lp*(1.7*(blur(lg,.1*p)-blur(lg,1.2*p))-.8*fd)+(1-lp)*(.10*fino-1.6*blur(fd,.12*p))).astype('f4')
        gx=cv2.Sobel(hh,cv2.CV_32F,1,0,ksize=3)/8/(10/p);gy=cv2.Sobel(hh,cv2.CV_32F,0,1,ksize=3)/8/(10/p);n=np.stack([-gx,gy,np.ones_like(gx)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);cv2.imwrite(f'normal-{s.n}-{s.larg}.png',((n[...,::-1]*.5+.5)*255).round().astype('u1'))
        rg=lp*.80+(1-lp)*(.43-.25*np.clip(fino,-.3,.3)+.4*fd);ao=1-.45*blur(fd,.2*p);cv2.imwrite(f'orm-{s.n}-{s.larg}.png',np.stack([0*rg,rg.clip(0,1)*255,ao*255],-1).astype('u1'));np.save(f'fundo-{s.n}.npy',cv2.resize(fd,(2048,1024),interpolation=cv2.INTER_AREA).astype('f2'))
        cv2.imwrite(f'atl-{s.n}.jpg',cv2.resize((A[...,::-1]*255).clip(0,255).astype('u1'),(2000,1000),interpolation=cv2.INTER_AREA))
if __name__=='__main__': Placa(sys.argv[1],int(sys.argv[2])).roda()
