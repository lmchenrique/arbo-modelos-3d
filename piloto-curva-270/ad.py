import sys;sys.path.insert(0,__import__('os').environ['PILOTO'])
from cena import *
for nome,c in dict(a=S+'ref/tecnico.glb',b=S+'ref/atual-curva-270.glb',c=S+'saida/curva-270-e8310.glb').items():
    limpa();n,lo,hi=abre_glb(c);print('CAIXA',nome,[round((h-l)*100,1) for l,h in zip(lo,hi)],'piso',round(lo[2],4),'faces',sum(len(o.data.polygons) for o in n if o.type=='MESH'),'material',[(m.name) for m in bpy.data.materials]);luz_estudio();camera((-3.15,-3.05,1.72),(-.08,.03,.34),44);render(S+f'saida/ad-{nome}.jpg',1500,950,64)
