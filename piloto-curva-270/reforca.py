import sys;sys.path.insert(0,'..')
from orto import *
P=dict(np.load('../pares.npz'));p=.0015
M={0:[(609,181),(655,138),(697,237),(668,294),(803,300),(145,187),(204,118),(224,72),(420,293),(262,312),(225,316),(310,338),(163,352)],
3:[(668,182),(722,139),(768,236),(733,291),(888,300),(198,181),(256,117),(276,75),(470,283),(320,294),(277,298),(365,320),(217,329)],
1:[(619,192),(668,149),(707,248),(674,311),(815,317),(122,208),(190,136),(218,87),(415,319),(243,337),(205,345),(295,364),(128,388)],
2:[(667,192),(720,157),(761,250),(727,304),(880,322),(200,178),(256,118),(277,77),(470,291),(320,296),(277,298),(364,322),(217,329)],
4:[(672,172),(725,130),(770,225),(734,282),(887,291),(199,184),(257,118),(278,76),(470,283),(320,297),(277,304),(364,321),(217,335)],
5:[(611,161),(659,117),(702,215),(673,273),(810,278),(140,167),(196,98),(216,51),(420,277),(268,291),(228,294),(313,316),(165,335)]}
X,Y=np.meshgrid(np.arange(-.1,3.2,p),np.arange(-.75,.75,p));g=np.stack([X,Y,0*X+.77],-1)
mp=[pr(i,g) for i in range(6)];hp=[]
for i in range(6):
    o=np.log(cv2.cvtColor(cv2.remap(F[i],mp[i][...,0],mp[i][...,1],cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype('f4')+8)
    o=cv2.GaussianBlur(o,(0,0),1.6)-cv2.GaussianBlur(o,(0,0),22);hp.append(np.clip(o,-.5,.5))
def ponto(m,x,y): return cv2.remap(m,np.float32([[x]]),np.float32([[y]]),cv2.INTER_LINEAR)[0,0]
for i in (0,1,5):
    for j in (2,3,4):
        a=np.float32(M[i])*2;b=np.float32(M[j])*2;H,_=cv2.findHomography(a,b,0);e=np.hypot(*(cv2.perspectiveTransform(a[None],H)[0]-b).T)
        out=[]
        for volta in range(2):
            wj=cv2.warpPerspective(hp[j],H,hp[i].shape[::-1],flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP);out=[];r=28;s=18 if volta==0 else 8
            for cx in range(130,1720,26):
                for cy in range(80,760,26):
                    t=hp[i][cy-r:cy+r+1,cx-r:cx+r+1]
                    if t.std()<.02: continue
                    if cy-r-s<0: continue
                    k=cv2.matchTemplate(wj[cy-r-s:cy+r+s+1,cx-r-s:cx+r+s+1],t,cv2.TM_CCOEFF_NORMED);_,v,_,l=cv2.minMaxLoc(k)
                    if v>.55 and 0<l[0]<2*s and 0<l[1]<2*s:
                        dx=(k[l[1],l[0]+1]-k[l[1],l[0]-1])/(2*(2*v-k[l[1],l[0]+1]-k[l[1],l[0]-1])+1e-9);dy=(k[l[1]+1,l[0]]-k[l[1]-1,l[0]])/(2*(2*v-k[l[1]+1,l[0]]-k[l[1]-1,l[0]])+1e-9)
                        q=cv2.perspectiveTransform(np.float32([[[cx+l[0]-s+dx,cy+l[1]-s+dy]]]),H)[0,0];out.append((cx,cy,*q))
            out=np.float32(out)
            if len(out)<12: break
            H,ok=cv2.findHomography(out[:,:2],out[:,2:],cv2.USAC_MAGSAC,4.,None,20000,.999);out=out[ok.ravel()>0]
        print(f'{i+1}-{j+1}: manual {np.median(e):.1f}px, automáticos {len(out)}',end=' | ')
        N=np.array([np.r_[ponto(mp[i],*o[:2]),ponto(mp[j],*o[2:])] for o in out]).reshape(-1,4)
        kk=f'{min(i,j)}_{max(i,j)}'
        if i>j: N=N[:,[2,3,0,1]]
        P[kk]=N
np.savez('../pares2.npz',**P)
