import cv2,numpy as np,itertools,time
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
ex=Image.open('f1.jpeg').getexif().get_ifd(0x8769); print({k:ex.get(k) for k in (37386,41989,33437,41988)})
for i in range(2,7): print(i,Image.open(f'f{i}.jpeg').getexif().get_ifd(0x8769).get(41989),end=' ')
K=0.5
ims=[cv2.resize(cv2.imread(f'f{i}.jpeg',0),None,fx=K,fy=K,interpolation=cv2.INTER_AREA) for i in range(1,7)]
cl=cv2.createCLAHE(3,(8,8)); ims=[cl.apply(a) for a in ims]
def feat(a):
    d=cv2.AffineFeature_create(cv2.SIFT_create(6000,contrastThreshold=0.02),4)
    k,f=d.detectAndCompute(a,None); f=np.sqrt(f/(f.sum(1,keepdims=True)+1e-9)); return np.float32([x.pt for x in k])/K,f.astype('f4')
t=time.time()
with ThreadPoolExecutor(3) as e: F=list(e.map(feat,ims))
print('\n',[len(a[0]) for a in F],round(time.time()-t))
def par(ij):
    i,j=ij; m=cv2.FlannBasedMatcher(dict(algorithm=1,trees=4),dict(checks=48)).knnMatch(F[i][1],F[j][1],k=2)
    g=[(a.queryIdx,a.trainIdx) for a,b in m if a.distance<.75*b.distance]
    if len(g)<12: return ij,None,None
    p=F[i][0][[a for a,_ in g]];q=F[j][0][[b for _,b in g]]
    M,ok=cv2.findFundamentalMat(p,q,cv2.USAC_MAGSAC,3,.9999,20000); ok=ok.ravel()>0
    a=np.hstack([p[ok],q[ok]]); _,u=np.unique(np.round(a/3),axis=0,return_index=True); return ij,a,len(g)
R={}
with ThreadPoolExecutor(4) as e:
    for ij,a,n in e.map(par,itertools.combinations(range(6),2)):
        print(ij[0]+1,ij[1]+1,n,0 if a is None else len(a)); 
        if a is not None: R[f'{ij[0]}_{ij[1]}']=a
np.savez('../pares.npz',**R); print(round(time.time()-t),'s')
