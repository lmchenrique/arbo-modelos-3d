"""Write isolated IFC and pyRevit bundles to a staging directory. No uploads."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent
BASE = 'https://img.arboreal.com.br/arbo-arch/bim-97-v1/'
BUTTON = 'ArboREAL.extension/ArboREAL.tab/Acervo.panel/Familias.pushbutton/'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def compact(d):
    return (json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode()


def archive(folder,kind,entries):
    entries['RIGHTS.md']=(ROOT.parent/'RIGHTS.md').read_bytes()
    entries['SHA256SUMS']=''.join(sha(b)+'  '+k+'\n' for k,b in sorted(entries.items())).encode()
    path=folder/kind
    with zipfile.ZipFile(path,'w') as z:
        for k,buf in sorted(entries.items()):
            info=zipfile.ZipInfo(k,date_time=(2026,12,30,0,0,0))
            info.external_attr=0o100644<<16
            z.writestr(info,buf,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None or set(z.namelist())!=set(entries) or any(
                z.read(k)!=b for k,b in entries.items()):
            raise ValueError('Archive verification failed')
    return dict(url=BASE+kind,sha256=sha(path.read_bytes()),bytes=path.stat().st_size)


def package(stage,out):
    data=json.loads((stage/'catalogo.json').read_bytes())
    models=data['modelos']
    if len(set(m['id'] for m in models))!=97 or len(models)!=97:
        raise ValueError('Expected 97 distinct models')
    out.mkdir(exist_ok=True)
    files={'README.md':(ROOT/'IFC.md').read_bytes(),'catalogo.json':compact(data)}
    plugin={'README.md':(ROOT/'README.md').read_bytes(), BUTTON+'script.py':(ROOT/'script.py').read_bytes(),
            BUTTON+'dados/catalogo.json':compact(data)}
    for m in models:
        for ext,archive_files,prefix in [('stl',plugin,BUTTON+'dados/'),('ifc',files,'')]:
            rel=ext+'/'+m['id']+'.'+ext
            buf=(stage/rel).read_bytes()
            if sha(buf)!=m['sha256_'+ext]:
                raise ValueError('Digest mismatch for '+rel)
            archive_files[prefix+rel]=buf
    data['pacote_ifc4']=archive(out,'arboreal-ifc4-97.zip',files)
    data['extensao_experimental']=archive(out,'arboreal-pyrevit-97.zip',plugin)
    data['familias_rfa_incluidas']=False
    data['teste_no_revit']=False
    data['guia']='https://github.com/lmchenrique/arbo-modelos-3d/tree/v1.8.0/revit'
    (out/'catalogo-bim.json').write_bytes(compact(data))
    print(data['pacote_ifc4'],data['extensao_experimental'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    package(args.stage,args.output)
