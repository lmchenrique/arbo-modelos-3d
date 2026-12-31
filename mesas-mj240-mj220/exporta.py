import sys;sys.path.insert(0,__import__('os').environ['PILOTO']+'/p2')
from mesa2 import *
from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:];n=a[0];oq=a[1];cod=n[:2]+'-'+n[2:]
FONTE={'mj240':'prancha de 230 x 100 cm fotografada na fábrica','mj220':'mesa de 220 x 90 cm fotografada na fábrica'}[n]
def raiz(obs):
    e=ESP[n];r=bpy.data.objects.new(e['nome'],None);bpy.context.collection.objects.link(r);r['credito']='ArboREAL';r['modelo']=cod;r['madeira']='Pequiá, veio de '+FONTE;r['uso']='Referência de projeto. Sem direito de fabricação.'
    for o in obs:o.parent=r
    return r
limpa()
if oq=='glb':
    o=objeto(n,4096,passo=1.,ncas=7);p=pes(n)
    for i in bpy.data.images:
        if 'normal' in i.name or 'orm' in i.name: i.scale(2048,1024);i.pack()
    raiz([o]+p);bpy.ops.export_scene.gltf(filepath=P2+f'saida/{cod}-r2.glb',export_format='GLB',export_image_format='JPEG',export_image_quality=86,export_yup=True,export_apply=True,export_extras=True,export_tangents=False)
elif oq=='blend':
    import mesa2
    o=objeto(n,4096,passo=.5,ncas=12);p=pes(n);raiz([o]+p)
    for i in list(bpy.data.images):
        t=i.name.split('-')[0];i.filepath=P2+f'{t}-{n}-8192.jpg';i.reload();i.pack();i.filepath=f'//texturas/{t}-{cod}-8k.jpg';i.name=f'{t}-{cod}-8k.jpg'
    s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.length_unit='CENTIMETERS';bpy.ops.wm.save_as_mainfile(filepath=P2+f'saida/{cod}-r2.blend',compress=True,relative_remap=False)
else:
    o=objeto(n,4096,passo=2.,ncas=5);p=pes(n);G=[]
    for x in [o]+p:
        me=x.data;me.calc_loop_triangles();v=np.array([tuple(q.co) for q in me.vertices]);uv=np.zeros(len(me.loops)*2,'f4');me.uv_layers.active.data.foreach_get('uv',uv) if me.uv_layers else None;uv=uv.reshape(-1,2);vivo={tuple(sorted(e.vertices)):e.use_edge_sharp for e in me.edges}
        L=[f'{len(v)} {len(me.loop_triangles)}']+[' '.join(f'{c:.7f}' for c in q) for q in v]
        for t in me.loop_triangles:
            vs,ls=t.vertices,t.loops;m=me.polygons[t.polygon_index].material_index if x is o else 2;s=[int(not vivo.get(tuple(sorted((vs[j],vs[(j+1)%3]))),False)) for j in range(3)];L.append(f'{m} 3 '+' '.join(f'{vs[j]} {uv[ls[j]][0]:.6f} {uv[ls[j]][1]:.6f} {s[j]}' for j in range(3)))
        G.append('\n'.join(L))
    open(P2+f'saida/{cod}.geo','w').write(f'{len(G)}\n'+'\n'.join(G))
print('FEITO',n,oq)
