"""Prepara malhas de referência locais para o conversor Ruby do SketchUp."""
from pathlib import Path
import argparse
import gzip
import hashlib
import json
import math
import re
import struct

BASE = Path(__file__).resolve().parent
REFS = "https://www.arboreal.com.br/modelos/"
TERMS = "https://github.com/lmchenrique/arbo-modelos-3d/blob/v1.2.0/sketchup/RIGHTS.md"
MANIFEST = "a47a56c6271c114b064336c4f1c9c92a0785adf5a074017015f04ac974284b65"
RIGHTS = "e727edce9fc37a8fdf4b0ae407fdd17131dfd3c82786adfe4d6ee1b084e14f8a"
MESH_TERMS = "a255485885cb39af2e0a136ff2639efc517cefe9ecce8133af655d7ff30ad6fe"
METADATA = "84c4eb62f2922c0ed69fb1eeb5dc4366a12f045b2ec1d2ebdc9779c1bae83c14"
SMOOTH_COSINE = math.cos(math.radians(32))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unit(a, b, c):
    x, y, z = [q-p for p,q in zip(a,b)]
    i, j, k = [q-p for p,q in zip(a,c)]
    n = (y*k-z*j, z*i-x*k, x*j-y*i)
    size = math.sqrt(sum(u*u for u in n))
    check(size > 0., "Pontos colineares")
    return [u / size for u in n]


def triangles(coords, indices):
    """Índices de base 1. O sinal negativo suaviza apenas arestas pouco inclinadas."""
    edges = {}
    tris = []
    dropped = 0
    for k in range(0,len(indices),3):
        tri = indices[k:k+3]
        check(len(tri) == 3, "Contagem incorreta")
        if len(set(tri)) < 3:
            dropped += 1
            continue
        normal = unit(*[coords[i] for i in tri])
        for a,b in zip(tri,tri[1:]+tri[:1]):
            check((a,b) not in edges, "Aresta repetida")
            edges[a,b] = normal
        tris.append(tri)
    check(set(indices) == set(range(len(coords))), "Pontos ausentes na malha")
    polys = []
    for tri in tris:
        values = []
        for a,b in zip(tri,tri[1:]+tri[:1]):
            check((b,a) in edges,"Superfície aberta")
            cosine = sum(x*y for x,y in zip(edges[a,b],edges[b,a]))
            values.append(-(a+1) if cosine >= SMOOTH_COSINE else a+1)
        polys.append(values)
    return polys, dropped


def parts(data):
    magic,version,total,offset,kind = struct.unpack_from("<4sIII4s", data)
    check((magic,version,total,kind)==(b"glTF",2,len(data),b"JSON"),"Cabeçalho")
    scene = json.loads(data[20:20+offset])
    binary = data[28+offset:]
    check(struct.unpack_from("<I4s",data,20+offset)==(len(binary),b"BIN\0"),"Bloco BIN")
    check(len(scene["buffers"]) == 1 and "uri" not in scene["buffers"][0],"Buffer externo")
    check(not scene.get("skins") and not scene.get("animations"),"Cena não estática")
    order = scene["scenes"][scene["scene"]]["nodes"]
    check(sorted(order)==list(range(len(scene["nodes"]))),"Hierarquia não suportada")

    def read(key, position):
        a = scene["accessors"][key]
        v = scene["bufferViews"][a["bufferView"]]
        check(v["buffer"] == 0 and not a.get("normalized") and "sparse" not in a, "Atributo")
        fmt = "<3f" if position else "<H"
        typ = ("VEC3",5126) if position else ("SCALAR",5123)
        check((a["type"],a["componentType"]) == typ,"Formato desconhecido")
        size = struct.calcsize(fmt)
        check(v.get("byteStride",size)==size,"Stride inesperado")
        shift = a.get("byteOffset",0)
        length = a["count"]*size
        check(shift+length <= v["byteLength"],"Extensão")
        off = v.get("byteOffset",0)+shift
        return list(struct.iter_unpack(fmt,binary[off:off+length]))

    for node_index in order:
        n = scene["nodes"][node_index]
        check(set(n)<= {"name","translation","mesh"},"Transformação não suportada")
        dx,dy,dz = n.get("translation",[0,0,0])
        mesh = scene["meshes"][n["mesh"]]
        for p in mesh["primitives"]:
            check(p.get("mode",4)==4 and "targets" not in p,"Primitiva")
            mat = scene["materials"][p["material"]]["name"]
            check(mat in ("Pequia","Grafite"),"Material desconhecido")
            pos = read(p["attributes"]["POSITION"],True)
            remap, unique = [], {}
            for x,y,z in pos:
                # Metros, Y para cima -> milímetros, Z para cima. Rotação positiva em X.
                xyz = ((x+dx)*1000., -(z+dz)*1000., (y+dy)*1000.)
                check(all(math.isfinite(i) for i in xyz),"Ponto não finito")
                remap.append(unique.setdefault(xyz,len(unique)))
            idx = [i[0] for i in read(p["indices"],False)] if "indices" in p else list(range(len(pos)))
            coords = list(unique)
            faces, omitted = triangles(coords, [remap[i] for i in idx])
            yield {"nome":n["name"], "material":mat, "pontos_mm":coords,
                   "poligonos":faces, "omitidos":omitted}


def prepare(repo, out):
    meta = (repo/"manifest.json").read_bytes()
    rights = (repo/"RIGHTS.md").read_bytes()
    check(sha(meta)==MANIFEST and sha(rights)==RIGHTS,"Edição do manifesto ou direitos divergente")
    terms = (BASE/"RIGHTS.md").read_bytes()
    check(sha(terms) == MESH_TERMS, "Licença do conversor divergente")
    records = (repo/"metadata.jsonl").read_bytes()
    check(sha(records) == METADATA, "Edição dos metadados divergente")
    records = [json.loads(line) for line in records.splitlines()]
    by_id = {r["id"]:r for r in records}
    check(len(records)==len(by_id)==39,"Identificadores dos metadados")
    data = json.loads(meta)
    check(data["brand"]=="ArboREAL" and data["scope"]=="design_reference" and
          data["origin"]=="floor_center", "Autoria ou escopo do catálogo")
    check(data["units"]["glb"]=="m" and data["up_axis"]["glb"]=="Y","Convenção de eixos")
    checksums = {name:checksum for checksum,name in
                 (s.split(None,1) for s in (repo/"SHA256SUMS").read_text().splitlines())}
    models = data["models"]
    check(len(models)==len({m["id"] for m in models})==39,"Quantidade de modelos")
    check(not out.exists() or not any(out.iterdir()), "Use uma pasta de saída vazia")
    (out/"malhas").mkdir(parents=True)
    (out/"RIGHTS.md").write_bytes(terms)
    catalog = []
    for m in models:
        code = m["id"]
        check(re.fullmatch(r"[a-z]+-[0-9]+",code) and m["is_reference"] and not m["sku"],code)
        key = f"models/{code}.glb"
        check(m["files"]["glb"]==key,"Nome do arquivo")
        raw = (repo/key).read_bytes()
        r = by_id[code]
        check(sha(raw)==checksums[key]==r["sha256"],"GLB divergente em "+code)
        check(r["brand"]=="ArboREAL" and r["is_reference"] and r["unit"]=="m" and
              r["up_axis"]=="Y" and r["origin"]=="floor_center" and r["file"]==key and
              r["source_url"]==m["source_url"] and r["dimensions_cm"]==m["dimensions_cm"] and
              r["license"]=="see RIGHTS.md" and r["wood"]==m["material"] and
              r["name"]==m["name"],"Origem ou escopo divergente em "+code)
        groups = list(parts(raw))
        omitted = sum(g["omitidos"] for g in groups)
        check(omitted==(32 if code=="ap-120" else 0),"Faces omitidas em "+code)
        encoded = json.dumps(groups,ensure_ascii=False,separators=(",",":")).encode()
        compressed = gzip.compress(encoded,compresslevel=9,mtime=0)
        path = "malhas/"+code+".json.gz"
        (out/path).write_bytes(compressed)
        row = {"id":code,"nome":m["name"],"madeira":m["material"],"url":REFS+code+"/",
               "credito":f"ArboREAL, {code}, {m['source_url']}","licenca":TERMS,
               "glb_sha256":sha(raw),"glb_origem":REFS+"arquivos/"+key,
               "medidas_mm":[10*m["dimensions_cm"][k] for k in ("length","width","height")],
               "arquivo":path,"sha256":sha(compressed),"partes":len(groups),
               "faces":sum(len(g["poligonos"]) for g in groups),"omitidos":omitted}
        catalog.append(row)
    (out/"modelos.json").write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(len(catalog),"modelos",sum(m["partes"] for m in catalog),"partes",
          sum(m["faces"] for m in catalog),"triângulos válidos")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fonte",type=Path,required=True)
    parser.add_argument("--saida",type=Path,required=True)
    args = parser.parse_args()
    prepare(args.fonte,args.saida)
