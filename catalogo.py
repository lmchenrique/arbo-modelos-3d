"""Gera o catálogo de arquivos, metadados portáveis e somas de conferência."""

from pathlib import Path
import json, hashlib

root = Path(__file__).resolve().parent


def remover_comentarios_locais(path):
    """Retira do JPG apenas os comentários privados de render do Blender."""
    data = path.read_bytes()
    assert data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")
    i = 2
    blocos = [data[:2]]
    while data[i] == 255 and data[i + 1] != 218:
        end = i + 2 + int.from_bytes(data[i + 2 : i + 4], "big")
        assert i + 4 <= end <= len(data)
        if not (data[i + 1] == 254 and data[i + 4 : end].startswith(b"Blender:")):
            blocos.append(data[i:end])
        i = end
    blocos.append(data[i:])
    limpo = b"".join(blocos)
    if limpo != data:
        path.write_bytes(limpo)


for render in (root / "images").glob("*.jpg"):
    remover_comentarios_locais(render)
manifest = json.loads((root / "manifest.json").read_text())
manifest["units"] = {"glb": "m", "obj": "m", "stl": "mm", "blend": "m", "usdz": "m", "dxf": "mm"}
manifest["up_axis"] = {"glb": "Y", "obj": "Y", "stl": "Z", "blend": "Z", "usdz": "Y", "dxf": "Z"}
manifest["origin"] = "floor_center"
manifest["scope"] = "design_reference"
manifest["brand"] = "ArboREAL"
for row in manifest["models"]:
    family, cut, wood, detail, edge = row["standard_key"].split("-")
    row["specification"] = {
        "family": family,
        "cut": {"T": "tora", "P": "prancha", "C": "curva", "B": "bloco", "E": "pranchas unidas"}[cut],
        "sapwood": wood == "P",
        "surface": {"0": "inteiriço", "1": "fenda", "2": "oco natural", "4": "fenda e oco"}[detail],
        "edge": {
            "0": "casca para baixo",
            "1": "casca para cima",
            "2": "reta dos dois lados",
            "3": "reta e orgânica",
            "4": "reta e casca para cima",
            "5": "reta e casca para baixo",
            "7": "arredondada padrão 2, aresta boleada de raio pequeno",
            "9": "chanfro para baixo",
            "A": "Clean",
        }[edge],
        "assembly": "representação ilustrativa",
        "footprint_m2_max": round(
            row["dimensions_cm"]["length"] * row["dimensions_cm"]["width"] / 10000, 4
        ),
    }
    row["suggested_rooms"] = {
        "MJ": ["sala de jantar", "varanda gourmet coberta"],
        "ML": ["sala de estar", "quarto"],
        "MC": ["sala de estar"],
        "AP": ["hall de entrada", "sala de jantar"],
        "BA": ["hall de entrada", "sala de jantar"],
    }[row["type"]]
    row["design_context"] = ["brasileiro contemporâneo", "natural"] + (
        ["orgânico"] if edge in ["0", "1", "3", "4", "5"] else ["linhas retas"]
    )
paths = sorted({f for row in manifest["models"] for f in row["files"].values()})
digests = {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in paths}
(root / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
(root / "SHA256SUMS").write_text("".join(f"{digest}  {name}\n" for name, digest in digests.items()))
with (root / "metadata.jsonl").open("w") as fo:
    for m in manifest["models"]:
        data = {
            "id": m["id"],
            "standard_key": m["standard_key"],
            "brand": "ArboREAL",
            "name": m["name"],
            "name_en": m["name_en"],
            "description": m["description"],
            "type": m["type"],
            "wood": m["material"],
            "dimensions_cm": m["dimensions_cm"],
            "thickness_cm": m["thickness_cm"],
            "is_reference": True,
            "source_url": m["source_url"],
            "file": m["files"]["glb"],
            "file_type": "glb",
            "sha256": digests[m["files"]["glb"]],
            "studio": m["files"]["studio"],
            "ambient": m["files"]["ambient"],
            "unit": "m",
            "up_axis": "Y",
            "origin": "floor_center",
            "tags": [
                "ArboREAL",
                "solid wood",
                "Brazil",
                "furniture",
                "architecture",
                "interior design",
                m["type"],
            ],
            "specification": m["specification"],
            "suggested_rooms": m["suggested_rooms"],
            "design_context": m["design_context"],
            "license": "see RIGHTS.md",
        }
        fo.write(json.dumps(data, ensure_ascii=False) + "\n")
