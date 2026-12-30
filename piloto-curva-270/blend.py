import sys;sys.path.insert(0,__import__('os').environ['PILOTO'])
from cena import *
limpa();o=peca('alta',8192);b=base();bpy.context.view_layer.update()
bb=[ob.matrix_world@Vector(c) for ob in (o,b) for c in ob.bound_box];cx=(min(p.x for p in bb)+max(p.x for p in bb))/2;cy=(min(p.y for p in bb)+max(p.y for p in bb))/2
from mathutils import Matrix
for ob in (o,b): ob.data.transform(Matrix.Translation((-cx,-cy,0)))
r=bpy.data.objects.new('Mesa Curva 270 · peça E8310',None);bpy.context.collection.objects.link(r);r['credito']='ArboREAL';r['peca']='E8310';r['uso']='Referência de projeto. Sem direito de fabricação.'
for ob in (o,b): ob.parent=r
for i in bpy.data.images: i.pack();i.filepath='//texturas/'+os.path.basename(i.filepath);i.name=os.path.basename(i.filepath)
s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.length_unit='CENTIMETERS'
bpy.ops.wm.save_as_mainfile(filepath=S+'saida/curva-270-e8310.blend',compress=True,relative_remap=False)
