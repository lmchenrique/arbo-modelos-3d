"""Monta uma cópia autossuficiente do conversor e confere as fontes fora do SketchUp."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from preparar import BASE, check, prepare, sha

FILENAME = "conversor-arboreal-sketchup-39.zip"
SCRIPTS = ("README.md", "arboreal_skp.rb", "conferir_fontes.rb", "montar.py", "preparar.py")


def run_ruby(stage):
    result = subprocess.run(
        ["ruby", "conferir_fontes.rb"], cwd=stage, capture_output=True, check=False
    )
    if result.returncode:
        raise ValueError("Falha na validação Ruby. " + result.stderr.decode()[:500])
    report = json.loads(result.stdout)
    check(report["total"] == 39 and len(report["casos_recusados"]) == 8 and
          report["skp_gravado"] is False and report["skp_reaberto"] is False,
          "A verificação das fontes divergiu da edição prevista")
    return result.stdout


def assemble(repo, output):
    output.mkdir(parents=True, exist_ok=True)
    target = output / FILENAME
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        work = Path(tmp)
        stage = work / "conteudo"
        prepare(repo, stage)
        for name in SCRIPTS:
            (stage / name).write_bytes((BASE / name).read_bytes())
        report = run_ruby(stage)
        (stage / "validacao-fontes.json").write_bytes(report)
        names = sorted(p.relative_to(stage).as_posix() for p in stage.rglob("*") if p.is_file())
        sums = "".join(f"{sha((stage / name).read_bytes())}  {name}\n" for name in names)
        (stage / "SHA256SUMS").write_bytes(sums.encode())
        packed = work / FILENAME
        with ZipFile(packed, "w") as z:
            for name in names + ["SHA256SUMS"]:
                info = ZipInfo(name, (2026, 12, 30, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                z.writestr(info, (stage / name).read_bytes(), compress_type=ZIP_DEFLATED,
                           compresslevel=9)
        with ZipFile(packed) as z:
            check(z.testzip() is None, "Falha de integridade no ZIP")
            for name in names:
                check(z.read(name) == (stage / name).read_bytes(), "Arquivo divergente em " + name)
            unpack = work / "reaberto"
            z.extractall(unpack)
        check(run_ruby(unpack) == report, "Teste divergente no ZIP extraído")
        if target.exists():
            check(target.read_bytes() == packed.read_bytes(), "Já há outro ZIP com esse nome")
        else:
            packed.replace(target)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fonte", type=Path, required=True, help="Raiz do acervo original")
    parser.add_argument("--saida", type=Path, required=True, help="Pasta de destino do ZIP")
    args = parser.parse_args()
    path = assemble(args.fonte.resolve(), args.saida.resolve())
    print(sha(path.read_bytes()), path.name)
