"""Exporta e confere os modelos de referência da ArboREAL sem chamadas de rede."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import tempfile
import uuid
import zipfile
from pathlib import Path

import ifcopenshell as ifc
import ifcopenshell.geom as geom
import ifcopenshell.validate as validation
from ifcopenshell.util.unit import calculate_unit_scale
import numpy as np
from PIL import Image, ImageStat

DIR = Path(__file__).resolve().parent
URL = "https://www.arboreal.com.br/modelos/"
TERMS = "https://github.com/lmchenrique/arbo-modelos-3d/blob/main/RIGHTS.md"
CATEGORIES = {"MJ": "Mesa de jantar", "MC": "Mesa de centro", "ML": "Mesa lateral",
              "BA": "Banco", "AP": "Aparador"}
TOL_MM = 0.01
VERSION = "2026-12-30"
ZIP = "arboreal-ifc-39.zip"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def dimensions(model):
    return np.array([model["dimensions_cm"][k] for k in ("length", "width", "height")]) * 10.


def read_parts(data):
    """Leitor deliberadamente restrito aos GLBs estáticos do acervo, em metros."""
    magic, version, size, n, tag = struct.unpack_from("<4sIII4s", data)
    check((magic, version, size, tag) == (b"glTF", 2, len(data), b"JSON"), "Cabeçalho GLB")
    doc = json.loads(data[20:20+n])
    binary = data[28+n:]
    check(struct.unpack_from("<I4s", data, 20+n) == (len(binary), b"BIN\0"), "Bloco BIN")
    check(len(doc["buffers"]) == 1 and "uri" not in doc["buffers"][0], "Buffer externo")
    check(not doc.get("animations") and not doc.get("skins"), "GLB animado")
    order = doc["scenes"][doc["scene"]]["nodes"]
    check(sorted(order) == list(range(len(doc["nodes"]))), "Hierarquia desconhecida")

    def read(key, width):
        a = doc["accessors"][key]
        v = doc["bufferViews"][a["bufferView"]]
        check(a["type"] == {1: "SCALAR", 3: "VEC3"}[width], "Dimensão do atributo")
        check(not a.get("normalized") and "sparse" not in a and not v["buffer"], "Atributo")
        dtype = np.dtype({5121:"u1", 5123:"<u2", 5125:"<u4", 5126:"<f4"}[a["componentType"]])
        check(v.get("byteStride", width * dtype.itemsize) == width * dtype.itemsize, "Stride")
        offset = a.get("byteOffset", 0)
        check(offset + a["count"] * width * dtype.itemsize <= v["byteLength"], "Extensão")
        return np.frombuffer(binary, dtype=dtype, count=a["count"] * width,
                             offset=v.get("byteOffset", 0) + offset).reshape(-1, width)

    for i in order:
        node = doc["nodes"][i]
        check(set(node) <= {"mesh", "name", "translation"}, "Transformação não suportada")
        mesh = doc["meshes"][node["mesh"]]
        for p in mesh["primitives"]:
            check(p.get("mode", 4) == 4 and "targets" not in p, "Malha não triangular")
            mat = doc["materials"][p["material"]]
            pos = read(p["attributes"]["POSITION"], 3).astype(float)
            pos += np.array(node.get("translation", [0., 0., 0.]))
            # Rotação rígida de +90° em X. GLB Y para cima, IFC Z para cima.
            pos = pos[:, [0, 2, 1]] * [1000., -1000., 1000.]
            check(np.isfinite(pos).all(), "Vértice não finito")
            # Unifica posições coincidentes nas costuras de normais e UV.
            vertices, rev = np.unique(pos, axis=0, return_inverse=True)
            indices = read(p["indices"], 1).reshape(-1, 3)
            faces = rev.reshape(-1)[indices]
            a, b, c = vertices[faces].transpose(1, 0, 2)
            area2 = np.linalg.norm(np.cross(b-a, c-a), axis=1)
            # Só se excluem faces de área exatamente zero com posições repetidas.
            omitted = int(np.count_nonzero(area2 == 0.))
            if omitted:
                check(all(len(set(f)) < 3 for f in faces[area2 == 0.]), "Face colinear")
                faces = faces[area2 > 0.]
                check(len(np.unique(faces)) == len(vertices), "Vértice isolado")
            volume6 = np.sum(a * np.cross(b, c))
            check(volume6 > 0, "Volume orientado inválido")
            directed = set()
            for a, b, c in faces.tolist():
                directed.update(((a,b), (b,c), (c,a)))
            check(len(directed) == len(faces)*3 and all((b,a) in directed for a,b in directed),
                  f"Componente aberto em {node['name']}")
            yield node["name"], mat, vertices, faces, omitted


def export(path, model, parts, source_sha, wood_rgb):
    """Um IfcFurniture por arquivo, com componentes e cores da referência."""
    f = ifc.file(schema="IFC4")
    new = f.create_entity
    code = model["id"]
    url = URL + code + "/"
    name = f"{model['name']} ({code})"
    category = CATEGORIES[model["type"]]
    enum = "TABLE" if model["type"] in ("MJ", "MC", "ML") else "USERDEFINED"

    def root(cls, key, **values):
        guid = ifc.guid.compress(uuid.uuid5(uuid.NAMESPACE_URL, url + "#" + key).hex)
        return new(cls, GlobalId=guid, **values)

    header = f.header.file_name
    header.name = path.name
    header.time_stamp = VERSION + "T00:00:00"
    header.author = header.organization = ("ArboREAL",)
    header.originating_system = "ArboREAL | Arbo Arch"
    f.header.file_description.description = ("ArboREAL - Furniture reference (IFC4)",)

    units = new("IfcUnitAssignment", Units=[
        new("IfcSIUnit", UnitType="LENGTHUNIT", Prefix="MILLI", Name="METRE"),
        new("IfcSIUnit", UnitType="AREAUNIT", Name="SQUARE_METRE"),
        new("IfcSIUnit", UnitType="VOLUMEUNIT", Name="CUBIC_METRE"),
        new("IfcSIUnit", UnitType="PLANEANGLEUNIT", Name="RADIAN")])
    axis = new("IfcAxis2Placement3D", Location=new("IfcCartesianPoint", (0., 0., 0.)))
    context = new("IfcGeometricRepresentationContext", ContextType="Model",
                  CoordinateSpaceDimension=3, Precision=0.000001, WorldCoordinateSystem=axis)
    body = new("IfcGeometricRepresentationSubContext", ContextIdentifier="Body",
               ContextType="Model", ParentContext=context, TargetView="MODEL_VIEW")
    parent = root("IfcProject", "project", Name="ArboREAL | " + code,
                  RepresentationContexts=[context], UnitsInContext=units)
    placement = None
    for cls, label in (("IfcSite", "Referência"), ("IfcBuilding", "Arbo Arch"),
                       ("IfcBuildingStorey", "Piso")):
        placement = new("IfcLocalPlacement", PlacementRelTo=placement, RelativePlacement=axis)
        child = root(cls, cls, Name=label, ObjectPlacement=placement, CompositionType="ELEMENT")
        root("IfcRelAggregates", "aggregate-" + cls, RelatingObject=parent, RelatedObjects=[child])
        parent = child
    parent.Elevation = 0.

    styles = {}
    materials = []
    items = []
    for label, mat, vertices, faces, omitted in parts:
        key = mat["name"]
        check(key in ("Pequia", "Grafite", "Cerne escuro"), "Material desconhecido")
        if key not in styles:
            if key == "Pequia":
                rgb = wood_rgb
                mat_name = model["material"]
            else:
                linear = mat["pbrMetallicRoughness"]["baseColorFactor"][:3]
                rgb = [1.055*x**(1/2.4)-.055 if x>.0031308 else x*12.92 for x in linear]
                mat_name = key
            colour = new("IfcColourRgb", mat_name, *[round(float(c),6) for c in rgb])
            shading = new("IfcSurfaceStyleShading", SurfaceColour=colour, Transparency=0.)
            styles[key] = new("IfcSurfaceStyle", Name=mat_name, Side="BOTH", Styles=[shading])
            materials.append(new("IfcMaterialConstituent", Name=mat_name,
                                 Material=new("IfcMaterial", Name=mat_name)))
        points = new("IfcCartesianPointList3D", CoordList=vertices.tolist())
        item = new("IfcTriangulatedFaceSet", Coordinates=points, Closed=True,
                   CoordIndex=(faces+1).tolist())
        new("IfcStyledItem", Item=item, Styles=[styles[key]], Name=label)
        items.append(item)
    rep = new("IfcShapeRepresentation", ContextOfItems=body, RepresentationIdentifier="Body",
              RepresentationType="Tessellation", Items=items)
    shape = new("IfcProductDefinitionShape", Representations=[rep])
    furniture = root("IfcFurniture", "product", Name=name, Description=model["description"],
                     ObjectType=category, Tag=code, Representation=shape, PredefinedType=enum,
                     ObjectPlacement=new("IfcLocalPlacement", placement, axis))
    root("IfcRelContainedInSpatialStructure", "contained", RelatedElements=[furniture],
         RelatingStructure=parent)
    constituents = new("IfcMaterialConstituentSet", Name=code, MaterialConstituents=materials)
    root("IfcRelAssociatesMaterial", "material", RelatedObjects=[furniture],
         RelatingMaterial=constituents)

    def pset(key, values):
        props = [new("IfcPropertySingleValue", Name=k, NominalValue=new(t, v)) for k,t,v in values]
        return root("IfcPropertySet", key, Name=key, HasProperties=props)

    brand = pset("Pset_ManufacturerTypeInformation", [
        ("Manufacturer","IfcLabel","ArboREAL"), ("ModelReference","IfcLabel",code),
        ("ModelLabel","IfcLabel",model["name"])])
    kind = root("IfcFurnitureType", "type", Name=name, ElementType=category, Tag=code,
                AssemblyPlace="NOTDEFINED", PredefinedType=enum, HasPropertySets=[brand])
    root("IfcRelDefinesByType", "type-link", RelatedObjects=[furniture], RelatingType=kind)
    props = [
        ("Marca","IfcLabel","ArboREAL"), ("Codigo","IfcIdentifier",code),
        ("Referencia","IfcBoolean",True), ("Madeira","IfcLabel",model["material"]),
        ("Modelo","IfcText",url), ("Catalogo","IfcText",model["source_url"]),
        ("Credito","IfcText","ArboREAL, " + code + ", " + model["source_url"]),
        ("Licenca","IfcText",TERMS), ("SHA256_GLB","IfcIdentifier",source_sha),
        ("Uso","IfcText","Referência para interiores e visualização com crédito. "
         "Sem autorização para venda do arquivo ou fabricação comercial."),
    ]
    if model.get("thickness_cm") is not None:
        props.append(("Espessura","IfcLengthMeasure",float(model["thickness_cm"]*10)))
    props.extend((key, "IfcLengthMeasure", float(value)) for key, value in
                 zip(("Comprimento","Largura","Altura"), dimensions(model)))
    for k, key in (("cut","Corte"), ("edge","Borda"), ("surface","Superficie")):
        v = model["specification"].get(k)
        if v:
            props.append((key, "IfcLabel", v))
    root("IfcRelDefinesByProperties", "properties", RelatedObjects=[furniture],
         RelatingPropertyDefinition=pset("ArboREAL_Referencia", props))
    f.write(str(path))


def verify(path, model, parts, express=False):
    """Reabre o arquivo, confere os dados STEP e mede a malha reconstruída."""
    f = ifc.open(str(path))
    logger = validation.json_logger()
    validation.validate(f, logger, express_rules=express)
    check(not logger.statements, str([s['message'][-700:] for s in logger.statements[:3]]))
    check(f.schema == "IFC4" and calculate_unit_scale(f) == .001, "Esquema ou unidade")
    furniture, = f.by_type("IfcFurniture")
    check(furniture.Tag == model["id"], "Código")
    values = {p.Name:p.NominalValue.wrappedValue
              for p in furniture.IsDefinedBy[0].RelatingPropertyDefinition.HasProperties}
    check(values["Marca"] == "ArboREAL" and values["Codigo"] == model["id"] and
          values["Licenca"] == TERMS and values["Catalogo"] == model["source_url"], "Atribuição")
    expected = dimensions(model)
    check(np.array_equal([values[k] for k in ("Comprimento","Largura","Altura")],expected),
          "Propriedades de dimensão")
    rep, = furniture.Representation.Representations
    check(len(rep.Items) == len(parts), "Número de partes")
    for item,(label,mat,v,faces,_) in zip(rep.Items,parts):
        check(item.Closed and item.StyledByItem[0].Name == label, "Parte ou estilo")
        check(np.allclose(item.Coordinates.CoordList, v, atol=1e-8, rtol=0), "Posições STEP")
        check(np.array_equal(item.CoordIndex, faces+1), "Triângulos STEP")
    settings = geom.settings()
    settings.set("use-world-coords", True)
    settings.set("precision", 1e-9)  # Em metros, como o contexto IFC de 1e-6 mm.
    shape = geom.create_shape(settings, furniture)
    coords = np.array(shape.geometry.verts).reshape(-1,3) * 1000.
    size = np.ptp(coords, axis=0)
    error = float(np.max(np.abs(size-expected)))
    check(error <= TOL_MM, f"Dimensões {size} x {expected}")
    check(abs(coords[:,2].min()) <= TOL_MM, "Apoio fora do piso")
    return {"guid":furniture.GlobalId, "medidas_ifc_mm":size.round(6).tolist(),
            "erro_maximo_mm":round(error,6), "z_minimo_mm":round(float(coords[:,2].min()),6),
            "partes":len(parts), "triangulos_ifc":sum(len(p[3]) for p in parts),
            "triangulos_reconstruidos":len(shape.geometry.faces)//3,
            "triangulos_area_zero_omitidos":sum(p[4] for p in parts)}


def generate(repo, site, stage):
    """Cruza o pacote-fonte com a cópia do site, se fornecida, antes de exportar."""
    checks = {
        "manifest.json":"a47a56c6271c114b064336c4f1c9c92a0785adf5a074017015f04ac974284b65",
        "RIGHTS.md":"e727edce9fc37a8fdf4b0ae407fdd17131dfd3c82786adfe4d6ee1b084e14f8a",
    }
    for line in (repo/"SHA256SUMS").read_text().splitlines():
        sha, key = line.split(None, 1)
        check(checks.get(key,sha) == sha, "Hash divergente em " + key)
        checks[key] = sha

    def source(key):
        data = (repo/key).read_bytes()
        check(digest(data) == checks[key], "SHA-256 de origem divergente em " + key)
        if site:
            check((site/"arquivos"/key).read_bytes() == data, "Cópia diferente no site em " + key)
        return data

    manifest = source("manifest.json")
    models = json.loads(manifest)["models"]
    check(len(models) == len({m["id"] for m in models}) == 39, "Conjunto de referências")
    (stage/"RIGHTS.md").write_bytes(source("RIGHTS.md"))
    (stage/"ifc").mkdir()
    rows = []
    for m in models:
        code = m["id"]
        check(re.fullmatch(r"[a-z]+-[0-9]+", code) and m["is_reference"] and not m["sku"],
              f"Identificador de referência {code}")
        source_glb = m["files"]["glb"]
        texture = m["files"]["texture"]
        check(source_glb == f"models/{code}.glb" and re.fullmatch(r"models/[a-z-]+\.jpg", texture),
              f"Arquivos de origem {code}")
        glb = source(source_glb)
        source(texture)
        if site:
            page = json.loads((site/code/"modelo.json").read_text(encoding="utf-8"))
            check(page["id"] == code and page["url"] == URL + code + "/" and
                  page["nome"] == m["name"] and page["material"] == m["material"] and
                  page["espessura_cm"] == m["thickness_cm"] and
                  page["arquivos"]["glb"] == URL + "arquivos/" + source_glb and
                  np.array_equal([page["medidas_cm"][k]*10 for k in ("comprimento","largura","altura")],
                                 dimensions(m)), f"Dados divergentes na página {code}")
        parts = list(read_parts(glb))
        check(sum(p[4] for p in parts) == (32 if code == "ap-120" else 0),
              "Quantidade inesperada de faces sem área em " + code)
        with Image.open(repo/texture) as image:
            rgb = [v/255 for v in ImageStat.Stat(image.convert("RGB")).mean]
        filename = "ifc/" + code + ".ifc"
        dest = stage/filename
        export(dest, m, parts, digest(glb), rgb)
        result = verify(dest, m, parts, express=True)
        check(result["triangulos_reconstruidos"] == result["triangulos_ifc"],
              "Contagem após reconstrução em " + code)
        data = dest.read_bytes()
        row = {"id":code, "nome":m["name"], "nome_en":m["name_en"], "tipo":m["type"],
               "url":URL+code+"/", "catalogo":m["source_url"], "referencia":True,
               "madeira":m["material"], "medidas_mm":dimensions(m).astype(int).tolist(),
               "arquivo":filename, "bytes":len(data), "sha256":digest(data),
               "glb_origem":URL+"arquivos/"+source_glb, "glb_sha256":digest(glb), **result}
        rows.append(row)
        print(f"{code:12} {result['partes']:2} partes, {result['triangulos_ifc']:5} faces, "
              f"erro máximo {result['erro_maximo_mm']:.6f} mm", flush=True)

    check(len(set(m["guid"] for m in rows)) == len(rows), "GUID repetido")
    catalog = {
        "marca":"ArboREAL", "versao":VERSION, "esquema":"IFC4", "entidade":"IfcFurniture",
        "unidade":"mm", "eixos":["comprimento","largura","altura"], "vertical":"Z",
        "licenca":"RIGHTS.md", "licenca_url":TERMS, "manifest_sha256":digest(manifest),
        "validacao":{"motor":"IfcOpenShell " + ifc.version, "express":True,
                     "leitura_geometrica":True, "tolerancia_mm":TOL_MM, "revit_testado":False,
                     "erro_maximo_mm":max(m["erro_maximo_mm"] for m in rows)},
        "total":len(rows), "modelos":rows,
    }
    (stage/"catalogo-ifc.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2)
                                          + "\n", encoding="utf-8")
    if site:
        print("Verificadas as 39 páginas e suas fontes instaladas.")
    print("Total",len(rows), "partes",sum(m["partes"] for m in rows),
          "triângulos",sum(m["triangulos_ifc"] for m in rows), catalog["validacao"])


def package(stage):
    for name in ("README.md","exportar.py","requirements.txt"):
        (stage/name).write_bytes((DIR/name).read_bytes())
    entries = sorted(f.relative_to(stage).as_posix() for f in stage.rglob("*") if f.is_file())
    sums = "".join(f"{digest((stage/name).read_bytes())}  {name}\n" for name in entries)
    (stage/"SHA256SUMS").write_bytes(sums.encode())
    with zipfile.ZipFile(stage/ZIP, "w") as z:
        for name in entries + ["SHA256SUMS"]:
            info = zipfile.ZipInfo(name, (2026,12,30,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, (stage/name).read_bytes(), compress_type=zipfile.ZIP_DEFLATED,
                       compresslevel=9)
    with zipfile.ZipFile(stage/ZIP) as z:
        check(z.testzip() is None, "CRC do ZIP")
        for name in entries:
            check(z.read(name) == (stage/name).read_bytes(), "Conteúdo do ZIP")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fonte", type=Path, required=True, help="Raiz do acervo 3D")
    parser.add_argument("--site", type=Path, help="Cópia opcional de /modelos/ para conferência")
    parser.add_argument("--saida", type=Path, default=DIR/"resultado", help="Diretório de saída")
    args = parser.parse_args()
    out = args.saida.resolve()
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        generate(args.fonte, args.site, stage)
        package(stage)
        for file in sorted(stage.rglob("*")):
            if file.is_file():
                dest = out/file.relative_to(stage)
                if dest.parent.resolve() != out:
                    check(dest.parent.resolve() == out/"ifc", "Pasta de saída inválida")
                dest.parent.mkdir(exist_ok=True)
                if not dest.exists() or dest.read_bytes() != file.read_bytes():
                    file.replace(dest)
    print(ZIP, digest((out/ZIP).read_bytes()))


if __name__ == "__main__":
    main()
