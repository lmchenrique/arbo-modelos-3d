"""Offline checks for the data and pure Python parts. Does not run Revit."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import sys
import unittest
import script as s


class Verificacoes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.validos, cls.rejeitados = s.ler_catalogo(stage)
        cls.mesa = next(m for m in cls.validos if m['id'] == 'mj-240')

    def test_catalogo(self):
        self.assertEqual(self.rejeitados, [])
        self.assertEqual(len(self.validos), 97)
        self.assertEqual(self.mesa['mm'], [2400, 1000, 760])
        for m in self.validos:
            self.assertTrue(s.conferir_stl(stage, m))
            self.assertEqual(len(s.medidas_da_familia(m)), 3)

    def test_rejeitar_dados_invalidos(self):
        for campo, valor in [('id', '../fora'), ('mm', [1,2,True]), ('mm', [-1,2,3]),
                            ('mm', [1,2]), ('url', 'https://example.org'), ('sha256_stl', 'abc')]:
            self.assertTrue(s.erros_do_modelo(dict(self.mesa, **{campo: valor})))
        validos, erros = s.separar_modelos({'modelos': [self.mesa, self.mesa, None]})
        self.assertEqual((len(validos), len(erros)), (0, 3))
        with self.assertRaises(s.ErroArbo):
            s.conferir_stl(stage, dict(self.mesa, sha256_stl='0'*64))
        with TemporaryDirectory() as d:
            (Path(d)/'catalogo.json').write_text(json.dumps({'unidade':'m','modelos':[self.mesa]}))
            with self.assertRaises(s.ErroArbo):
                s.ler_catalogo(d)

    def test_limites(self):
        for x,z,ok in [(2400,0,True), (2401,-1,True), (2398.9,0,False),
                       (2400,1.01,False), (float('nan'),0,False)]:
            medidas = dict(dimensoes_mm=[x,1000,760], min_mm=[0,0,z])
            self.assertEqual(not s.erros_de_medida(medidas, self.mesa['mm']), ok)

    def test_destinos(self):
        with TemporaryDirectory() as d:
            a, b = (Path(s.criar_pasta_execucao(d)) for _ in range(2))
            self.assertNotEqual(a, b)
            (a/'a').write_bytes(b'a')
            (a/'b').write_bytes(b'b')
            with self.assertRaises(s.ErroArbo):
                s.mover_sem_sobrescrever(str(a/'a'), str(a/'b'))
            self.assertEqual((a/'b').read_bytes(), b'b')

    def test_interromper_antes_de_mover(self):
        with TemporaryDirectory() as d, patch.object(s,'criar_intermediario',return_value='teste'), \
                patch.object(s,'validar_reaberta',side_effect=s.ErroArbo('teste')), \
                patch.object(s,'mover_sem_sobrescrever') as mover:
            resultado = s.novo_resultado(self.mesa)
            s.processar_modelo(None, None, '', stage, s.criar_pasta_execucao(d), self.mesa, resultado)
            self.assertEqual(resultado['situacao'], 'falha')
            self.assertEqual(resultado['etapa'], 'validar_reaberta')
            mover.assert_not_called()


if __name__ == '__main__':
    stage = sys.argv.pop(1)
    unittest.main(verbosity=2)
