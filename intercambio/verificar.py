import json
import sys
from pathlib import Path

import assimp_py as a
import collada
import numpy as np
from collada.schema import ColladaValidator
from lxml import etree
from PIL import Image

root = Path(sys.argv[1])
verify = ColladaValidator()._getColladaSchemaInstance()
data = json.load(open(root / "modelos.json"))
out = []
for m in data:
    path = root / m["arquivo"]
    verify.assertValid(etree.parse(str(path)))
    d = collada.Collada(str(path))
    assert d.assetInfo.upaxis == "Z_UP" and d.assetInfo.unitmeter == 1
    scene = a.import_file(str(path), a.Process_Triangulate)
    xyz = np.vstack([np.array(mesh.vertices).reshape(-1, 3) for mesh in scene.meshes])
    whd = np.ptp(xyz, axis=0) * 100
    err = np.max(np.abs(whd - m["cm"]))
    assert err < 0.01 and abs(xyz[:, 2].min()) < 0.0001, (m["id"], whd, err)
    assert sorted([t for v in scene.materials for t in v["TEXTURES"].get(1, [])]) == [
        m["textura"]
    ]
    assert all(mesh.texcoords for mesh in scene.meshes)
    assert sum(x.num_faces for x in scene.meshes) == m["faces"]
    Image.open(root / m["textura"]).verify()
    out.append(
        dict(
            id=m["id"],
            erro_mm=round(float(err * 10), 5),
            faces=m["faces"],
            partes=len(scene.meshes),
        )
    )
(root.parent / "auditoria-dae.json").write_text(json.dumps(out, indent=1))
print(len(out), max(m["erro_mm"] for m in out))
