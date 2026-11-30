"""Casos sintéticos dos controles de reprodução, sem dados do estudo."""

import tempfile
from pathlib import Path
import unittest

from conferir_saida import compare

class TestConferencia(unittest.TestCase):
    def test_ordem_precisao_e_multiplicidade(self):
        with tempfile.TemporaryDirectory() as dir_:
            a,b=(Path(dir_)/n for n in ("a.csv","b.csv"))
            a.write_text("codigo,valor\n001,2.4857523134200\n002,10\n",encoding="utf8")
            b.write_text("valor,codigo\n10.0,002\n2.4857523134201,001\n",encoding="utf8")
            self.assertEqual(compare(a,b)[0],"EQUIVALENTE")
            b.write_text("valor,codigo\n10.0,002\n10.0,002\n2.4857523134201,001\n",encoding="utf8")
            self.assertEqual(compare(a,b)[0],"DIVERGENTE")

    def test_codigo_ausencia_e_zero(self):
        with tempfile.TemporaryDirectory() as dir_:
            a,b=(Path(dir_)/n for n in ("a.csv","b.csv"))
            a.write_text("codigo,valor\n01,\n02,0\n",encoding="utf8")
            b.write_text("codigo,valor\n1,\n02,0\n",encoding="utf8")
            self.assertEqual(compare(a,b)[0],"DIVERGENTE")
            b.write_text("codigo,valor\n01,0\n02,0\n",encoding="utf8")
            self.assertEqual(compare(a,b)[0],"DIVERGENTE")

    def test_svg_metadados_e_caminhos(self):
        with tempfile.TemporaryDirectory() as dir_:
            a,b=(Path(dir_)/n for n in ("a.svg","b.svg"))
            initial='<svg xmlns="http://www.w3.org/2000/svg"><metadata><date>1</date></metadata><path id="x" d="M 0 1"/><g fill="url(#x)"/></svg>'
            a.write_text(initial,encoding="utf8")
            b.write_text(initial.replace("date>1","date>2").replace('"x"','"y"').replace("#x","#y"),encoding="utf8")
            self.assertEqual(compare(a,b)[0],"EQUIVALENTE")
            b.write_text(initial.replace("M 0 1","M 1 2"),encoding="utf8")
            self.assertEqual(compare(a,b)[0],"DIVERGENTE")


if __name__=="__main__":
    unittest.main()
