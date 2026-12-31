import numpy as np,cv2
d=np.load('../mundo.npz');f=d['f']
def pr(i,P):
    Y=P@d['R'][i].T+d['t'][i];u=Y[...,:2]/Y[...,2:];r=(u**2).sum(-1,keepdims=True)
    return (f[0]*u*(1+f[1]*r+f[2]*r*r)+np.array([2000.,1126.])).astype('f4')
F=[cv2.imread(f'f{i}.jpeg') for i in range(1,7)]
def orto(i,g): 
    m=pr(i,g);return cv2.remap(F[i],m[...,0],m[...,1],cv2.INTER_AREA,borderValue=(0,0,0))
if __name__=='__main__':
    p=.003
    X,Y=np.meshgrid(np.arange(-.1,2.9,p),np.arange(-.75,.75,p));g=np.stack([X,Y,0*X+.77],-1)
    O=[orto(i,g) for i in range(6)]
    for o in O:
        for k in range(0,3): cv2.line(o,(int((k+.1)/p),0),(int((k+.1)/p),12),(0,255,0),3)
    cv2.imwrite('o_topo.jpg',np.vstack([np.hstack([O[0],O[3]]),np.hstack([O[1],O[2]]),np.hstack([O[5],O[4]])]))
    Y,Z=np.meshgrid(np.arange(-.75,.75,p),np.arange(.85,-.1,-p));g=np.stack([0*Y,Y,Z],-1)
    cv2.imwrite('o_face.jpg',np.hstack([orto(i,g) for i in (2,3,4)]))
