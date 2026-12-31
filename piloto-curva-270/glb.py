import sys;sys.path.insert(0,__import__('os').environ['PILOTO'])
from cena import *
# GLB leve: cor 4096, normal e ORM 2048; metros, Y para cima, origem no piso e no centro da caixa
limpa();o=peca('media',4096);b=base();bpy.context.view_layer.update()
bpy.context.view_layer.objects.active=b;b.select_set(True)
for m in list(b.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
bb=[ob.matrix_world@Vector(c) for ob in (o,b) for c in ob.bound_box];cx=(min(p.x for p in bb)+max(p.x for p in bb))/2;cy=(min(p.y for p in bb)+max(p.y for p in bb))/2
for ob in (o,b):
    ob.data.transform(__import__('mathutils').Matrix.Translation((-cx,-cy,0)))
for i in bpy.data.images:
    if 'normal' in i.name or 'orm' in i.name: i.scale(2048,1024);i.pack()
for m in bpy.data.materials:
    if 'fundo' in m.name: pass
raiz=bpy.data.objects.new('Mesa Curva 270 · peça E8310',None);bpy.context.collection.objects.link(raiz)
for ob in (o,b): ob.parent=raiz
raiz['credito']='ArboREAL';raiz['peca']='E8310';raiz['uso']='Referência de projeto. Sem direito de fabricação.'
bpy.ops.export_scene.gltf(filepath=S+'saida/curva-270-e8310.glb',export_format='GLB',export_image_format='JPEG',export_image_quality=86,export_yup=True,export_apply=True,export_extras=True,export_tangents=False)
