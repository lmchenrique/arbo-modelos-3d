import bpy,sys,json,numpy as np,math,os
from mathutils import Vector
S=__import__('os').environ['PILOTO']+'/'
def limpa(): bpy.ops.wm.read_factory_settings(use_empty=True)
def img(c,cor=True):
    i=bpy.data.images.load(c,check_existing=True)
    if not cor:i.colorspace_settings.name='Non-Color'
    return i
def mat(nome,larg,fator=1.,forca=1.):
    m=bpy.data.materials.new(nome);m.use_nodes=True;t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');N=t.nodes.new;L=t.links.new
    c=N('ShaderNodeTexImage');c.image=img(S+('cor-8k.jpg' if larg==8192 else f'cor-{larg}.png'))
    if fator<1:
        x=N('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(fator,fator*.93,fator*.86,1);L(c.outputs[0],x.inputs[6]);L(x.outputs[2],b.inputs['Base Color'])
    else: L(c.outputs[0],b.inputs['Base Color'])
    o=N('ShaderNodeTexImage');o.image=img(S+('orm-8k.jpg' if larg==8192 else f'orm-{larg}.png'),False);sp=N('ShaderNodeSeparateColor');L(o.outputs[0],sp.inputs[0]);L(sp.outputs[1],b.inputs['Roughness'])
    n=N('ShaderNodeTexImage');n.image=img(S+('normal-8k.png' if larg==8192 else f'normal-{larg}.png'),False);nm=N('ShaderNodeNormalMap');nm.inputs[0].default_value=forca;L(n.outputs[0],nm.inputs[1]);L(nm.outputs[0],b.inputs['Normal'])
    b.inputs['Metallic'].default_value=0;b.inputs['IOR'].default_value=1.45;m.use_backface_culling=True;return m
def metal():
    m=bpy.data.materials.new('Metal preto fosco');m.use_nodes=True;b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(.012,.0125,.0125,1);b.inputs['Roughness'].default_value=.46;b.inputs['Metallic'].default_value=0;m.use_backface_culling=True;return m
def peca(malha,larg,forca=1.):
    d=np.load(S+f'malha-{malha}.npz');v=d['v'];uv=d['uv'];f=[[int(i) for i in q if i>=0] for q in d['f']];me=bpy.data.meshes.new('Tampo e perna curva');me.from_pydata(v.tolist(),[],f)
    lay=me.uv_layers.new(name='UVMap');ix=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',ix);w=uv[ix].copy();w[:,1]=1-w[:,1];lay.data.foreach_set('uv',w.ravel().astype('f4'))
    me.materials.append(mat('Pequiá E8310',larg,1,forca));me.materials.append(mat('Pequiá E8310 · fundo',larg,.72,forca));me.polygons.foreach_set('material_index',d['m'].astype('i4'))
    import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-4);bmesh.ops.dissolve_degenerate(bm,dist=1e-5,edges=bm.edges);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    print('MALHA',malha,'faces',len(bm.faces),'arestas abertas',sum(len(e.link_faces)!=2 for e in bm.edges),'volume',round(bm.calc_volume(signed=True),4));bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new('Tampo e perna curva',me);bpy.context.collection.objects.link(o);me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(48))
    return o
def base():
    y0,y1=-.366,.034;x0,x1=2.205,2.285;e=.03;pol=[(y0,.70),(y0,0),(y1,0),(y1,.70),(y1-e,.70),(y1-e,e),(y0+e,e),(y0+e,.70)]
    v=[(x,a,b) for x in (x0,x1) for a,b in pol];f=[tuple(range(8))[::-1],tuple(range(8,16))]+[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)]
    # faces U côncavas: dividir em três retângulos
    q=[(0,1,6,7),(1,2,5,6),(2,3,4,5)];f=[t[::-1] for t in q]+[tuple(8+i for i in t) for t in q]+f[2:]
    me=bpy.data.meshes.new('Pé U 80x30');me.from_pydata(v,[],f);o=bpy.data.objects.new('Pé U 80x30',me);bpy.context.collection.objects.link(o);me.materials.append(metal())
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
    b=o.modifiers.new('Quina','BEVEL');b.width=.0025;b.segments=3;b.limit_method='ANGLE';b.angle_limit=math.radians(60);me.shade_smooth();o.modifiers.new('Normais','WEIGHTED_NORMAL').keep_sharp=True;return o
def area(p,alvo,t,e,cor=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.size=t[0];l.shape='RECTANGLE';l.size_y=t[1];l.energy=e;l.color=cor;o=bpy.data.objects.new('luz',l);o.location=p;o.rotation_euler=(Vector(alvo)-Vector(p)).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o);return o
def camera(p,alvo,mm=50):
    c=bpy.data.cameras.new('c');c.lens=mm;o=bpy.data.objects.new('camera',c);o.location=p;o.rotation_euler=(Vector(alvo)-Vector(p)).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o);bpy.context.scene.camera=o;return o
def estudio(claro=.80):
    # fundo infinito
    w=40;pr=[];R=1.2
    for i in range(13): a=i/12*math.pi/2;pr.append((3.6+R*math.sin(a),R-R*math.cos(a)))
    pr=[(-30,0)]+pr+[(3.6+R,30)];v=[];f=[]
    for k,s in enumerate((-w,w)):
        for a,b in pr:v.append((s,a,b))
    n=len(pr);f=[(i,i+1,n+i+1,n+i) for i in range(n-1)];me=bpy.data.meshes.new('fundo');me.from_pydata(v,[],f);me.shade_smooth();o=bpy.data.objects.new('fundo',me);bpy.context.collection.objects.link(o)
    m=bpy.data.materials.new('fundo');m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(claro,claro*.985,claro*.96,1);b.inputs['Roughness'].default_value=.9;me.materials.append(m)
    W=bpy.data.worlds.new('w');bpy.context.scene.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);W.node_tree.nodes['Background'].inputs[1].default_value=.35;return o
def render(saida,w,h,am=96,exp=0.):
    s=bpy.context.scene;s.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
    for x in p.devices:x.use=x.type!='CPU'
    s.cycles.device='GPU';s.cycles.samples=am;s.cycles.use_denoising=True;s.render.resolution_x=w;s.render.resolution_y=h;s.view_settings.view_transform='Khronos PBR Neutral';s.view_settings.exposure=exp;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;s.render.filepath=saida;bpy.ops.render.render(write_still=True)

def abre_glb(c):
    a=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=c);n=[o for o in bpy.data.objects if o not in a];bpy.context.view_layer.update();P=[o.matrix_world@Vector(v) for o in n if o.type=='MESH' for v in o.bound_box];return n,[min(p[k] for p in P) for k in range(3)],[max(p[k] for p in P) for k in range(3)]
def luz_estudio():
    estudio();area((-2.9,-3,3.2),(0,0,.5),(2.5,2.5),150,(1,.97,.93));area((2.8,-1.8,2.6),(0,0,.5),(1.5,2.5),60,(.93,.96,1));area((-.3,2.8,3),(0,0,.7),(3,1),70)
def mira(p,alvo,mm=None):
    c=bpy.context.scene.camera or camera(p,alvo);c.location=p;c.rotation_euler=(Vector(alvo)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    if mm:c.data.lens=mm
