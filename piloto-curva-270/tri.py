import sys;sys.path.insert(0,'..')
from orto import d,f
import numpy as np
def pr(i,P):
    Y=P@d['R'][i].T+d['t'][i];u=Y[...,:2]/Y[...,2:];r=(u**2).sum(-1,keepdims=True);return f[0]*u*(1+f[1]*r+f[2]*r*r)+np.array([2000.,1126.])
from scipy.optimize import least_squares
def tri(ob,x0):
    g=lambda x:np.concatenate([(pr(i,x[None])[0]-np.array(u)) for i,u in ob]);r=least_squares(g,x0);return r.x.round(3),np.abs(r.fun).round(1)
print('y+ canto interno alto',*tri([(4,(1678,1045)),(5,(3440,700))],[.2,.4,.7]))
print('y+ canto interno piso',*tri([(4,(1770,2000)),(5,(3296,1280))],[.2,.4,0]))
print('y- canto interno alto',*tri([(2,(2068,1114)),(1,(921,405))],[.2,-.6,.7]))
print('y- canto interno piso',*tri([(2,(1837,2031)),(1,(1095,940))],[.2,-.6,0]))
def piso(i,u,z=0):
    r=least_squares(lambda q:pr(i,np.array([[q[0],q[1],z]]))[0]-np.array(u),[.1,.1]);return r.x.round(3)
print('frente piso y+',piso(4,(2005,2240)),'f4',piso(3,(2950,2220)),piso(3,(1335,2170)),'f3',piso(2,(1640,2212)))
# base: cantos externos do pé (foto 1, p-scale)
k=4000/1300
for n,u in dict(ext_esq=(617,664),ext_dir=(808,671),int_esq=(631,628),int_dir=(797,634)).items(): print(n,piso(0,(u[0]*k,u[1]*k)))

# segundas vistas do pé: foto 2 (recorte 2050,1350 escala 900/800), foto 6 (1000,1500; 950/800), foto 3 (2250,400; 600/800)
for z in (0.,):
    e=9/8;print('f2 ext frente-esq',piso(1,(2050+(985-800)*e,1350+607*e)),'f2 ext tras-esq',piso(1,(2050+(932-800)*e,1350+553*e)),'f2 frente-dir',piso(1,(2050+(1392-800)*e,1350+425*e)) )
    e=950/800;print('f6 frente-esq',piso(5,(1000+402*e,1500+(1060-666)*e)),'f6 frente-dir',piso(5,(1000+758*e,1500+(1292-666)*e)))
    e=600/800;print('f3 tras-dir(y+?)',piso(2,(2250+(1277-800)*e,400+(1220-666)*e)))
print('---- base')
def noplano(i,u,x): 
    r=least_squares(lambda q:pr(i,np.array([[x,q[0],q[1]]]))[0]-np.array(u),[-.1,.3]);return r.x.round(3)
T=lambda a,b:(1750+a*950/800,1500+b*950/800)
for n,u in dict(fundo_esq=(125,458),topo_barra_frente=(163,436),topo_esq_ext=(112,45),topo_esq_int=(152,45),pe_esq_int=(160,436),fundo_dir=(632,474),pe_dir_int=(590,445),topo_dir_ext=(668,58),topo_dir_int=(622,58)).items(): print(n,noplano(0,T(*u),2.291),end=' ')
zb=noplano(0,T(163,436),2.291)[1]
print('\nfundo da barra (x) em z',zb,piso(0,T(165,372),zb),piso(0,T(585,383),zb))
print('---- largura da face vertical, foto 4')
for z,l,r in ((.45,(375,445),(1064,487)),(.30,(384,560),(1062,540))):
    q=lambda u,x:least_squares(lambda q:pr(3,np.array([[x,q[0],q[1]]]))[0]-np.array(u)*4000/1300,[-.1,.4]).x.round(3)
    print(q(l,-.016),q(r,-.016))
