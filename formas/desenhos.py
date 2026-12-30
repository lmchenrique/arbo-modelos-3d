"""Gera três silhuetas ortogonais em DXF a partir dos STL em milímetros."""

import os
from pathlib import Path
import json
import numpy as np
from shapely import area, polygons, union_all, get_parts
import ezdxf
from ezdxf.enums import TextEntityAlignment
from ezdxf import bbox

root = Path(__file__).resolve().parent
if os.environ.get("ARBO_COMPLEMENTOS") == "1":
    root = root.parent / "complementos"
elif os.environ.get("ARBO_ORGANICOS") == "1":
    root = root.parent / "organicos"
manifest = json.loads((root / "manifest.json").read_text())
for m in manifest["models"]:
    f = m["files"]
    facet = np.dtype([("normal", "<f4", (3,)), ("vertices", "<f4", (3, 3)), ("attr", "<i2")])
    faces = np.fromfile(root / f["stl"], dtype=facet, offset=84)
    triangles = faces["vertices"].astype(float)
    L, W, H = [v * 10 for v in m["dimensions_cm"].values()]
    doc = ezdxf.new("R2010", units=ezdxf.units.MM)
    space = doc.modelspace()
    doc.layers.add("LEGENDA", color=8)

    def label(x, y, text, size=24):
        space.add_text(text, height=size, dxfattribs={"layer": "LEGENDA"}).set_placement(
            (x, y), align=TextEntityAlignment.MIDDLE_CENTER
        )

    label(0, W / 2 + 194, "ArboREAL   |   " + m["name"] + "   |   " + m["id"], 30)
    label(0, W / 2 + 134, f"{L} x {W} x {H} mm    |    Estudo de ambiente    |    Sem valor executivo")
    dy = -W / 2 - H - 320
    for layer, axis, x, y in [
        ("PLANTA", [0, 1], 0, 0),
        ("FRENTE", [0, 2], 0, dy),
        ("LATERAL", [1, 2], L / 2 + W / 2 + 340, dy),
    ]:
        doc.layers.add(layer, color=7)
        pp = polygons(triangles[:, :, axis])
        geom = union_all(pp[area(pp) > 0.00001], grid_size=0.02).simplify(0.35, preserve_topology=True)
        for poly in get_parts(geom):
            if poly.geom_type != "Polygon" or poly.area < 3:
                continue
            for line in [poly.exterior, *poly.interiors]:
                if line.length < 15:
                    continue
                pts = [(u + x, v + y) for u, v in list(line.coords)[:-1]]
                space.add_lwpolyline(pts, close=True, dxfattribs={"layer": layer})
        label(x, (-W / 2 if layer == "PLANTA" else y) - 70, layer)
    f["dxf"] = "models/" + m["id"] + ".dxf"
    path = root / f["dxf"]
    doc.saveas(path)
    check = ezdxf.readfile(path)
    assert check.units == ezdxf.units.MM and not check.audit().errors
    for layer, expected in [("PLANTA", (L, W)), ("FRENTE", (L, H)), ("LATERAL", (W, H))]:
        size = bbox.extents(check.modelspace().query('LWPOLYLINE[layer=="' + layer + '"]')).size
        assert abs(size.x - expected[0]) < 1 and abs(size.y - expected[1]) < 1, (size, expected)
    print("CAD", m["id"], flush=True)
(root / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
