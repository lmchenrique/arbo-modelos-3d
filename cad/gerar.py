"""Gera pares DWG de referência a partir dos DXF e STL versionados. Nenhum CAD de fabricação."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
import subprocess, sys, json, hashlib, os
import numpy as np
import ezdxf
from ezdxf import bbox
from ezdxf.enums import TextEntityAlignment
from ezdxf.math import Vec3

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.arboreal.com.br/modelos/"
FACET = np.dtype([("normal", "<f4", (3,)), ("v", "<f4", (3, 3)), ("attr", "<u2")])

def modelos():
    for part in ("", "formas", "complementos", "organicos"):
        folder = ROOT / part
        for m in json.loads((folder/"manifest.json").read_text())["models"]:
            yield folder, m

def tri(f):
    faces = np.fromfile(f, dtype=FACET, offset=84)["v"].astype(float)
    if not np.isfinite(faces).all() or len(faces) != int.from_bytes(f.read_bytes()[80:84], "little"):
        raise ValueError(f)
    # Evitar faces colapsadas. Não alteramos a posição das demais.
    area2 = np.linalg.norm(np.cross(faces[:,1]-faces[:,0], faces[:,2]-faces[:,0]),axis=1)
    return faces[area2 > 1e-8], int((area2 <= 1e-8).sum())

def perfil_cad(doc, path):
    """DXF intermediário R2000 de geometria, com as duas folhas e seus vínculos.

    Não há materiais nem estilos de impressão personalizados nesta biblioteca.
    A conversão de materiais criados por padrão pelo ezdxf deixa referências
    sem dono em alguns leitores. Preservar só os diretórios de grupos e folhas.
    """
    import re
    root = doc.rootdict
    keep = {root.dxf.handle, root["ACAD_LAYOUT"].dxf.handle, root["ACAD_GROUP"].dxf.handle}
    layouts = {value.dxf.handle for _, value in root["ACAD_LAYOUT"].items()}
    if len(layouts) != 2 or doc.dxfversion != "AC1015":
        raise ValueError("São esperadas somente as folhas Model e Layout1")
    doc.saveas(path)
    text=path.read_text(encoding="cp1252")
    pre,objects=text.split("\nOBJECTS\n")
    # O grupo 390 aponta para o estilo de plotagem removido.
    defs,entity_data=pre.split("\nENTITIES\n")
    defs=defs.replace("390\n"+root["ACAD_PLOTSTYLENAME"].get("Normal").dxf.handle+"\n","")
    pre=defs+"\nENTITIES\n"+entity_data
    output=[]
    for entry in re.split(r"(?m)^  0\n", objects):
        if entry.startswith(("ENDSEC\n","EOF\n")) or not entry:
            output.append(entry)
            continue
        key=re.search(r"(?m)^  5\n([0-9A-F]+)\n",entry)[1]
        if key not in (keep | layouts):
            continue
        if key==root.dxf.handle:
            entry=re.sub(r"(?m)^  3\n[^\n]+\n350\n([0-9A-F]+)\n",
                         lambda m:m[0] if m[1] in keep else "", entry)
        elif "{ACAD_REACTORS" not in entry:
            entry=re.sub(r"(?m)^330\n[0-9A-F]+\n",
                         lambda m:"102\n{ACAD_REACTORS\n"+m[0]+"102\n}\n"+m[0],entry,count=1)
        output.append(entry)
    path.write_text(pre+"\nOBJECTS\n"+"  0\n".join(output),encoding="cp1252",newline="\n")


def detalhes(m):
    return dict(nome=m['name'],nome_en=m['name_en'],categoria=m['type'],
                dimensoes_mm={k:round(v*10,3) for k,v in m['dimensions_cm'].items()},
                colecao='estudo' if m.get('collection')=='reference_shapes' else 'padrao',
                aviso=m['description'])

def criar(folder, m, modo, saida):
    code = m["id"]
    url = BASE + code + "/"
    layer = "ArboREAL_"+code
    doc = ezdxf.new("R2000", units=4)
    doc.header["$DIMSTYLE"]="Standard"
    doc.header["$MEASUREMENT"]=1
    space = doc.modelspace()
    desc = {"id":code, "tipo":modo, "origem":url, **detalhes(m)}
    if modo == "2D":
        src = ezdxf.readfile(folder/m["files"]["dxf"])
        for name in ["PLANTA","FRENTE","LATERAL","LEGENDA"]:
            doc.layers.add(name,color=src.layers.get(name).color)
        for e in src.modelspace():
            if e.dxftype() not in {"LWPOLYLINE","TEXT"}:
                raise ValueError(e)
            space.add_foreign_entity(e)
        box = bbox.extents(space)
        space.add_text(url, height=19, dxfattribs={"layer":"LEGENDA"}).set_placement(
            (0,box.extmax.y+60),align=TextEntityAlignment.MIDDLE_CENTER)
        box = bbox.extents(space)
        lo,hi=box.extmin,box.extmax
    else:
        doc.layers.add(layer, color=32)
        mesh, desc["degeneradas_omitidas"] = tri(folder/m["files"]["stl"])
        desc["faces"] = len(mesh)
        for face in mesh:
            space.add_3dface(face, dxfattribs={"layer":layer})
        lo,hi=Vec3(mesh.min((0,1))), Vec3(mesh.max((0,1)))
    space.dxf.extmin, space.dxf.extmax=lo,hi
    doc.set_modelspace_vport(height=max(hi.x-lo.x,hi.y-lo.y)*1.24, center=((lo.x+hi.x)/2,(lo.y+hi.y)/2))
    filename = code+"-"+modo.lower()+".dwg"
    with TemporaryDirectory() as tmp:
        perfil_cad(doc, Path(tmp)/"fonte.dxf")
        proc = subprocess.run(["dxf2dwg","--as","r2000","-o",filename,"fonte.dxf"],cwd=tmp,
                              capture_output=True,text=True,check=True)
        if proc.stderr:
            print(code,modo,proc.stderr.strip(),file=sys.stderr)
        data = (Path(tmp)/filename).read_bytes()
    if not data.startswith(b"AC1015") or b"/Users/" in data or b"/private/tmp/" in data:
        raise ValueError(code)
    dst=saida/modo/filename
    dst.write_bytes(data)
    desc.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),
                arquivo=BASE+"arquivos/dwg/"+modo+"/"+filename)
    return desc

if __name__ == "__main__":
    out=Path(sys.argv[1]).resolve()
    items=list(modelos())
    if len(set(m['id'] for _,m in items))!=len(items) or len(items)!=97:
        raise ValueError("Confira a versão dos manifestos")
    for modo in ["2D","3D"]:
        (out/modo).mkdir(parents=True,exist_ok=True)
    jobs=[(folder,m,modo,out) for folder,m in items for modo in ("2D","3D")]
    with ThreadPoolExecutor(int(os.getenv("CAD_THREADS","3"))) as pool:
        result=list(pool.map(lambda job: criar(*job),jobs))
    (out/"catalogo.json").write_text(json.dumps(dict(marca="ArboREAL",unidade="mm",versao="AC1015",
        uso="Referência para projeto de interiores. Sem autorização de fabricação.",
        direitos="https://github.com/lmchenrique/arbo-modelos-3d/blob/main/RIGHTS.md",arquivos=result),
        ensure_ascii=False,indent=2)+"\n")
