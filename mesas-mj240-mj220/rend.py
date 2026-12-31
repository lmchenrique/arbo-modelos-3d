import sys;sys.path.insert(0,__import__('os').environ['PILOTO'])
from cena import *
P2=S+'p2/';a=sys.argv[sys.argv.index('--')+1:];n,tipo,am=a[0],a[1],int(a[2]);cod=n[:2]+'-'+n[2:];D=P2+f'saida/{cod}/';os.makedirs(D,exist_ok=True);G=P2+f'saida/{cod}-r2.glb';L=2.4 if n=='mj240' else 2.2
def gira(ob,ang):
    r=bpy.data.objects.new('gira',None);bpy.context.collection.objects.link(r)
    for o in ob:
        if o.parent is None:o.parent=r
    r.rotation_euler=(0,0,ang);bpy.context.view_layer.update();return r
if tipo=='ad':
    for nome,c in dict(a=P2+f'atual/{cod}.glb',b=P2+f'atual/p-{cod}.glb',c=G).items():
        limpa();ob,lo,hi=abre_glb(c);print('CAIXA',cod,nome,[round((h-l)*100,1) for l,h in zip(lo,hi)],'piso',round(lo[2],4),'triângulos',sum(len(p.vertices)-2 for o in ob if o.type=='MESH' for p in o.data.polygons));gira(ob,math.pi);luz_estudio();camera((-2.75,-2.75,1.75),(-.02,.0,.38),46);render(P2+f'ad-{n}-{nome}.jpg',1400,900,am)
elif tipo=='det':
    bpy.ops.wm.open_mainfile(filepath=P2+f'saida/{cod}-r2.blend');print('REABERTO',cod,[(o.name,[round(x*100,1) for x in o.dimensions]) for o in bpy.data.objects if o.type=='MESH'],[(i.name,tuple(i.size),bool(i.packed_file)) for i in bpy.data.images])
    r=bpy.data.objects[[o.name for o in bpy.data.objects if o.type=='EMPTY'][0]];r.rotation_euler=(0,0,math.pi);luz_estudio();h=L/2;w=.5 if n=='mj240' else .45
    camera((-h-.55,-w-.75,1.12),(-h+.42,-w+.22,.70),50);render(D+'detalhe-borda.jpg',1500,1000,am)
    mira((-.75,-1.35,1.55),(-.10,.02,.76),50);render(D+'detalhe-veio.jpg',1500,1000,am)
    mira((h+.95,-.75,1.02),(h-.02,.02,.72),50);render(D+'detalhe-corte.jpg',1500,1000,am)
    mira((-h-.75,-1.25,.62),(-h+.52,-.02,.30),50);render(D+'detalhe-pe.jpg',1500,1000,am)
elif tipo=='erp':
    limpa();ob,_,_=abre_glb(G);gira(ob,math.pi)
    def plano(nm,v,cor,r):
        me=bpy.data.meshes.new(nm);me.from_pydata(v,[],[(0,1,2,3)]);o=bpy.data.objects.new(nm,me);bpy.context.collection.objects.link(o);m=bpy.data.materials.new(nm);m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*cor,1);b.inputs['Roughness'].default_value=r;me.materials.append(m)
    plano('piso',[(-12,-12,0),(12,-12,0),(12,12,0),(-12,12,0)],(.74,.72,.69),.55);d=Vector((.62,.785,0)).normalized();c=d*2.6;t=Vector((-d.y,d.x,0))*12;plano('parede',[tuple(c-t),tuple(c+t),tuple(c+t+Vector((0,0,8))),tuple(c-t+Vector((0,0,8)))],(.83,.82,.80),.95)
    W=bpy.data.worlds.new('w');bpy.context.scene.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[1].default_value=.55;area((-3.6,-1.2,3.4),(0,0,.4),(2.6,2.6),190,(1,.98,.95));area((1.5,-3.5,2.8),(0,0,.4),(2,2),60,(.97,.98,1));camera((-3.35,-3.15,1.80),(-.05,.05,.70),47);render(D+'estudio-erp.jpg',1600,2000,am,.55)
elif tipo=='sala':
    from ambiente import *   # cena com cadeira de terceiro, fora do repositório
    limpa();ob,_,_=abre_glb(G);gira(ob,math.pi);sala(.761,objs=((.10,.05),(.47,-.02),(.27,.12)) if n=='mj240' else ((-.12,.05),(.24,-.03),(.05,.13)),tapete=(3.6,2.7))
    if n=='mj240':
        c=aluma(True);J=[(x,-.70+d,r) for x,d,r in ((-.74,0,1.5),(-.02,.02,-1),(.72,-.02,2))];K=[(x,.70+d,180+r) for x,d,r in ((-.74,.01,-1),(-.02,-.02,1.5),(.72,.02,-2))];T=[(1.42,-.01,92)]
    else: c=aluma(False);J=[(x,-.66+d,r) for x,d,r in ((-.62,0,-1.5),(.02,-.02,1),(.66,.02,-2))];K=[(x,.66+d,180+r) for x,d,r in ((-.62,.0,1),(.02,.02,-1.5),(.66,-.02,2))];T=[]
    for x,y,r in J+K+T: por(c,x,y,math.radians(r))
    if n=='mj240': camera((-2.75,-3.05,1.62),(.05,.05,.58),37)
    else: camera((-2.55,-2.75,1.66),(.05,.05,.56),37)
    render(D+'sala.jpg' if am>=128 else P2+f't-sala-{n}.jpg',*((1800,1125) if am>=128 else (1200,750)),am,.42)
elif tipo=='giro':
    limpa();ob,_,_=abre_glb(G);luz_estudio();r=gira(ob,0);camera((-2.95,-2.9,1.75),(0,0,.38),44);os.makedirs(P2+f'giro-{n}',exist_ok=True);i0,i1=int(a[3]),int(a[4])
    for k in range(i0,i1): r.rotation_euler=(0,0,2*math.pi*k/72);bpy.context.view_layer.update();render(P2+f'giro-{n}/{k:03d}.jpg',960,608,am)
print('FIM',n,tipo)
