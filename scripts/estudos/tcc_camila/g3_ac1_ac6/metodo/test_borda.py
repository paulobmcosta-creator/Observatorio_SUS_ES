"""Regressões dirigidas a casos limítrofes e ao piloto real já processado."""
import unittest
from comum import *
import rd_g3 as rd
class TestG3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):rd.init()
    def test_municipios_fora_es(self):
        self.assertEqual(rd.origin('330455'),('RJ','UF_RJ'));self.assertEqual(rd.origin('330123')[0],'INDETERMINADA') if '330123' not in rd.municipal else self.assertEqual(rd.origin('339998')[0],'INDETERMINADA')
        self.assertEqual(rd.origin('320999')[0],'INDETERMINADA'); self.assertEqual(rd.origin('329999'),('ES','ES_SEM_REGIAO')); self.assertEqual(rd.origin('129999')[0],'INDETERMINADA')
    def test_2025_fora_dominio_e_divergencia(self):
        self.assertNotIn('510183',rd.municipal);self.assertEqual(rd.destination('330455','ES'),'ES_SEM_REGIAO');self.assertEqual(rd.destination('','RJ'),'UF_RJ')
    def test_cid_e_admissao(self):
        self.assertEqual(rd.category('I500'),'I00-I99');self.assertEqual(rd.category('Z000'),'OUTRO_CID');self.assertEqual(rd.category(''),'CID_INDETERMINADO');self.assertEqual(rd.date_valid('20240230'),'')
    def test_nao_vigente_nao_e_zero(self):
        self.assertEqual(rd.rule['201401']['0406030162']['status'],'NAO_VIGENTE');self.assertEqual(rd.rule['202412']['0406030162']['elegivel_aih_principal'],'1')
    def test_sobreposicao_e_complexidade(self):
        self.assertEqual(memberships('0406030014'),['AC1','AC2']);self.assertEqual(rd.rule['202004']['0406030154']['complexidade'],'2');self.assertEqual(rd.rule['202007']['0406030154']['complexidade'],'3');self.assertNotIn('0406010684',rd.rule['202412'])
    def test_piloto_empirico(self):
        q=obj(QA/'piloto_validado.json');self.assertEqual(q['particoes'],81);self.assertGreater(q['uniao'],0);self.assertGreater(q['cid_fora_ou_ignorado'],0)
        for m in rd.PILOT:
            for u in UFS:
                j=obj(PRIV/'particoes'/m/u/'recibo.json');self.assertEqual(j['contraprova_piloto']['controles']['registros'],j['controles']['registros'])
if __name__=='__main__':unittest.main(verbosity=2)
