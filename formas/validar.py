"""Importa de volta os cinco formatos e confere a escala no Blender."""

import os
from pathlib import Path
import bpy, json, sys
from mathutils import Vector
from zipfile import ZipFile

base = Path(__file__).resolve().parent
if os.environ.get("ARBO_COMPLEMENTOS") == "1":
    base = base.parent / "complementos"
elif os.environ.get("ARBO_ORGANICOS") == "1":
    base = base.parent / "organicos"
catalog = json.loads((base / "manifest.json").read_text())
checked = 0
for item in catalog["models"]:
    ref = item["dimensions_cm"]
    target = Vector((ref["length"], ref["width"], ref["height"])) * 0.01
    f = item["files"]
    obj = (base / f["obj"]).read_text()
    assert all(len(x.split()) == 4 for x in obj.splitlines() if x.startswith("f "))
    assert ("map_Kd " + Path(f["texture"]).name) in (base / f["mtl"]).read_text()
    with ZipFile(base / f["usdz"]) as z:
        assert z.testzip() is None
        assert any(name.endswith(Path(f["texture"]).name) for name in z.namelist())
    if "--only-geometry" not in sys.argv:
        for image in ["studio", "ambient", "texture"]:
            loaded = bpy.data.images.load(str(base / f[image]))
            assert min(loaded.size) >= 750
    for ext in ["blend", "glb", "obj", "stl", "usdz"]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        p = str(base / f[ext])
        if ext == "blend":
            bpy.ops.wm.open_mainfile(filepath=p, load_ui=False, use_scripts=False)
        elif ext == "obj":
            bpy.ops.wm.obj_import(filepath=p, forward_axis="NEGATIVE_Z", up_axis="Y")
        elif ext == "glb":
            bpy.ops.import_scene.gltf(filepath=p)
        elif ext == "stl":
            bpy.ops.wm.stl_import(filepath=p, global_scale=0.001)
        elif ext == "usdz":
            bpy.ops.wm.usd_import(filepath=p)
        bpy.context.view_layer.update()
        vs = [
            o.matrix_world @ v.co
            for o in bpy.context.scene.objects
            if o.type == "MESH"
            for v in o.data.vertices
        ]
        lo = Vector(min(v[i] for v in vs) for i in range(3))
        hi = Vector(max(v[i] for v in vs) for i in range(3))
        diff = max(abs(x) for x in hi - lo - target)
        print("CHECK", item["id"], ext, hi - lo, "error_mm", round(diff * 1000, 4), flush=True)
        assert diff < 0.001 and abs(lo.z) < 0.001, (item["id"], ext, lo, hi)
        if ext != "stl":
            assert any(i.size[0] >= 1024 for i in bpy.data.images), ("texture", item["id"], ext)
        checked += 1
print("VALID", checked)
