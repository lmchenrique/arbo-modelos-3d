import sys;sys.path.insert(0,__import__('os').environ['PILOTO'])
from cena import *
limpa();n,lo,hi=abre_glb(S+'saida/curva-270-e8310.glb')
def M(n,cor,r,ruido=0,esc=8):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*cor,1);b.inputs['Roughness'].default_value=r
    if ruido:
        no=t.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=esc;no.inputs['Detail'].default_value=8;co=t.nodes.new('ShaderNodeTexCoord');t.links.new(co.outputs['Object'],no.inputs['Vector']);mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*[c*(1-ruido) for c in cor],1);mx.inputs[7].default_value=(*[min(1,c*(1+ruido)) for c in cor],1);t.links.new(no.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[2],b.inputs['Base Color'])
        bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.12;bu.inputs['Distance'].default_value=.01;t.links.new(no.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal'])
    return m
def cx(n,c,d,m,bev=.0,seg=3,sub=0,rot=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=(0,0,rot));o=bpy.context.object;o.name=n;o.scale=d;bpy.ops.object.transform_apply(location=False,rotation=False);o.data.materials.append(m)
    if bev: b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;o.data.shade_smooth()
    if sub: s=o.modifiers.new('s','SUBSURF');s.levels=sub;s.render_levels=sub
    return o
piso=M('piso',(.36,.34,.315),.38,.16,1.6);par=M('parede',(.68,.655,.62),.95,.04,3);tec=M('tecido',(.34,.32,.29),.95,.10,260);pr=M('preto',(.018,.018,.018),.45);tap=M('tapete',(.40,.375,.34),1,.14,180);bra=M('branco',(.86,.84,.80),.7)
cx('piso',(0,0,-.05),(14,14,.1),piso);cx('fundo',(0,2.75,1.6),(14,.1,3.2),par);cx('lado',(3.9,-1,1.6),(.1,8,3.2),par);cx('teto',(0,-1,3.25),(14,9,.1),bra);cx('tapete',(-.05,0,.006),(3.7,2.7,.012),tap,.005)
def cadeira(x,y,r):
    p=bpy.data.objects.new('cadeira',None);bpy.context.collection.objects.link(p);L=[]
    L.append(cx('assento',(0,0,.44),(.47,.47,.085),tec,.035,6));e=cx('encosto',(0,-.215,.68),(.46,.055,.42),tec,.026,6);e.rotation_euler=(math.radians(-9),0,0);e.location=(0,-.235,.67);L.append(e)
    for a in (-1,1):
        for b in (-1,1): L.append(cx('pe',(a*.205,b*.195,.20),(.022,.022,.40),pr,.003,2))
        L.append(cx('hs',(a*.17,-.222,.50),(.02,.018,.20),pr,.003,2))
    for o in L:o.parent=p
    p.location=(x,y,0);p.rotation_euler=(0,0,r)
# cadeiras do lado de fora da casca em cada ponto
for x in (-.42,.22,.86): cadeira(x,-.80+.03*(x>.5),0);cadeira(x,.74-.05*(x>.5),math.pi)
cadeira(1.62,-.02,math.pi/2)
# objetos: vaso e tigelas
def revol(nome,perf,m,loc):
    v=[];f=[];N=48
    for r,z in perf:
        for k in range(N): a=2*math.pi*k/N;v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(len(perf)-1):
        for k in range(N): f.append((i*N+k,i*N+(k+1)%N,(i+1)*N+(k+1)%N,(i+1)*N+k))
    me=bpy.data.meshes.new(nome);me.from_pydata(v,[],f);me.materials.append(m);me.shade_smooth();o=bpy.data.objects.new(nome,me);o.location=loc;bpy.context.collection.objects.link(o)
revol('vaso',[(0,0)]+[(.05+.047*math.sin(min(1,t/.8)*math.pi*.82)**.8*(1 if t<.8 else 1)-(.012 if t>.97 else 0),t*.23) for t in [k/28 for k in range(29)]]+[(.028,.215),(0,.19)],bra,(.12,.04,.771));revol('tigela',[(0,0),(.05,0),(.10,.03),(.135,.065),(.128,.065),(.09,.032),(0,.012)],pr,(.50,-.03,.771))
W=bpy.data.worlds.new('w');bpy.context.scene.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[1].default_value=.22
area((-5.2,-1.2,1.9),(0,.2,.7),(2.4,2.0),150,(1,.975,.94));area((0,-4.6,2.9),(0,0,.5),(4,1.6),16,(.94,.97,1));area((.2,.1,3.1),(.2,.1,0),(2.0,.35),22,(1,.93,.84))
bpy.context.scene.camera=None;camera((-3.2,-3.35,1.45),(.08,.05,.60),38);render(S+'saida/sala.jpg',1800,1125,128,.35)

