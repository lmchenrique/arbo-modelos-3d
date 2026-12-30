"""Malha fechada da E8310: seções transversais ligadas ao longo do desenvolvimento."""
import numpy as np,json,sys
from scipy.interpolate import PchipInterpolator as PI
from scipy.ndimage import gaussian_filter1d as gf,map_coordinates
S=__import__('os').environ['PILOTO']+'/'
def gerar(passo,ntop,ncas,nfun,larg=4096,relevo=True):
    Q=np.load(S+'perfil.npz');c=np.load(S+'cascas.npz');A=json.load(open(S+'atlas.json'));reg=A['reg'];S0=A['S0'];sx=.994;L=3.40;H=1.70
    u=c['u0'];U=np.linspace(S0,3.352,int((3.352-S0)/passo)+1);I=lambda a:np.stack([np.interp(U,u,a[:,k]) for k in range(3)],-1)
    E0,B0,E1,B1=I(c['E0']),I(c['B0']),I(c['E1']),I(c['B1']);n=len(U)
    for B in (B0,B1): B[:,2]=np.clip(B[:,2],0,.70)
    fx=np.interp(U,Q['s'],Q['x']);fz=np.interp(U,Q['s'],Q['z']);tx=np.gradient(fx);tz=np.gradient(fz);l=np.hypot(tx,tz);Nx,Nz=-tz/l,tx/l
    bur=np.load(S+f'buraco-{larg}.npy') if relevo else None
    us=lambda s:(s-S0+.004)/L; vt=lambda y:(y+.80)/H   # v medido de cima para baixo
    V=[];T=[];M=[];lin=[]
    # tampo com borda quebrada de 3 mm
    e=np.array([0,.0015,.0045]);larg_=(E1-E0)[:,1:2];m=np.linspace(0,1,ntop)[None];y=E0[:,1:2]+.0045+(larg_-.009)*m;y=np.hstack([E0[:,1:2]+e[None,:2],y,E1[:,1:2]-e[None,1::-1]]);q=np.r_[.0028,.0008,np.zeros(ntop),.0008,.0028]
    P=np.stack([np.tile(fx[:,None],y.shape[1]),y,np.tile(fz[:,None],y.shape[1])],-1)
    uv=np.stack([np.tile(us(U)[:,None],y.shape[1]),vt(np.clip(y,E0[:,1:2]+.003,E1[:,1:2]-.003))],-1);d_=np.tile(q,(n,1))
    if relevo:
        b=map_coordinates(bur,[uv[...,1]*1024-.5,uv[...,0]*2048-.5],order=1,mode='nearest');from scipy.ndimage import gaussian_filter;b=gaussian_filter(b,.7);d_=d_+.011*np.clip(b-.15,0,1)
    P[...,0]-=d_*Nx[:,None];P[...,2]-=d_*Nz[:,None];blocos=[('madeira',P,uv)]
    def cas(E,B,r,inv):
        t=np.linspace(0,1,ncas);v=t[None,:,None];G=E[:,None]*(1-v)+B[:,None]*v;du=np.gradient(G,axis=0);dv=np.gradient(G,axis=1);N=np.cross(du,dv);N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9
        if (N[...,1].mean()>0)!=(r=='casca1'):N=-N
        G=G+N*(.012*4*v*(1-v));z=np.tile(t[None],(n,1));z=.03+.93*z;return G,np.stack([np.tile(us(U)[:,None],ncas),reg[r][0]+reg[r][1]*z],-1)
    G1,w1=cas(np.concatenate([P[:,-1:]],1)[:,0],B1,'casca1',0);G0,w0=cas(P[:,0],B0,'casca0',1)
    t=np.linspace(0,1,nfun)[None,:,None];F=B1[:,None]*(1-t)+B0[:,None]*t
    # fundo e face interna: não aparecem com nitidez nas fotos; usam a mesma madeira, sem as marcas do tampo
    zf=F[...,2];xf=F[...,0];dent=zf<.695;s_in=.03+(zf/.70)*.60;k=(xf-.31)/1.15;k=abs((k+1)%2-1);s_f=3.30-1.15*k
    ss=np.where(dent,np.clip(s_in,.02,.64),s_f);ym=np.where(dent,np.clip(F[...,1],-.70,.34),-.50+(F[...,1]+.76)/(1.12)*.56);uf=np.stack([us(ss),vt(ym)],-1)
    blocos+=[('madeira',G1,w1),('fundo',F,uf),('madeira',G0[:,::-1],w0[:,::-1])]
    verts=[];uvs=[];faces=[];mats=[];o=0;quinas=[]
    for nome,P_,uv_ in blocos:
        a,b=P_.shape[:2];verts.append(P_.reshape(-1,3));uvs.append(uv_.reshape(-1,2));i=np.arange(a*b).reshape(a,b)+o;f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);faces+=f.tolist();mats+=[0 if nome=='madeira' else 1]*len(f);o+=a*b
    # tampas: corte (fim) e piso (início), costuradas nos mesmos vértices do corpo
    for j,mat in ((n-1,0),(0,1)):
        cima=np.vstack([G0[j][::-1],P[j][1:-1],G1[j]]);baixo=F[j][::-1][1:-1] if False else F[j][::-1]
        if abs(baixo[0,1]-cima[0,1])>abs(baixo[-1,1]-cima[0,1]): baixo=baixo[::-1]
        baixo=baixo[1:-1];pts=np.vstack([cima,baixo]);w=np.stack([(pts[:,1]+.58)/L,reg['corte'][0]+(.772-pts[:,2])/H],-1) if j else np.stack([us(2.5+pts[:,0]),vt(pts[:,1]*.5-.2)],-1)
        a,b=0,0;na,nb=len(cima),len(baixo);tr_=[];y_=lambda q:q[1]
        while a<na-1 or b<nb-1:
            if b==nb-1 or (a<na-1 and y_(cima[a+1])<=y_(baixo[b+1])): tr_.append([a,a+1,na+b]);a+=1
            else: tr_.append([a,na+b+1,na+b]);b+=1
        for t3 in tr_: faces.append([o+q_ for q_ in (t3 if j else t3[::-1])]);mats.append(mat)
        verts.append(pts);uvs.append(w);o+=len(pts)
    v=np.vstack(verts);v[:,2]=np.where(v[:,2]<.4,v[:,2]-.011*(1-v[:,2]/.4),v[:,2]).clip(0,None);v[:,0]=(v[:,0]-fx[-1])*sx+2.70; return v,np.vstack(uvs),faces,np.array(mats)
if __name__=='__main__':
    for nome,a in dict(alta=(.007,130,14,14),media=(.02,46,8,8),skp=(.034,15,4,4)).items():
        v,uv,f,m=gerar(*a,relevo=nome!='skp');np.savez(S+f'malha-{nome}.npz',v=v,uv=uv,f=np.array([q+[-1]*(4-len(q)) for q in f]),m=m)
        T=np.array([t for q in f for t in ([q] if len(q)==3 else [[q[0],q[1],q[2]],[q[0],q[2],q[3]]])]);A,B,C=v[T[:,0]],v[T[:,1]],v[T[:,2]];print(nome,len(v),len(T),'caixa cm',((v.max(0)-v.min(0))*100).round(1),'min',v.min(0).round(3),'volume m³',round(float((A*np.cross(B,C)).sum()/6),4))
