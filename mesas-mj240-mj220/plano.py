"""Posição das câmeras de um tampo plano: casa o veio entre fotos já retificadas e ajusta tudo em conjunto (plano z=0, medida real)."""
import numpy as np,cv2,sys,itertools,json
from scipy.optimize import least_squares
# cantos aproximados: foto -> [(px,py)->(X,Y)] em frações da vista usada para marcar
PECAS={
 'mj240':dict(q='PP-PEO3AFHU7',L=230.,W=100.,f=3206.,c={
  1:(500,[(345,198,0,0),(487,88,0,100),(215,22,230,100),(40,45,230,0)]),2:(500,[(193,203,0,100),(17,97,0,0),(312,28,230,0),(440,43,230,100)]),
  3:(1500,[(113,487,0,0),(1287,512,0,100),(962,58,230,100),(578,53,230,0)]),4:(1500,[(158,525,230,100),(1262,510,230,0),(908,95,0,0),(570,98,0,100)]),
  5:(500,[(195,204,230,0),(23,97,230,100),(305,19,0,100),(445,32,0,0)]),6:(500,[(280,193,230,100),(478,91,230,0),(190,24,0,0),(70,37,0,100)])}),
 'mj220':dict(q='PP-PEQP52TN2',L=220.,W=90.,f=2658.,c={
  1:(500,[(230,278,0,90),(73,192,0,0),(305,120,220,0),(405,135,220,90)]),2:(1500,[(288,770,0,0),(1110,752,0,90),(805,371,220,90),(510,363,220,0)]),
  3:(500,[(190,262,0,0),(365,198,0,90),(182,123,220,90),(87,133,220,0)]),4:(500,[(220,288,220,90),(420,215,220,0),(200,115,0,0),(105,123,0,90)]),
  5:(1500,[(239,789,220,90),(1070,779,220,0),(860,367,0,0),(568,368,0,90)]),6:(500,[(240,285,220,0),(72,198,220,90),(285,118,0,90),(410,133,0,0)])})}
def carrega(n):
    P=PECAS[n];return P,{i:cv2.imread(f"fotos/{P['q']}/f{i}.jpg") for i in P['c']}
if __name__=='__main__':
    n=sys.argv[1];P,I=carrega(n);L,W=P['L'],P['W'];s=8.;m=6.;wh=(int((L+2*m)*s),int((W+2*m)*s));A=np.array([[s,0,m*s],[0,s,m*s],[0,0,1.]])
    H={};G={};sf=cv2.SIFT_create(9000,contrastThreshold=.012)
    for i,(w,c) in P['c'].items():
        c=np.array(c,float);k=I[i].shape[1]/w;H[i]=cv2.getPerspectiveTransform((c[:,2:]).astype('f4'),(c[:,:2]*k).astype('f4'));R=cv2.warpPerspective(I[i],H[i]@np.linalg.inv(A),wh,flags=cv2.WARP_INVERSE_MAP|cv2.INTER_AREA);g=cv2.cvtColor(R,cv2.COLOR_BGR2GRAY).astype('f4');g=g-cv2.GaussianBlur(g,(0,0),14);g=np.clip(128+g*3.2,0,255).astype(np.uint8);G[i]=sf.detectAndCompute(g,None);cv2.imwrite(f'ret-{n}-{i}.jpg',R)
    M={}
    for i,j in itertools.combinations(H,2):
        ka,da=G[i];kb,db=G[j];r=cv2.BFMatcher().knnMatch(da,db,2);r=[a for a,b in r if a.distance<.80*b.distance];p=np.array([ka[a.queryIdx].pt for a in r]);q=np.array([kb[a.trainIdx].pt for a in r])
        if len(p)<12: continue
        o=np.hypot(*(p-q).T)<20*s;p,q=p[o],q[o]
        if len(p)<12: continue
        h,mk=cv2.findHomography(p.astype('f4'),q.astype('f4'),cv2.USAC_MAGSAC,5,maxIters=20000,confidence=.9999);mk=mk.ravel()>0;print(n,i,j,'casados',len(p),'bons',mk.sum())
        if mk.sum()<14: continue
        f=lambda q_,i_:cv2.perspectiveTransform(((q_-m*s)/s)[None].astype('f8'),H[i_])[0]
        M[i,j]=(f(p[mk],i),f(q[mk],j))
    ids=sorted(H);ctr={i:np.array(I[i].shape[1::-1])/2 for i in ids};f0=P['f'];x0=[0.,0.]
    for i in ids:
        K=np.array([[f0,0,ctr[i][0]],[0,f0,ctr[i][1]],[0,0,1]]);w,c=P['c'][i];c=np.array(c,float);k=I[i].shape[1]/w;ob=np.c_[c[:,2:],np.zeros(4)];_,rv,tv=cv2.solvePnP(ob,c[:,:2]*k,K,None,flags=cv2.SOLVEPNP_IPPE);x0+=[*rv.ravel(),*(tv.ravel()/100)]
    x0=np.array(x0)
    def cam(v,i): a=2+6*ids.index(i);return cv2.Rodrigues(v[a:a+3])[0],v[a+3:a+6]*100
    def proj(v,i,X):
        R,t=cam(v,i);Y=X@R.T+t;u=Y[:,:2]/Y[:,2:];r=(u**2).sum(1);return f0*np.exp(v[0])*u*(1+v[1]*r)[:,None]+ctr[i]
    def volta(v,i,p):
        R,t=cam(v,i);u=(p-ctr[i])/(f0*np.exp(v[0]));w=u.copy()
        for _ in range(4): w=u/(1+v[1]*(w**2).sum(1))[:,None]
        d=np.c_[w,np.ones(len(w))]@R;o=-R.T@t;return o+d*(-o[2]/d[:,2])[:,None]
    def res(v):
        e=[(v[0])*400,v[1]*300]
        for (i,j),(p,q) in M.items():
            pe=min(1,(150/len(p))**.5);e+=list(((proj(v,j,volta(v,i,p))-q)*pe).ravel());e+=list(((proj(v,i,volta(v,j,q))-p)*pe).ravel())
        for i,(w,c) in P['c'].items():
            c=np.array(c,float);k=I[i].shape[1]/w;pc=(.45 if w==1500 else .10)*(1 if n=='mj220' else .5);e+=list(((proj(v,i,np.c_[c[:,2:],np.zeros(len(c))])-c[:,:2]*k)*pc).ravel())
        return np.array(e)
    r=least_squares(res,x0,loss='soft_l1',f_scale=2.,x_scale='jac',max_nfev=60);v=r.x
    for (i,j),(p,q) in M.items(): print('erro px',i,j,len(p),np.round(np.percentile(np.hypot(*(proj(v,j,volta(v,i,p))-q).T),[50,90]),2))
    print('f',round(f0*np.exp(v[0])),'k1',round(v[1],4))
    for i in ids:
        R,t=cam(v,i);print('foto',i,'câmera cm',np.round(-R.T@t).tolist());w,c=P['c'][i];c=np.array(c,float);k=I[i].shape[1]/w;print('   cantos',np.round(volta(v,i,c[:,:2]*k)[:,:2],1).tolist())
    np.savez(f'cam-{n}.npz',v=v,ids=ids,f0=f0)
