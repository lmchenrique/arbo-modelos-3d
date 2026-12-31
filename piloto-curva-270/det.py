import sys;sys.path.insert(0,__import__('os').environ['PILOTO'])
from cena import *
bpy.ops.wm.open_mainfile(filepath=S+'saida/curva-270-e8310.blend');print('REABERTO',[(o.name,[round(x*100,1) for x in o.dimensions]) for o in bpy.data.objects if o.type=='MESH'],[(i.name,tuple(i.size),bool(i.packed_file)) for i in bpy.data.images])
luz_estudio()
mira((-2.55,-.55,1.15),(-1.05,.10,.50),50) if bpy.context.scene.camera else camera((-2.55,-.55,1.15),(-1.05,.10,.50),50);render(S+'saida/detalhe-curva.jpg',1500,1000,96)
mira((-1.15,-1.75,1.5),(-.35,-.10,.74),50);render(S+'saida/detalhe-veio.jpg',1500,1000,96)
mira((2.25,-1.25,1.12),(1.15,.05,.62),50);render(S+'saida/detalhe-corte.jpg',1500,1000,96)
mira((2.15,-1.35,.55),(.85,.02,.20),50);render(S+'saida/detalhe-pe.jpg',1500,1000,96)
