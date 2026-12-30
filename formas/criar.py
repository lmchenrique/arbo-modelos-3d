"""Formas da ArboREAL, estudos independentes dos códigos de fabricação. Blender 5.3."""
import os
from pathlib import Path
import bpy, bmesh, math, json, shutil
import numpy as np
from math import sin,cos,pi
from mathutils import Vector
root=Path(__file__).resolve().parent
if os.environ.get("ARBO_COMPLEMENTOS") == "1":
    root = root.parent / "complementos"
elif os.environ.get("ARBO_ORGANICOS") == "1":
    root = root.parent / "organicos"
for pasta in ('models','images','ifc'):
    (root/pasta).mkdir(exist_ok=True)

def material(nome,cor):
    m=bpy.data.materials.new(nome)
    m.use_nodes=True
    m.diffuse_color=(*cor,1)
    n=m.node_tree.nodes.get('Principled BSDF')
    n.inputs['Base Color'].default_value=(*cor,1)
    n.inputs['Roughness'].default_value=.43
    return m

def mesh(nome,loops,m,axis=0,loop=False):
    n=len(loops[0])
    verts=sum(loops,[])
    end=len(verts)-n
    faces=[list(reversed(range(n))),list(range(end,end+n))]
    if loop: faces=[]
    for k in range(0,len(verts) if loop else end,n):
        for i in range(n):
            a=k+i
            b=k+(i+1)%n
            faces.append([a,b,(b+n)%len(verts),(a+n)%len(verts)])
    data=bpy.data.meshes.new(nome)
    data.from_pydata(verts,[],faces)
    bm=bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    o=bpy.data.objects.new(nome,data)
    bpy.context.collection.objects.link(o)
    data.materials.append(m)
    uv=data.uv_layers.new()
    v=np.asarray(verts)
    norm=(v-v.min(axis=0))/np.maximum(.00001,np.ptp(v,axis=0))
    for f in data.polygons:
        flat=abs(f.normal.z)>.65
        for j in f.loop_indices:
            x,y,z=norm[data.loops[j].vertex_index]
            if flat: u,w=x,y*(.735 if radial else 1)
            else:
                u,w=(math.atan2(y-.5,x-.5)/(2*pi)+.5,.745+z*.25) if radial else ((x if abs(f.normal.y)>.6 else y),z)
                if axis: u,w=w,u
            uv.data[j].uv=(u,w)
    return o

def box(x,y,z,l,w,h,m=None):
    b=min(.003,l/8,w/8,h/8)
    path=[]
    for a,s,t in [(0,1,1),(pi/2,-1,1),(pi,-1,-1),(3*pi/2,1,-1)]:
        for i in range(5):
            path.append((x+s*(l/2-b)+b*cos(a+i*pi/8),y+t*(w/2-b)+b*sin(a+i*pi/8)))
    mesh('Montante' if m else 'Prancha', [[(u,v,k) for u,v in path] for k in [z,z+h]],m or wood,h>l)

def contour(k):
    pts=[]
    for i in range(112):
        a=i*pi/56
        r=1
        if k in ('tora','fatia','grampo'): r+=.043*sin(4*a)+.024*cos(9*a)+.008*sin(16*a)
        if k=='triangulo':r+=.112*cos(3*a+.7)
        if k=='trevo':r+=.25*cos(3*a)+.083*cos(5*a)+.023*sin(11*a)
        if k in ('gota','grao'): r+=.135*sin(3*a-.3)
        x,y=r*cos(a),r*sin(a)
        if k=='grao':y+=.42*cos(2*a)
        if k=='gota':y+=.32*x
        if k in ('ramo','raiz'):
            r=1+.39*cos(5*a+.4)+.14*sin(7*a)+.08*cos(14*a)
            if k=='ramo': r=1+.63*cos(4*a+.33)+.12*sin(7*a)
            x,y=r*cos(a),r*sin(a)
        if k=='veio':
            x*=1+.09*sin(3*a)
            y*=1+.12*sin(4*a-.43)+.03*cos(7*a)
        pts.append((x,y))
    profiles={'estreita':(.55,.78),'orla':(.67,.77),'linear':(.88,.94),'curvo':(.75,.85),'sulco':(.59,.84),'margem':(.54,.98)}
    if k in profiles:
        low,mid=profiles[k]
        pts=[]
        for i in range(61):
            u=i/60
            w=np.interp(u,[0,.19,.5,.72,1],[1,.88,mid,low,.87])
            pts.append((u,-w+.024*sin(17*u)+.008*cos(53*u)))
        pts+= [(u/60, .036*sin(u*.15) if k in ('estreita','orla') else 0) for u in reversed(range(61))]
    if k=='arco':pts=[(cos(i*pi/64),-sin(i*pi/64)) for i in range(65)]
    if k in ('amplo','natural','prancha'):
        pts=[(i/60,-.5+.035*sin(i*.14)+.02*cos(i*.38)) for i in range(61)]+[(i/60,.5+.024*cos(i*.25))for i in reversed(range(61))]
    p=np.asarray(pts)
    return (p-p.min(axis=0))/np.ptp(p,axis=0)-.5

def slab(k,levels,m=None):
    p=contour(k)
    mesh('Corpo', [[(x*l,y*w,z) for x,y in p] for z,l,w in levels],m or wood)

def leg(x,y,h):
    for s in (-1,1):
        r=.005
        mesh('Grampo', [[(x+s*d+r*cos(i*pi/8),y+r*sin(i*pi/8),z) for i in range(16)] for z,d in [(0,.009),(h,.038)]],steel)
    box(x,y,0,.028,.01,.009,steel)

def frame(x,h):
    depth=W*.69
    for y in [-depth/2,depth/2]:box(x,y,.025,.075,.025,h-.05,steel)
    for z in [0,h-.025]:box(x,0,z,.075,depth+.025,.025,steel)

def build(k):
    h=H-T
    if typ=='TP':
        shape={'anel':'fatia','bolacha':'disco','seixo':'triangulo'}.get(k,k)
        slab(shape,[(0,L-.006,W-.006),(.004,L,W),(H-.004,L,W),(H,L-.006,W-.006)])
    elif k=='tripe':
        slab('disco',[(h,L-.018,W-.018),(h+.012,L,W),(H-.006,L,W),(H,L-.008,W-.008)])
        for a in (0,2*pi/3,4*pi/3):
            x,y=.104*cos(a),.104*sin(a)
            mesh('Pe', [[(x+.012*cos(i*pi/12),y+.012*sin(i*pi/12),z) for i in range(24)] for z in [0,h]],steel)
    elif k=='veio':
        slab(k,[(h,L-.032,W-.032),(h+.06,L,W),(H-.005,L,W),(H-.0002,L-.008,W-.008)])
        slab('disco',[(0,.5,.5),(.02,.5,.5),(.04,.26,.26),(h,.33,.33)],steel)
        # Faixa decorativa, sem prescrever um recorte de fabricação.
        core=material('Cerne escuro',(.048,.017,.009))
        path=[]
        for i in range(37):
            u=i/36
            x=(u-.5)*L*.81
            y=.012*sin(21*u)+.004*sin(71*u)
            b=.046+.009*cos(23*u)
            path.append([(x,y-b,H-.001),(x,y+b,H-.001),(x,y+b,H),(x,y-b,H)])
        # A textura do veio fica numa leve recessão simulada.
        for row in path:
            for i in (2,3):
                x,y,z=row[i]; row[i]=(x,y,z)
        mesh('Veio',path,core)
    elif k=='tora':
        slab(k,[(.01,L*.92,W*.92),(H*.5,L,W),(H-.005,L*.98,W*.98),(H,L*.96,W*.96)])
        slab('disco',[(0,L*.7,W*.7),(.01,L*.7,W*.7)],steel)
    elif k=='ponte':
        box(0,0,h,L,W,T)
        for s in (-1,1):box(s*(L-T)/2,0,0,T,W,h)
    elif k=='semente':
        rings=[(0,L*.36,W*.36)]
        for j in range(1,25):
            a=j*pi/48
            r=.36+.64*sin(a)
            rings.append(((H-.004)*(1-cos(a)),L*r,W*r))
        slab(k,rings,steel)
        slab(k,[(H-.004,L,W),(H,L*.99,W*.99)])
    elif k=='dobra':
        R=.18
        path=[(-L/2,0,-L/2+T,0)]
        for i in range(25):
            a=i*pi/48
            x=-L/2+R
            z=H-R
            path.append((x-R*cos(a),z+R*sin(a),x-(R-T)*cos(a),z+(R-T)*sin(a)))
        path.append((L/2,H,L/2,h))
        mesh('Curva',[[(a,-W/2,b),(a,W/2,b),(c,W/2,d),(c,-W/2,d)] for a,b,c,d in path],wood)
        frame(-.6,h)
        frame(L/2-.48,h)
    elif k=='degrau':
        box(-.77,0,H-2*T,2.01,W,T)
        box(.825,0,h,1.90,W,T)
        box(L/2-T/2,0,0,T,W,h)
        box(L/2-.27-T,0,0,.54,W,T)
        frame(-1.52,H-2*T)
        frame(.07,H-2*T)
    elif k in ['caixa','cadeira']:
        box(0,0,.31,L-(2*T if k=='caixa' else 0),W,T)
        box(0,W/2-T/2,.42,L-(2*T if k=='caixa' else 0),T,H-.42)
        if k=='caixa':
            for s in (-1,1):box(s*(L-T)/2,0,0,T,W,H)
        else:
            box(0,0,0,L*.65,W*.72,.04,steel)
            box(0,0,.04,L*.4,W*.52,.27,steel)
            for s in (-1,1):box(s*.15,W/2-T/2,.31+T,.035,.026,.42-.31-T,steel)
    elif k=='canto':
        p=.67
        box(0,W/2-p/2,.34,L,p,T)
        box(-L/2+p/2,-p/2,.34,p,W-p,T)
        box(0,W/2-T/2,.405,L,T,H-.405)
        box((-L+T)/2,-T/2,.405,T,W-T,H-.405)
        for x in (-1.15,0,1.2):box(x,.965,0,T,.58,.34)
        for y in (-1,-.05):box(-1.165,y,0,.58,T,.34)
    else:
        slab('natural' if k=='larga' else k,[(h,L*.99,W*.99),(h+.009,L,W),(H-.004,L,W),(H,L-.008,W-.008)])
        if k in ('fatia','disco'):
            r=.43*min(L,W)
            slab('disco',[(0,r,r),(.02,r,r),(.04,r*.65,r*.65),(h,r*.8,r*.8)],steel)
        elif k in ('grampo','grao','gota','triangulo'):
            for x,y in [(-.27,.04),(.16,.225),(.17,-.19)]:
                if k=='triangulo':box(x*L,y*W,0,.09,.12,h,steel)
                else:leg(x*L,y*W,h)
        elif k in ('arco','trevo'):box(0,0,0,L*.48,W*.45,h,steel)
        else:
            for x in (-.335*L,.335*L):frame(x,h)

models=[]
for row in (root/'formas.txt').read_text().splitlines():
    slug,typ,k,l,w,h,t,pt,en,desc=row.split('|')
    l,w,h,t=[float(a) for a in [l,w,h,t]]
    L,W,H,T=[a/100 for a in [l,w,h,t]]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    radial=k in ('disco','dupla','feixe','fragmento','concha','anel','bolacha','raiz','ramo','semente','tora','fatia','grampo','trevo')
    texture='models/pequia-'+('tora' if radial else 'cerne')+'.jpg'
    shutil.copyfile(root.parent/texture,root/texture)
    steel=material('Grafite',(.026,.022,.019))
    wood=material('Pequia',(.43,.21,.08))
    tex=wood.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(root/texture))
    wood.node_tree.links.new(tex.outputs[0],wood.node_tree.nodes.get('Principled BSDF').inputs[0])
    if root.name=="organicos":
        import sys
        sys.path.insert(0,str(root))
        import volumes
        volumes.make(k,L,W,H,mesh,slab,box,wood,steel,material)
    else:
        build(k)
    files={ext:'models/'+slug+'.'+ext for ext in ['glb','obj','mtl','stl','blend','usdz']}
    files.update(texture=texture,studio='images/'+slug+'-studio.jpg',ambient='images/'+slug+'-ambient.jpg')
    def dest(ext):
        return str(root / files[ext])

    bpy.ops.export_scene.gltf(filepath=dest("glb"), export_format="GLB", export_yup=True)
    bpy.ops.wm.obj_export(filepath=dest("obj"), export_triangulated_mesh=True, path_mode="RELATIVE")
    bpy.ops.wm.stl_export(filepath=dest("stl"), global_scale=1000)
    bpy.ops.wm.usd_export(
        filepath=dest("usdz"),
        convert_orientation=True,
        export_global_up_selection="Y",
        convert_scene_units="METERS",
        export_textures_mode="NEW",
        relative_paths=True,
        overwrite_textures=True,
    )
    for image in bpy.data.images:
        if image.filepath:
            image.pack()
            image.filepath = "//" + Path(image.filepath).name
    bpy.ops.wm.save_as_mainfile(filepath=dest("blend"), compress=False, relative_remap=False)
    path = Path(dest("blend"))
    data = path.read_bytes()
    for private in [str(root / "models").encode(), str(Path.home()).encode()]:
        if len(private) > 3:
            data = data.replace(private, b"_" * len(private))
    for segment in [str(root / "models").encode()[i:] for i in range(1, len(str(root / "models")) - 8)]:
        if segment in data:
            data = data.replace(segment, b"_" * len(segment))
    path.write_bytes(data)
    models.append(dict(id=slug,name=pt,name_en=en,type=typ,standard_key='forma-'+k+'-livre-0-A',
        dimensions_cm=dict(length=l,width=w,height=h),thickness_cm=t or None,files=files,
        material='Pequiá ilustrativo',description=desc+'.',is_reference=True,sku=None,
        source_url='https://www.arboreal.com.br/modelos/#formas',
        specification=dict(family=k,cut='corte transversal' if radial else 'prancha',
            surface='forma de estudo',edge='contorno ilustrativo',assembly='base sem tampo' if typ=='BT' else 'estudo de volume' if root.name=='organicos' else 'tampo avulso, sem base' if typ=='TP' else 'apoios ilustrativos',footprint_m2_max=round(l*w/10000,4)),
        suggested_rooms={'BT':['sala de jantar'],'BL':['hall'],'ES':['sala de estar'],'GA':['sala de jantar'],'CO':['cozinha'],'TP':['hall','sala de estar'],'BA':['hall','sala de jantar'],'SO':['sala de estar'],'PO':['sala de estar'],'MJ':['sala de jantar'],'MC':['sala de estar'],'AP':['hall','sala de jantar']}[typ],
        design_context=['brasileiro contemporâneo','madeira maciça','natural']))
    print('PRONTO',slug,flush=True)
(root/'manifest.json').write_text(json.dumps(dict(version=1,models=models),ensure_ascii=False,indent=2))
