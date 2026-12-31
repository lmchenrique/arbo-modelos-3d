import cv2,numpy as np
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
