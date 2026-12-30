"""Gera IFC4 e valida EXPRESS, unidades, escala e número de faces de cada forma."""
import json, sys
import os
from pathlib import Path
root=Path(__file__).resolve().parent
if os.environ.get("ARBO_COMPLEMENTOS") == "1":
    root = root.parent / "complementos"
elif os.environ.get("ARBO_ORGANICOS") == "1":
    root = root.parent / "organicos"
sys.path.insert(0,str(root.parent/'bim'))
import exportar as e
e.CATEGORIES.update(BT='Base de tampo',BL='Bloco',ES='Escultura',CO='Comedouro',GA='Gamela',PO='Poltrona',SO='Sofá',TP='Tampo de madeira')
rows=[]
for m in json.loads((root/'manifest.json').read_text())['models']:
    k=m['id']
    f=m['files']
    glb=(root/f['glb']).read_bytes()
    parts=list(e.read_parts(glb))
    with e.Image.open(root/f['texture']) as image:
        rgb=[v/255 for v in e.ImageStat.Stat(image.convert('RGB')).mean]
    path=root/'ifc'/(k+'.ifc')
    e.export(path,m,parts,e.digest(glb),rgb)
    result=e.verify(path,m,parts,express=True)
    assert result['triangulos_reconstruidos']==result['triangulos_ifc']
    rows.append(dict(id=k,arquivo='ifc/'+path.name,sha256=e.digest(path.read_bytes()),
                     bytes=path.stat().st_size,glb_sha256=e.digest(glb),**result))
    print(k,result['erro_maximo_mm'],flush=True)
(root/'catalogo-ifc-formas.json').write_text(json.dumps(dict(esquema='IFC4',unidade='mm',modelos=rows),indent=2))
