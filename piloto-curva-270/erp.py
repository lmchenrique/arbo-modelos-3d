import sys;sys.path.insert(0,__import__('os').environ['PILOTO'])
from cena import *
limpa();abre_glb(S+'saida/curva-270-e8310.glb')
def plano(n,v,cor,r):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],[(0,1,2,3)]);o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);m=bpy.data.materials.new(n);m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*cor,1);b.inputs['Roughness'].default_value=r;me.materials.append(m);return o
r=bpy.data.objects.new('r',None);bpy.context.collection.objects.link(r)
plano('piso',[(-12,-12,0),(12,-12,0),(12,12,0),(-12,12,0)],(.74,.72,.69),.55);w=bpy.data.objects['piso']
import mathutils
d=Vector((.62,.785,0)).normalized();c=d*2.6;t=Vector((-d.y,d.x,0))*12;plano('parede',[tuple(c-t),tuple(c+t),tuple(c+t+Vector((0,0,8))),tuple(c-t+Vector((0,0,8)))],(.83,.82,.80),.95)
W=bpy.data.worlds.new('w');bpy.context.scene.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[1].default_value=.55
area((-3.6,-1.2,3.4),(0,0,.4),(2.6,2.6),190,(1,.98,.95));area((1.5,-3.5,2.8),(0,0,.4),(2,2),60,(.97,.98,1))
camera((-3.75,-3.5,1.72),(-.10,.08,.74),47);render(S+'saida/estudio-erp.jpg',1600,2000,96,.55)
