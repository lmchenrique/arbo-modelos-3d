"""Reproduz o COLLADA 1.4.1 das duas coleções a partir dos OBJ triangulados."""

import hashlib
import json
import math
import re
import sys
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring

ROOT = Path(__file__).resolve().parents[1]
URL = "https://www.arboreal.com.br/modelos/"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def check(v, msg):
    if not v:
        raise ValueError(msg)


def add(parent, tag, text=None, **kw):
    e = SubElement(parent, tag, {k: str(v) for k, v in kw.items()})
    if text is not None:
        e.text = str(text)
    return e


def readobj(text):
    attrs = [[], [], []]
    parts = []
    for line in text.splitlines():
        if not line.strip():
            continue
        token, *values = line.split()
        if token in ("v", "vn", "vt"):
            p = tuple(map(float, values))
            check(all(map(math.isfinite, p)), "Coordenada")
            if token != "vt":
                p = (p[0], -p[2], p[1])
            attrs[["v", "vn", "vt"].index(token)].append(p)
        elif token == "o":
            label = "_".join(values)
        elif token == "usemtl":
            check(values[0] in {"Pequia", "Grafite", "Cerne_escuro"}, values)
            parts.append((label, values[0], []))
        elif token == "f":
            check(len(values) == 3, "Triangulação")
            face = []
            for v in values:
                a, b, c = [int(s) - 1 for s in v.split("/")]
                check(
                    all(0 <= i < len(attr) for i, attr in zip((a, c, b), attrs)),
                    "Índice fora da malha",
                )
                face.append((a, c, b))
            if len(set(attrs[0][v[0]] for v in face)) == 3:
                parts[-1][2].append(face)
    return attrs, parts


def dae(code, text, texture, color):
    attrs, parts = readobj(text)
    doc = Element(
        "COLLADA", xmlns="http://www.collada.org/2005/11/COLLADASchema", version="1.4.1"
    )
    a = add(doc, "asset")
    c = add(a, "contributor")
    add(c, "author", "ArboREAL")
    add(c, "authoring_tool", "Arbo Arch")
    add(c, "comments", URL + code + "/")
    add(
        c,
        "copyright",
        "ArboREAL. Design reference only. No manufacturing rights. See RIGHTS.md.",
    )
    for k in ["created", "modified"]:
        add(a, k, "2026-12-30T00:00:00Z")
    add(a, "title", "ArboREAL " + code)
    add(a, "unit", meter="1", name="meter")
    add(a, "up_axis", "Z_UP")
    add(add(add(doc, "library_images"), "image", id="jpg"), "init_from", texture)
    fx = add(doc, "library_effects")
    mats = add(doc, "library_materials")
    for mat in sorted(set(p[1] for p in parts)):
        common = add(add(fx, "effect", id=mat + "FX"), "profile_COMMON")
        if mat == "Pequia":
            add(
                add(add(common, "newparam", sid="wood"), "surface", type="2D"),
                "init_from",
                "jpg",
            )
            add(
                add(add(common, "newparam", sid="woodMap"), "sampler2D"),
                "source",
                "wood",
            )
        diff = add(add(add(common, "technique", sid="default"), "lambert"), "diffuse")
        if mat == "Pequia":
            add(diff, "texture", texture="woodMap", texcoord="UVMap")
        else:
            add(diff, "color", color[mat] + " 1")
        add(
            add(mats, "material", id=mat, name="ArboREAL_" + code + "_" + mat),
            "instance_effect",
            url="#" + mat + "FX",
        )
    lib = add(doc, "library_geometries")
    scene = add(add(doc, "library_visual_scenes"), "visual_scene", id="Scene")
    root = add(scene, "node", id="ArboREAL-" + code, name="ArboREAL-" + code)
    count = 0
    for ix, (name, mat, faces) in enumerate(parts):
        prefix = f"mesh{ix}"
        label = re.sub("[^a-zA-Z0-9_-]", "_", name)
        mesh = add(add(lib, "geometry", id=prefix, name=label), "mesh")
        maps = [{} for _ in attrs]
        flat = [
            maps[j].setdefault(v, len(maps[j]))
            for f in faces
            for tri in f
            for j, v in enumerate(tri)
        ]
        for idx, (axis, kind) in enumerate([("XYZ", "P"), ("XYZ", "N"), ("ST", "T")]):
            key = prefix + kind
            src = add(mesh, "source", id=key)
            add(
                src,
                "float_array",
                " ".join(format(v, ".8g") for k in maps[idx] for v in attrs[idx][k]),
                id=key + "Array",
                count=len(axis) * len(maps[idx]),
            )
            access = add(
                add(src, "technique_common"),
                "accessor",
                source="#" + key + "Array",
                count=len(maps[idx]),
                stride=len(axis),
            )
            for char in axis:
                add(access, "param", name=char, type="float")
        add(
            add(mesh, "vertices", id=prefix + "V"),
            "input",
            semantic="POSITION",
            source="#" + prefix + "P",
        )
        tris = add(mesh, "triangles", material=mat + "Slot", count=len(faces))
        for off, (key, sem) in enumerate(
            [("V", "VERTEX"), ("N", "NORMAL"), ("T", "TEXCOORD")]
        ):
            add(
                tris,
                "input",
                semantic=sem,
                source="#" + prefix + key,
                offset=off,
                **({"set": 0} if off == 2 else {}),
            )
        add(tris, "p", " ".join(map(str, flat)))
        node = add(root, "node", id="Part" + str(ix), name=label)
        inst = add(node, "instance_geometry", url="#" + prefix)
        bind = add(
            add(add(inst, "bind_material"), "technique_common"),
            "instance_material",
            symbol=mat + "Slot",
            target="#" + mat,
        )
        if mat == "Pequia":
            add(
                bind,
                "bind_vertex_input",
                semantic="UVMap",
                input_semantic="TEXCOORD",
                input_set=0,
            )
        count += len(faces)
    add(add(doc, "scene"), "instance_visual_scene", url="#Scene")
    return tostring(doc, encoding="utf-8", xml_declaration=True), count


def build(out, complementos=False, organicos=False):
    if complementos and organicos:
        raise ValueError("Selecione uma coleção por vez.")
    out.mkdir(exist_ok=True, parents=True)
    rows = []
    for folder in ((ROOT / "organicos",) if organicos else (ROOT / "complementos",) if complementos else (ROOT, ROOT / "formas")):
        hashes = {
            k: v
            for v, k in [
                s.split(None, 1)
                for s in (folder / "SHA256SUMS").read_text().splitlines()
            ]
        }
        for model in json.loads((folder / "manifest.json").read_text())["models"]:
            code = model["id"]
            check(
                re.fullmatch("[a-z0-9-]+", code)
                and model["is_reference"]
                and not model["sku"],
                code,
            )

            def read(kind):
                name = model["files"][kind]
                check(re.fullmatch("models/[a-z0-9.-]+", name), name)
                data = (folder / name).read_bytes()
                check(sha(data) == hashes[name], name)
                return data

            tex = Path(model["files"]["texture"]).name
            mtl = read("mtl").decode()
            check("map_Kd " + tex in mtl, "Textura")
            color = dict(re.findall(r"^newmtl (\S+)\n(?:(?!newmtl).)*?^Kd ([0-9. ]+)$", mtl, re.M|re.S))
            data, n = dae(code, read("obj").decode(), tex, color)
            img = read("texture")
            if (out / tex).exists():
                check((out / tex).read_bytes() == img, "Textura divergente")
            (out / tex).write_bytes(img)
            (out / (code + ".dae")).write_bytes(data)
            rows.append(
                dict(
                    id=code,
                    nome=model["name"],
                    url=URL + code + "/",
                    arquivo=code + ".dae",
                    sha256=sha(data),
                    textura=tex,
                    sha256_textura=sha(img),
                    faces=n,
                    cm=[
                        model["dimensions_cm"][k] for k in ["length", "width", "height"]
                    ],
                    colecao="fabrica" if folder == ROOT else "referencia_visual",
                )
            )
    check(len({m["id"] for m in rows}) == len(rows) == (15 if organicos else 19 if complementos else 63), "Quantidade")
    (out / "modelos.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    print(len(rows), sum(m["faces"] for m in rows))


if __name__ == "__main__":
    build(Path(sys.argv[1]), "--complementos" in sys.argv[2:], "--organicos" in sys.argv[2:])
