"""Estudos de composição a partir de vistas públicas. Unidades em metros."""
from math import cos,sin,pi
from random import Random
import bpy
from mathutils import Vector

def make(k,L,W,H,mesh,slab,box,wood,steel,material):
    dark=material("Cerne escuro",(.034,.012,.006))
    rng=Random(493+int(L*100))
    def ring(x,y,z,l,w,off=0,s=.04):
        return [(x+l*cos(a)*r,y+w*sin(a)*r,z)
                for i in range(48) for a in [pi*i/24]
                for r in [1+s*(cos(5*a+off)+.54*sin(9*a)+.24*cos(12*a))]]
    def log(rows,name='Tronco',mat=wood):
        mesh(name,[ring(*row) for row in rows],mat,1)
    def branch(points,mat=wood):
        direction=Vector(points[-1][:3])-Vector(points[0][:3])
        b=direction.cross(Vector((0,0,1))).normalized()
        c=direction.cross(b).normalized()
        path=[]
        # Amostrar a curva do ramo e variar o diâmetro ao longo da fibra.
        if k=='radicular':
            curve=[]
            for i in range(len(points)-1):
                p,q,r,s=[Vector(points[max(0,min(j,len(points)-1))]) for j in (i-1,i,i+1,i+2)]
                for step in range(3):
                    a=step/3
                    curve.append((q*2+(-p+r)*a+(2*p-5*q+4*r-s)*a*a+(-p+3*q-3*r+s)*a*a*a)*.5)
            points=curve+[points[-1]]
        for x,y,z,r in points:
            path.append([tuple(Vector((x,y,z))+r*(cos(a)*b+sin(a)*c)*(1+.11*cos(5*a+x)+.05*sin(8*a+y))) for a in [pi*j/9 for j in range(18)]])
        mesh('Ramo',path,mat)
    def section(x,y,z,w,h,roundness=.12):
        return [(x,y+w*cos(a)*(1+roundness*sin(3*a)),z+h*sin(a)) for a in [i*pi/24 for i in range(48)]]
    if k=='radicular':
        log([(0,0,z,L*r,W*r,1,.185) for z,r in [(0,.18),(.28*H,.21),(.74*H,.152),(.79*H,.125)]])
        for j in range(16 if L<2 else 22):
            a=2*pi*j/(16 if L<2 else 22)+rng.uniform(-.1,.1)
            scale=rng.uniform(.34,.52)
            h=rng.uniform(.35,.91)
            def point(d,q,z,r):
                return (L*scale*d*cos(a+q),W*scale*d*sin(a+q),z*H,r*H)
            curve=rng.uniform(-.28,.28)
            branch([point(.18,-curve,.45,.24),point(.42,curve,.49,.204),
                    point(.68,curve*.54,h*.8,.15),point(.90,-curve*.37,h,.082),
                    point(1,-curve*.58,min(1,h+.13),.064)])
            for flip in [-1,1]:
                tip=rng.uniform(.67,1.03)
                end=1 if flip>0 and j%2 else rng.uniform(.16,.94)
                branch([point(.48,curve*.74,.48,.151),point(.69,curve+flip*.14,.54,.118),
                        point(tip,curve+flip*.33,end,.061)])
    elif k=='forquilha':
        branch([(-2.25,0,.37,.28),(-1.65,.01,.34,.28),(0,-.1,.285,.26),(1.79,.07,.27,.245),(2.4,.09,.28,.255)])
        branch([(-1.97,0,.395,.24),(-2.2,-.15,.48,.224),(-2.61,-.43,.65,.19)])
        branch([(-1.9,0,.38,.23),(-2.28,.19,.31,.2),(-2.53,.31,.15,.165)])
        for x in [-1.89,1.96]:
            mesh('Apoio',[[(x+u,y,z) for _,u,z in section(0,0,.13,.127,.13,.04)] for y in (-.44,.44)],wood)
    elif k in ('meia','inteiro','cerne'):
        path=[]
        for j in range(37):
            u=j/36
            x=(u-.5)*L
            y=W*(.19*sin(5*u) if k=='meia' else .026*sin(7*u))
            w=W*(.45+.045*cos(7*u)+.012*sin(23*u))
            h=.14 if k=='meia' else H
            z=H-h
            if k=='meia':
                profile=[(x,y+w*cos(a),H-h*sin(a)) for a in [pi*i/24 for i in range(25)]]
            else:
                profile=[(x,y+w*f,z+h*g) for f,g in [(-.91,1),(-.98,.88),(-1,.55),(-.93,.25),(-.76,.07),(-.61,0),(.64,0),(.9,.15),(1,.43),(.99,.73),(.94,1)]]
            path.append(profile)
        mesh("Corpo",path,wood)
        if k=='meia':
            for x,y in [(-.84,.057),(.84,-.06)]:
                for sign in [-1,1]:
                    box(x,y+.078*sign,0,.02,.016,H-.083,steel)
                box(x,y,0,.02,.17,.012,steel)
        else:
            for sign in (-1,1):
                mesh("Cerne",[section(sign*x,0,H*.53,W*.154,H*.194,.21) for x in (L/2-.007,L/2+.0002)],dark)
    elif k=='recorte':
        path=[]
        for z,q in [(H-.1,.88),(H-.064,.964),(H-.005,1),(H,.99)]:
            path.append([(L*r*cos(a)*q,W*r*sin(a)*q,z) for a in [pi*j/65 for j in range(130)]
                         for r in [.5+.064*cos(3*a)+.088*sin(4*a)+.047*cos(7*a)+.017*sin(13*a)]])
        mesh("Borda",path,wood)
        for x in (-.38,.36):
            for y in (-.118,.108):log([(x,y,z,.023,.023,0,0) for z in (0,H-.092)],'Pe',steel)
    elif k=='disco':
        log([(0,0,0,.10,.09),(0,0,.29,.085,.094),(.012,0,.336,.125,.13)])
        slab('fatia',[(.327,L*.91,W*.92),(H-.004,L,W),(H,L-.005,W-.005)])
    elif k=='dupla':
        branch([(-.6,0,.25,.24),(0,.018,.19,.189),(.6,0,.27,.23)])
        for s in [-1,1]:
            log([(s*x,0,z,r,r*1.04,1.1*s,.07) for x,z,r in [(.53,0,.26),(.52,.36,.29),(.56,.69,.25),(.57,.75,.259)]])
    elif k in ('feixe','fragmento'):
        n=7 if k=='feixe' else 9
        for i in range(n):
            a=2*pi*i/n
            z=H if k=='feixe' else H*rng.uniform(.49,1)
            log([(L*r*cos(a),W*r*sin(a),b*z,L*c,W*c,a,.085) for r,b,c in [(.196,0,.163),(.23,.31,.139),(.281,.91,.126),(.29,1,.123)]],mat=dark if k=='fragmento' and i%3==0 else wood)
        if k=='feixe':log([(0,0,z,.144,.115) for z in (0,H)])
    elif k=='prisma':
        box(0,0,0,L,W,H)
        mesh("Veio",[[(x,y,z) for x,z in [(-.09,H),(-.057,H*.71),(-.04,H*.56),(-.042,H*.89),(-.013,H)]] for y in (-W/2-.0001,-W/2+.01)],dark)
    elif k=='encosto':
        profile=[(0,0),(.07,.31),(.24,.36),(.47,.32),(.61,.41),(.67,.61),(.88,1.23),(1.14,1.53),(1.24,1.55),(1.27,1.37),(1.14,1.16),(.94,.48),(.86,.12),(.72,0)]
        mesh("Poltrona", [[(x*(1-.03*cos(y*8)),y*(1-.09*z),z*(1+.065*sin(4*x)*y+.17*y*y)) for x,z in profile] for y in [W*(j/24-.5) for j in range(25)]],wood)
    elif k in ('cubas','concha'):
        if k=='cubas':
            # Duas aberturas reais, com paredes da base e borda de cada cuba.
            for side in (-1,1):
                x=side*.071
                rim=ring(x,0,H-.004,.060,.060,0,0)
                outline=[]
                for u,v,z in rim:
                    dx,dy=u-x,v
                    r=min((L/2*side-x)/dx if dx*side>0 else (-x+side*.00002)/dx if dx else 1e5,W/2/abs(dy) if dy else 1e5)
                    outline.append((x+r*dx,r*dy,z))
                mesh("Aro", [[(u,v,0),(u,v,z),(a,b,z),(a,b,0)] for (u,v,z),(a,b,_) in zip(rim,outline)],wood,loop=True)
            for x in (-.071,.071):
                log([(x,0,z,r,r,0,0) for r,z in [(.039,.012),(.053,.027),(.059,.064),(.064,.066),(.064,.069),(.057,.070),(.054,.050),(.049,.029),(.039,.019)]],"Cuba",steel)
        else:
            log([(0,0,H*z,L*r,W*r,.7,.026) for r,z in [(.23,0),(.28,.046),(.37,.33),(.46,.71),(.5,.98),(.49,1),(.47,.98),(.435,.72),(.35,.39),(.26,.19),(.165,.127)]])
    else:raise ValueError(k)
    # O contorno artístico ocupa a caixa externa publicada. Preservar piso e origem.
    verts=[v for obj in bpy.context.scene.objects if obj.type=='MESH' for v in obj.data.vertices]
    for a,size in enumerate([L,W,H]):
        lo=min(v.co[a] for v in verts)
        hi=max(v.co[a] for v in verts)
        for v in verts:v.co[a]=size*((v.co[a]-lo)/(hi-lo)-(.5 if a!=2 else 0))
    for obj in bpy.context.scene.objects:
        if obj.type=='MESH':obj.data.update()
