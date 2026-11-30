"""Testar a distribuição estatística revisada com a infraestrutura existente de CI."""

import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT/"scripts/estudos/tcc_camila/v42/verificar_publicacao_estatistica.py"
spec = importlib.util.spec_from_file_location("verificar_publicacao_estatistica",PATH)
verify = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify)


class PublicacaoEstatisticaTest(unittest.TestCase):
    def test_manifestos_cardinalidades_e_catalogo(self):
        verify.verify()

    def test_preservar_ausente_zero_e_p_pequeno(self):
        self.assertTrue(verify.numeric("1e-38","1.000000000001e-38","p"))
        self.assertFalse(verify.numeric("0","1e-38","p"))
        self.assertFalse(verify.numeric("0","1e-13","valor"))
        self.assertFalse(verify.numeric("","0","valor"))
        self.assertFalse(verify.numeric("NaN","NaN","valor"))


if __name__=="__main__":
    unittest.main()
