"""Mesa de tampo reto ou com casca + dois pés U. Texturas de placa.py; medidas do padrão de fábrica."""
import sys;sys.path.insert(0,__import__('os').environ['PILOTO'])
import cena;from cena import *
import bmesh
P2=S+'p2/'
ESP={'mj240':dict(L=2.40,W=1.00,T=.06,H=.76,rec=.47,nome='Mesa de jantar MJ-240',mad='Pequiá com brancal MJ-240'),'mj220':dict(L=2.20,W=.90,T=.06,H=.76,rec=.43,nome='Mesa de jantar MJ-220',mad='Pequiá MJ-220')}
class PCHIP:
    def __init__(s,x,y): s.x=np.array(x,float);s.y=np.array(y,float);h=np.diff(s.x);d=np.diff(s.y)/h;m=np.r_[d[0],[0 if a*b<=0 else 2*a*b/(a+b) for a,b in zip(d[:-1],d[1:])],d[-1]];s.m=m
    def __call__(s,q):
        q=np.clip(q,s.x[0],s.x[-1]);i=np.clip(np.searchsorted(s.x,q,side='right')-1,0,len(s.x)-2);h=s.x[i+1]-s.x[i];t=(q-s.x[i])/h;return (2*t**3-3*t*t+1)*s.y[i]+(t**3-2*t*t+t)*h*s.m[i]+(-2*t**3+3*t*t)*s.y[i+1]+(t**3-t*t)*h*s.m[i+1]
def contornos():
    t=open(P2+'placa.py').read();a=t.index('_c=lambda');b=t.index('# até onde');g=dict(PI=PCHIP,np=np);exec(t[a:b],g);return g['CONT']
def lum(n,larg,reg):
    i=img(P2+f'cor-{n}-4096.png');a=np.empty(len(i.pixels),'f4');i.pixels.foreach_get(a);a=a.reshape(i.size[1],i.size[0],-1)[::-1,:,:3].mean(-1);return a
def material(n,larg,nome,fator=1.):
    m=mat.__wrapped__(nome) if hasattr(mat,'__wrapped__') else None
    m=bpy.data.materials.new(nome);m.use_nodes=True;t=m.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');N=t.nodes.new;K=t.links.new;c=N('ShaderNodeTexImage');c.image=img(P2+f'cor-{n}-{larg}.png')
    if fator<1: x=N('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(fator,fator*.93,fator*.86,1);K(c.outputs[0],x.inputs[6]);K(x.outputs[2],b.inputs['Base Color'])
    else: K(c.outputs[0],b.inputs['Base Color'])
    o=N('ShaderNodeTexImage');o.image=img(P2+f'orm-{n}-{larg}.png',False);sp=N('ShaderNodeSeparateColor');K(o.outputs[0],sp.inputs[0]);K(sp.outputs[1],b.inputs['Roughness']);q=N('ShaderNodeTexImage');q.image=img(P2+f'normal-{n}-{larg}.png',False);nm=N('ShaderNodeNormalMap');K(q.outputs[0],nm.inputs[1]);K(nm.outputs[0],b.inputs['Normal']);b.inputs['Metallic'].default_value=0;b.inputs['IOR'].default_value=1.45;m.use_backface_culling=True;return m
def tampo(n,larg=4096,passo=1.,ncas=7,relevo=1.):
    e=ESP[n];A=json.load(open(P2+f'atlas-{n}-4096.json'));L,W,T=A['L'],A['W'],A['T'];pc=A['pc'];R=A['reg'];casca=n=='mj240';LA,HA=A['larg'],A['larg']//2
    r=.2;xs=np.r_[0,.06,.2,.7,np.linspace(.7,L-.7,int(round((L-1.4)/passo))+1)[1:-1],L-.7,L-.2,L-.06,L];ins=np.zeros(len(xs));ins[[0,-1]]=.2;ins[[1,-2]]=.06;nx=len(xs)
    ux=lambda x:(x-A['x0'])*pc/LA;vt=lambda y:(R['topo'][0]+(y-R['topo'][2])*pc)/HA;vb=lambda l,t:(R[f'borda{l}'][0]+np.clip(t,.03,.97)*R[f'borda{l}'][1])/HA
    xt=xs.clip(.25,L-.25);U=ux(xt);faixas=[]   # cada faixa: (Y,Z,V,mat) com linhas ao longo de x
    if casca:
        C=contornos();F0,F1,E0,E1=(C[k](xs) for k in('F0','F1','E0','E1'));f=lambda a:np.convolve(np.pad(a,3,'edge'),np.ones(7)/7,'valid') if passo<=1 else a
        B0=F0+np.interp(xs,[0,L],[5.7,3.8]);B1=F1-6.1;Lm=lum(n,larg,R);t=np.linspace(0,1,ncas);Y=[];
        def lado(l,F,E,B):
            sg=-1 if l==0 else 1;tt=t[None];y=F[:,None]*(1-tt)+B[:,None]*tt;z=.55*(1-tt)+T*tt+0*y;bul=1.0*4*tt*(1-tt)*(1-.25*tt);d=T-.55;h=abs(F-B)[:,None];q=np.hypot(d,h);y=y+sg*bul*d/q;z=z+bul*h/q
            iv=np.clip((vb(l,tt)*HA).astype(int),0,HA-1);iu=np.clip((U*LA).astype(int),0,LA-1)[:,None];k=5;lo=np.mean([Lm[np.clip(iv+a,0,HA-1),np.clip(iu+b,0,LA-1)] for a in (-4,0,4) for b in (-6,0,6)],0);rel=np.clip((lo-lo.mean())/(lo.std()+1e-6),-2,2)*.13*relevo*np.sin(np.pi*tt).clip(0,1)**.5*((tt>0)&(tt<1));y=y+sg*rel*d/q;z=(z+rel*h/q).clip(.4,T);z[:,-1]=T;z[:,0]=.55;return y,z,np.tile(vb(l,t),(nx,1))
        y0,z0,v0=lado(0,F0,E0,B0);y1,z1,v1=lado(1,F1,E1,B1);dE0=np.maximum(E0,F0+.5);dE1=np.minimum(E1,F1-.5)
        yt=np.stack([F0,F0*.45+dE0*.55,dE0,dE0+.5,dE1-.5,dE1,F1*.45+dE1*.55,F1],1);zt=np.tile([.55,.18,.03,0,0,.03,.18,.55],(nx,1)).astype(float)
        vtm=vt(np.stack([np.minimum(F0+.45,dE0),yt[:,1],yt[:,2],yt[:,3],yt[:,4],yt[:,5],yt[:,6],np.maximum(F1-.45,dE1)],1));cy=.5*(yt.min()+yt.max());larg_=yt.max()-yt.min()
        faixas=[(yt,zt,vtm,0,0),(y1,z1,v1,0,0),(np.stack([B1,B1-.6,B0+.6,B0],1),np.full((nx,4),T),None,1,0),(y0[:,::-1],z0[:,::-1],v0[:,::-1],0,0)]
    else:
        o=np.ones((nx,1));Yt=np.array([[0,.06,.2,.7,W-.7,W-.2,W-.06,W]])*o;Zt=np.array([[.2,.06,0,0,0,0,.06,.2]])*o;cy=W/2;larg_=W;zz=np.array([[.2,.6,T-.6,T-.2]])*o
        faixas=[(Yt,Zt,vt(Yt.clip(.5,W-.5)),0,0),(W*o*np.ones((1,4)),zz,vb(1,zz/T),0,0),(np.array([[W,W-.06,W-.2,W-.7,.7,.2,.06,0]])*o,np.array([[T-.2,T-.06,T,T,T,T,T-.06,T-.2]])*o,None,1,0),(0*o*np.ones((1,4)),zz[:,::-1],vb(0,zz[:,::-1]/T),0,0)]
    sx,sy,sz=e['L']/L,e['W']/larg_,e['T']/T;V=[];UV=[];Fc=[];Mt=[];anel=[];cz=T/2
    def pos(y,z,i=ins):   # recuo nas pontas arredonda a quina do corte
        i=i[:,None];return np.where(y>cy,y-i,y+i),np.where(z>cz,z-i,z+i)
    k=0
    for y,z,v,mt,_ in faixas:
        a,b=y.shape;yy,zz=pos(y,z);p=np.stack([np.tile(xs[:,None],b),yy,zz],-1);u=np.tile(U[:,None],b)
        if v is None: u=np.tile(ux(L-xt)[:,None],b);v=vt(y.clip(6.5,W-6.5) if casca else y.clip(.5,W-.5))
        V.append(p.reshape(-1,3));UV.append(np.stack([u,v],-1).reshape(-1,2));i=np.arange(a*b).reshape(a,b)+k;Fc+=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4).tolist();Mt+=[mt]*((a-1)*(b-1));anel.append(p[:,:-1]);k+=a*b
    an=np.concatenate(anel,1)   # contorno fechado da seção em cada x
    for j,c in ((0,0),(1,nx-1)):
        q=an[c];rf=R[f'fim{j}'];V.append(q);w=np.stack([(rf[2]+(q[:,1].clip(.4,W-.4)+2)*pc)/LA,(rf[0]+(q[:,2]/T).clip(.06,.94)*rf[1])/HA],-1);UV.append(w);ii=list(range(k,k+len(q)));Fc.append(ii if j==0 else ii[::-1]);Mt.append(0);k+=len(q)
    V=np.vstack(V);UV=np.vstack(UV);V=np.stack([(V[:,0]-L/2)*sx,-(V[:,1]-cy)*sy,e['H']-V[:,2]*sz],-1)
    return e,V,UV,Fc,Mt
def objeto(n,larg=4096,**k):
    e,V,UV,Fc,Mt=tampo(n,larg,**k);me=bpy.data.meshes.new('Tampo');me.from_pydata(V.tolist(),[],Fc);lay=me.uv_layers.new(name='UVMap');ix=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',ix);w=UV[ix].copy();w[:,1]=1-w[:,1];lay.data.foreach_set('uv',w.ravel().astype('f4'))
    me.materials.append(material(n,larg,e['mad']));me.materials.append(material(n,larg,e['mad']+' · fundo',.72));me.polygons.foreach_set('material_index',np.array(Mt,'i4'));bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.dissolve_degenerate(bm,dist=1e-6,edges=bm.edges);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    ab=sum(len(x.link_faces)!=2 for x in bm.edges);vol=bm.calc_volume();bm.to_mesh(me);bm.free();o=bpy.data.objects.new('Tampo',me);bpy.context.collection.objects.link(o);me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(48))
    s_=me.attributes['sharp_edge'] if 'sharp_edge' in me.attributes else me.attributes.new('sharp_edge','BOOLEAN','EDGE');mp={tuple(sorted(x.vertices)):x.index for x in me.edges}
    for p in me.polygons:
        if p.loop_total>4:
            for a in p.edge_keys: s_.data[mp[tuple(sorted(a))]].value=True
    print('TAMPO',n,'faces',len(me.polygons),'abertas',ab,'volume m³',round(vol,4),'dim cm',[round(x*100,2) for x in o.dimensions]);return o
def grafite():
    m=bpy.data.materials.new('Aço pintado grafite');m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(.030,.031,.033,1);b.inputs['Roughness'].default_value=.44;b.inputs['Metallic'].default_value=0;m.use_backface_culling=True;return m
def pes(n,mt=None,larg=.40):
    e=ESP[n];mt=mt or grafite();h=e['H']-e['T'];r=[]
    for j,sg in enumerate((-1,1)):
        a=sg*(e['L']/2-e['rec']);b=a-sg*.07;x0,x1=min(a,b),max(a,b);w=larg/2;t=.03;pol=[(-w,h),(-w,0),(w,0),(w,h),(w-t,h),(w-t,t),(-w+t,t),(-w+t,h)];v=[(x,p,q) for x in (x0,x1) for p,q in pol];q=[(0,1,6,7),(1,2,5,6),(2,3,4,5)];f=[c[::-1] for c in q]+[tuple(8+i for i in c) for c in q]+[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)]
        me=bpy.data.meshes.new('Pé U 70x30');me.from_pydata(v,[],f);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);ed=[x for x in bm.edges if len(x.link_faces)==2 and x.calc_face_angle()>1];bmesh.ops.bevel(bm,geom=ed,offset=.003,segments=3,profile=.5,affect='EDGES');bm.to_mesh(me);print('PE abertas',sum(len(x.link_faces)!=2 for x in bm.edges));bm.free();me.materials.append(mt);me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(40));o=bpy.data.objects.new(f'Pé U 70x30 {j+1}',me);bpy.context.collection.objects.link(o);r.append(o)
    return r
