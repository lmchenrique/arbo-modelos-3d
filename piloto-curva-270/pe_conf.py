import numpy as np,cv2,os,itertools
os.chdir(os.environ['PILOTO']+'/ref');d=np.load('../mundo.npz');f=d['f']
def pr(i,P):
    P=np.asarray(P,float);Y=P@d['R'][i].T+d['t'][i];u=Y[...,:2]/Y[...,2:];r=(u**2).sum(-1,keepdims=True);return (f[0]*u*(1+f[1]*r+f[2]*r*r)+np.array([2000.,1126.])).astype('f4')
L=[]
for i in (1,2,4,5):
    I=cv2.imread(f'f{i+1}.jpeg');I=np.clip((I.astype('f4')/255)**.55*255,0,255).astype('u1')
    for (x0,x1),c in (((2.205,2.285),(0,0,255)),((2.235,2.305),(0,255,0))):
        for y0,y1 in ((-.366,-.336),(.004,.034)):
            for x,y in itertools.product((x0,x1),(y0,y1)):
                z=np.linspace(.70,0,40);q=pr(i,np.stack([0*z+x,0*z+y,z],-1));cv2.polylines(I,[np.round(q).astype(int)],False,c,2,cv2.LINE_AA)
    q=pr(i,[[2.27,-.17,.35]])[0];h=520;y,x=int(q[1]),int(q[0]);a=I[max(0,y-h):y+h,max(0,x-h):x+h];a=cv2.resize(a,(900,int(900*a.shape[0]/a.shape[1])))[:900];b=np.zeros((900,900,3),'u1');b[:len(a)]=a;cv2.putText(b,f'f{i+1} vermelho 80 atual, verde 70 novo',(10,40),0,.9,(0,255,255),2);L.append(b)
cv2.imwrite('../pe_conf.jpg',np.vstack([np.hstack(L[:2]),np.hstack(L[2:])]))
