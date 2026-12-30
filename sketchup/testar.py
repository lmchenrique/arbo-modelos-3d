"""Testes locais do catálogo e do pacote. Sem SDK ou execução do SketchUp."""
import gzip
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from montar import assemble, SCRIPTS
from preparar import BASE, MESH_TERMS, TERMS, prepare, triangles, unit


class TesteDoConversor(unittest.TestCase):
    def test_malha_aberta(self):
        with self.assertRaisesRegex(ValueError, "aberta"):
            triangles([(0,0,0),(1,0,0),(1,1,0)], [0,1,2])

    def test_face_colinear(self):
        with self.assertRaisesRegex(ValueError, "colineares"):
            unit((0,0,0),(1,0,0),(2,0,0))

    def test_pasta_ocupada(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            (out/"RIGHTS.md").write_bytes(b"preservar")
            with self.assertRaisesRegex(ValueError, "vazia"):
                prepare(BASE.parent, out)
            self.assertEqual((out/"RIGHTS.md").read_bytes(), b"preservar")

    def test_conteudo_e_atribuicao(self):
        with tempfile.TemporaryDirectory() as folder:
            path = assemble(BASE.parent, Path(folder))
            with ZipFile(path) as bundle:
                data = json.loads(bundle.read("modelos.json"))
                self.assertEqual(39, len(data))
                allowed = set(SCRIPTS) | {"RIGHTS.md","validacao-fontes.json","modelos.json","SHA256SUMS"}
                allowed.update(row["arquivo"] for row in data)
                self.assertEqual(set(bundle.namelist()), allowed)
                self.assertEqual(len(bundle.namelist()), len(allowed))
                self.assertEqual(hashlib.sha256(bundle.read("RIGHTS.md")).hexdigest(), MESH_TERMS)
                self.assertIn("sem homologação", bundle.read("RIGHTS.md").decode())
                self.assertNotIn("SDK", " ".join(bundle.namelist()))
                seen = set()
                for line in bundle.read("SHA256SUMS").decode().splitlines():
                    digest,name = line.split(None,1)
                    self.assertEqual(hashlib.sha256(bundle.read(name)).hexdigest(), digest)
                    seen.add(name)
                self.assertEqual(seen, allowed - {"SHA256SUMS"})
                report = json.loads(bundle.read("validacao-fontes.json"))
                self.assertEqual(report["totais"]["faces"], 178468)
                self.assertEqual(report["totais"]["partes"], 286)
                self.assertFalse(report["skp_reaberto"])
                self.assertLess(report["erro_maximo_mm"], .0001)
                self.assertEqual(report["maior_desvio_piso_mm"], 0)
                for row in data:
                    self.assertEqual(row["licenca"], TERMS)
                    self.assertTrue(row["credito"].startswith("ArboREAL, " + row["id"] + ", https://"))
                    self.assertEqual(len(json.loads(gzip.decompress(bundle.read(row["arquivo"])))), row["partes"])
                    self.assertEqual(row["omitidos"], 32 if row["id"] == "ap-120" else 0)


if __name__ == "__main__":
    unittest.main()
