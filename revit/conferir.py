"""Rebuild the offline BIM set from an authorized local mirror, without contacting the ERP."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import struct
from urllib.parse import urlsplit

import ifcopenshell as ifc
import ifcopenshell.geom as geom
from ifcopenshell.util.element import get_psets
from ifcopenshell.util.unit import calculate_unit_scale
from ifcopenshell import validate
import numpy as np

HOST = 'https://www.arboreal.com.br'
LICENSE = 'https://github.com/lmchenrique/arbo-modelos-3d/blob/main/RIGHTS.md'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def read_path(root, url, kind):
    check(url.startswith(HOST+'/modelos/arquivos/') and url.endswith('.'+kind), url)
    path = (root / urlsplit(url).path.lstrip('/')).resolve()
    check(path.is_relative_to(root) and path.is_file(), url)
    return path


def measure(pts, expected):
    check(len(pts)>0 and np.isfinite(pts).all(), 'empty or invalid mesh')
    error = np.max(np.abs(np.ptp(pts,axis=0) - expected))
    check(abs(pts[:,2].min()) <= 0.1 and error <= 0.5, 'floor or dimensions')
    return round(float(error), 6)


def checked_ifc(path, name, expected, url):
    doc = ifc.open(str(path))
    log = validate.json_logger()
    validate.validate(doc, log)
    check(not log.statements, name+' IFC schema error')
    check(doc.schema=='IFC4' and calculate_unit_scale(doc)==.001, name+' units')
    obj, = doc.by_type('IfcElement')
    props = get_psets(obj)['ArboREAL_Referencia']
    check(obj.is_a('IfcFurniture') and obj.Tag==name and props['Codigo']==name, name+' ID')
    check(props['Marca']=='ArboREAL' and props['Licenca']==LICENSE and props['Modelo']==url, name+' rights')
    check(np.allclose([props[k] for k in ['Comprimento','Largura','Altura']],expected,atol=.01,rtol=0), name+' properties')
    settings=geom.settings()
    settings.set('use-world-coords',True)
    settings.set('precision',1e-9)
    shape=geom.create_shape(settings,obj)
    verts=np.asarray(shape.geometry.verts).reshape(-1,3)*1000
    return dict(guid=obj.GlobalId,erro_ifc_mm=measure(verts,expected),triangulos_ifc=len(shape.geometry.faces)//3)


def checked_stl(data, expected):
    count, = struct.unpack_from('<I',data,80)
    check(0<count<=1000000 and len(data)==84+50*count, 'binary STL size')
    chunks=np.frombuffer(data,dtype=[('normal','<3f4'),('v','<f4',(3,3)),('end','<u2')],offset=84)
    points=chunks['v'].astype('float64')
    measure(points.reshape(-1,3),expected)
    area=np.linalg.norm(np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0]),axis=1)
    mask=area>1e-9
    kept=points[mask]
    n=len(kept)
    check(n>0, 'no valid faces')
    edges=np.linalg.norm(kept-np.roll(kept,1,1),axis=2)
    clean=data[:80]+struct.pack('<I',n)+chunks[mask].tobytes()
    return clean,dict(erro_stl_mm=measure(kept.reshape(-1,3),expected),
                      triangulos_stl=n,omitidos_stl=count-n,
                      menor_aresta_mm=round(float(edges.min()),6),
                      revisar_arestas=bool(edges.min()<.8))


def stage(root, out):
    models=json.loads((root/'modelos/catalogo.json').read_bytes())['itens']
    check(Counter(m['colecao'] for m in models)=={'fabrica':39,'referencia_visual':58},'Unexpected set')
    records=[]
    for folder in ('ifc','stl'):
        (out/folder).mkdir(parents=True,exist_ok=True)
    for m in sorted(models,key=lambda item:item['id']):
        name=m['id']
        check(re.fullmatch('[a-z0-9-]+',name) and m['url']==HOST+'/modelos/'+name+'/',name)
        expected=[round(float(m['medidas_cm'][k])*10,4) for k in ('comprimento','largura','altura')]
        stl=read_path(root,m['arquivos']['stl'],'stl').read_bytes()
        path=read_path(root,m['arquivos']['ifc'],'ifc')
        data=path.read_bytes()
        result=checked_ifc(path,name,expected,m['url'])
        mesh,details=checked_stl(stl,expected)
        (out/'ifc'/(name+'.ifc')).write_bytes(data)
        (out/'stl'/(name+'.stl')).write_bytes(mesh)
        records.append(dict(id=name,nome=m['nome'],url=m['url'],colecao=m['colecao'],mm=expected,
                            tipo=m['tipo'],ifc=m['arquivos']['ifc'],sha256_ifc=sha(data),bytes_ifc=len(data),
                            stl=m['arquivos']['stl'],sha256_stl_original=sha(stl),sha256_stl=sha(mesh),
                            **result,**details))
    for key in ('id','guid'):
        check(len({r[key] for r in records})==97,'duplicate '+key)
    index=dict(marca='ArboREAL',unidade='mm',eixos=['comprimento','largura','altura'],licenca=LICENSE,
               referencia=True,formato='IFC4',modelos=records)
    (out/'catalogo.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(len(records),'models, max error mm',max(max(r['erro_ifc_mm'],r['erro_stl_mm']) for r in records))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('public',type=Path)
    parser.add_argument('stage',type=Path)
    args=parser.parse_args()
    stage(args.public.resolve(),args.stage.resolve())
