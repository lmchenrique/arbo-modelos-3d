import sys;sys.path.insert(0,__import__('os').environ['PILOTO'])
from cena import *
limpa();n,lo,hi=abre_glb(S+'saida/curva-270-e8310.glb');luz_estudio();r=bpy.data.objects.new('giro',None);bpy.context.collection.objects.link(r)
for o in n:
    if o.parent is None:o.parent=r
camera((-3.3,-3.2,1.75),(0,0,.36),44)
for k in range(72): r.rotation_euler=(0,0,2*math.pi*k/72);bpy.context.view_layer.update();render(S+f'giro/{k:03d}.jpg',960,608,20)
