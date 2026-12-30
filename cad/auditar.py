"""Reabre os DWG por dois leitores, compara os vértices e as dimensões com os originais."""
import argparse
from gerar import modelos,tri
from pathlib import Path
import hashlib,json,subprocess
from tempfile import TemporaryDirectory
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import ezdxf
from ezdxf import bbox

def medir(job):
    folder,model,path,kind,exe,indep,hash_real=job
    raw=path.read_bytes()
    assert raw[:6]==b"AC1015" and hashlib.sha256(raw).hexdigest()==hash_real
    with TemporaryDirectory() as tmp:
        out=Path(tmp)/"volta.dxf"
        cmd=[exe,str(path),"-o",str(out)] if indep else [exe,"-o",str(out),str(path)]
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
        assert r.returncode==0 and out.exists(),(path,r.returncode,r.stderr[:350],r.stdout[:200])
        d=ezdxf.readfile(out)
    code=model['id']
    assert d.units==4,(code,kind,d.units)
    a=d.audit()
    assert not a.errors,(code,[e.message for e in a.errors][:2])
    l,w,h=[10*model['dimensions_cm'][k] for k in ('length','width','height')]
    ms=d.modelspace()
    result=dict(id=code,tipo=kind,leitor='libdxfrw' if indep else 'LibreDWG',ajustes=len(a.fixes))
    if kind=='3D':
        t,omitted=tri(folder/model['files']['stl'])
        assert all(e.dxf.layer.lower()=='arboreal_'+code for e in ms)
        v=np.array([[list(x) for x in e.wcs_vertices()][:3] for e in ms.query('3DFACE')])
        assert len(ms)==len(v) and v.shape==t.shape,(code,v.shape,t.shape)
        err=float(np.max(np.abs(t-v)))
        size=np.ptp(v,axis=(0,1))
        assert np.max(np.abs(size-[l,w,h]))<1 and abs(v[:,:,2].min())<0.01,(code,size,[l,w,h])
        result.update(faces=len(v),omitidas=omitted,mm=size.tolist())
    else:
        source=ezdxf.readfile(folder/model["files"]["dxf"]).modelspace()
        text=[e.dxf.text for e in ms.query("TEXT")]
        assert text[:-1]==[e.dxf.text for e in source.query("TEXT")] and text[-1].endswith('/'+code+'/'),(path,text)
        err=0.
        for layer,extent in [('PLANTA',(l,w)),('FRENTE',(l,h)),('LATERAL',(w,h))]:
            q='LWPOLYLINE[layer=="'+layer+'"]'
            got,expected=ms.query(q),source.query(q)
            assert len(got)==len(expected)>0,(path,layer,len(got),len(expected))
            for a,b in zip(got,expected):
                assert a.closed and len(a)==len(b)
                err=max(err,float(np.max(abs(np.array(a.get_points('xy'))-np.array(b.get_points('xy'))))))
            size=bbox.extents(got).size
            result[layer]=[size.x,size.y]
            assert np.max(np.abs(np.array([size.x,size.y])-extent))<1,(code,layer,size,extent)
    assert err<0.001,(path,err)
    result['erro_max_mm']=err
    return result

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("raiz",type=Path)
    ap.add_argument("--libdxfrw",help="Executável dwg2dxf independente do projeto LibreCAD")
    ap.add_argument("--saida",type=Path,required=True)
    args=ap.parse_args()
    catalog=json.loads((args.raiz/'catalogo.json').read_text())
    hashes={(x['id'],x['tipo']):x['sha256'] for x in catalog['arquivos']}
    tasks=[]
    for folder,m in modelos():
        for kind in ('2D','3D'):
            path=args.raiz/kind/(m['id']+'-'+kind.lower()+'.dwg')
            tasks.append((folder,m,path,kind,args.libdxfrw or 'dwg2dxf',bool(args.libdxfrw),hashes[m['id'],kind]))
    assert len(tasks)==len(hashes)==194
    with ProcessPoolExecutor(3) as pool:
        results=list(pool.map(medir,tasks))
    args.saida.write_text(json.dumps(results,indent=1))
    print(len(results),sum(x.get('faces',0) for x in results),sum(x.get('omitidas',0) for x in results),
        max(x['erro_max_mm'] for x in results),sum(x['ajustes'] for x in results))
if __name__=='__main__':main()
