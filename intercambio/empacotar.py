"""Monta os ZIPs com os arquivos reabertos no SketchUp. Não inclui código nos downloads."""

import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
BASE = "https://www.arboreal.com.br/modelos/arquivos/"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def pack(files):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as z:
        for name, data in sorted(files.items()):
            assert Path(name).name == name
            z.writestr(
                zipfile.ZipInfo(name, (2026, 12, 30, 0, 0, 0)),
                data,
                compress_type=zipfile.ZIP_DEFLATED,
                compresslevel=6,
            )
    with zipfile.ZipFile(stream) as z:
        assert z.testzip() is None and len(z.namelist()) == len(files)
        assert all(z.read(k) == v for k, v in files.items())
    return stream.getvalue()


def make(work, complementos=False, organicos=False):
    if complementos and organicos:
        raise ValueError("Selecione uma coleção por vez.")
    dae = work / "dae"
    native = work / "final"
    pub = work / "public/modelos/arquivos"
    skp = pub / "sketchup"
    collada = pub / "collada"
    for dest in [skp, collada]:
        dest.mkdir(parents=True, exist_ok=True)
    tested = json.loads((native / "resultado.json").read_text())
    offline = json.loads((work / "isolado.json").read_text())
    rows = json.loads((dae / "modelos.json").read_text())
    assert tested["concluido"] and tested["versao"] == "21.1.331"
    if complementos or organicos:
        assert offline["verificado"] == "SketchUp C API, sem arquivos externos"
        assert all(min(m["pixels"]) >= 1024 for m in offline["modelos"])
    else:
        assert offline["intacto"]
    assert len({x["id"] for x in rows}) == len(rows) == (15 if organicos else 19 if complementos else 63)
    rights = (HERE.parent / "RIGHTS.md").read_bytes()
    assert rights == (HERE.parent / "formas/RIGHTS.md").read_bytes()
    readme = HERE.parent / "organicos/README.md" if organicos else (HERE.parent / "complementos/README.md" if complementos else HERE / "README.md")
    docs = {"RIGHTS.md": rights, "README.md": readme.read_bytes()}
    all_dae = docs.copy()
    all_skp = docs.copy()
    info = []
    for d, s, chk in zip(rows, tested["registros"], offline["modelos"], strict=True):
        i = d["id"]
        assert s["id"] == chk["id"] == i and chk["origem"]
        assert (
            s["mm"] == chk["mm"]
            and max(abs(n * 10 - r) for n, r in zip(d["cm"], s["mm"])) < 0.1
        )
        assert (
            s["faces"] == chk["faces"] == d["faces"]
            and chk["textura"] == s["textura"] > 0
            and chk["piso"] == 0
        )
        raw = (native / (i + ".skp")).read_bytes()
        assert sha(raw) == s["sha256"]
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            imgs = [n for n in z.namelist() if n.endswith(".jpg")]
            assert len(imgs) >= 1
            for n in imgs:
                Image.open(io.BytesIO(z.read(n))).verify()
            for n in z.namelist():
                content = z.read(n).lower()
                assert all(
                    t.encode(fmt) not in content
                    for t in ("/users/", "@gmail.com", "sumele")
                    for fmt in ["utf8", "utf-16le"]
                )
        item = {
            d["arquivo"]: (dae / d["arquivo"]).read_bytes(),
            d["textura"]: (dae / d["textura"]).read_bytes(),
        }
        assert (
            sha(item[d["arquivo"]]) == d["sha256"]
            and sha(item[d["textura"]]) == d["sha256_textura"]
        )
        all_dae.update(item)
        all_skp[i + ".skp"] = raw
        (skp / (i + ".skp")).write_bytes(raw)
        credit = "ArboREAL, " + i + ", " + d["url"]
        single = pack({**docs, **item, "CREDITO.txt": (credit + "\n").encode()})
        (collada / (i + ".zip")).write_bytes(single)
        info.append(
            dict(
                id=i,
                nome=d["nome"],
                url=d["url"],
                credito=credit,
                colecao=d["colecao"],
                dimensoes_cm=d["cm"],
                faces=chk["faces"],
                skp=BASE + "sketchup/" + i + ".skp",
                sha256_skp=sha(raw),
                dae_zip=BASE + "collada/" + i + ".zip",
                sha256_dae_zip=sha(single),
            )
        )
    data = dict(
        versao=1,
        sketchup=tested["versao"],
        unidade_dae="m",
        ordem=["comprimento", "largura", "altura"],
        licenca="https://github.com/lmchenrique/arbo-modelos-3d/blob/main/RIGHTS.md",
        itens=info,
    )
    if complementos or organicos:
        data["verificacao"] = offline["verificado"]
        data["observacao"] = "Estudos de volume. Bases sem tampo. Mesas de raiz sem vidro no arquivo." if organicos else "Nos tampos avulsos TP a altura é a espessura, sem apoios."
    meta = (json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode()
    if complementos or organicos:
        (skp / ("organicos.json" if organicos else "complementos.json")).write_bytes(meta)
        print(len(info), sum(x["faces"] for x in info))
        return
    (skp / "catalogo.json").write_bytes(meta)
    for sub, kind, group in [(skp, "skp", all_skp), (collada, "dae", all_dae)]:
        zipdata = pack({**group, "catalogo.json": meta})
        (sub / f"arboreal-{kind}-63.zip").write_bytes(zipdata)
        print(kind, len(zipdata), sha(zipdata))
    print(len(info), sum(x["faces"] for x in info))


if __name__ == "__main__":
    make(Path(sys.argv[1]).resolve(), "--complementos" in sys.argv[2:], "--organicos" in sys.argv[2:])
