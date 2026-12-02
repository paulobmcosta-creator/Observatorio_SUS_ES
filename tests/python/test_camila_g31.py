"""Regression controls on the proposed complementary SIH publication."""
import csv
import gzip
import hashlib
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'resultados_publicos/tcc_camila/complementacao_hospitalar_G3'
AREAS = {'Norte', 'Central', 'Metropolitana', 'Sul'}

def read(name):
    path = DATA / name
    op = gzip.open if path.suffix == '.gz' else open
    with op(path, 'rt', encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))

class ComplementacaoHospitalar(unittest.TestCase):
    def test_catalogo_e_arquivo_mensal(self):
        cat = read('AC-BASE-01_catalogo_mensal.csv.gz')
        self.assertEqual(len(cat), 7920)
        self.assertEqual(len({(r['codigo'],r['competencia']) for r in cat}), 7920)
        self.assertEqual(len({r['codigo'] for r in cat}), 60)
        self.assertEqual(sum(r['elegivel_aih_principal']=='1' for r in cat), 7720)
        self.assertTrue(all('AC1' in r['familias'].split('|') for r in cat if 'AC2' in r['familias'].split('|')))
        sig = read('controles/SIGTAP_contraprova.csv')
        self.assertEqual(len(sig), 132)
        self.assertTrue(all(r['divergencias']=='0' for r in sig))
        rd = read('controles/RD_cobertura_recibos.csv')
        self.assertEqual(len(rd), 3564)
        self.assertEqual(Counter(Counter(r['competencia'] for r in rd).values()), {27:132})
        self.assertTrue(all(r['sha256_historico']==r['sha256_lido'] for r in rd))
        self.assertEqual(sum(int(r['registros']) for r in rd), 133176970)
        self.assertEqual(sum(int(r['ident1']) for r in rd), 131108492)

    def test_estado_fluxos_e_uniao(self):
        rows = read('AC-T01_serie_estadual.csv')
        totals = Counter()
        for r in rows:
            n,a,i,e,t,u = (int(r[k]) for k in ('residentes_es','atendidas_es','residentes_atendidos_es',
                                               'evasao_interestadual','atracao_interestadual','aih_uniao'))
            self.assertEqual((n,a,u),(i+e,i+t,n+a-i))
            totals[r['familia']] += u
        self.assertEqual(dict(totals),dict(AC1=28876,AC2=28727,AC3=6517,AC4=4549,AC5=3016,
                                         AC6=5284,AC1_SEM_AC2=149,UNIAO_SEM_DUPLICACAO=48242))
        north = Counter()
        for r in read('AC-T05_destinos_externos_Norte.csv'):
            if r['familia']=='UNIAO_SEM_DUPLICACAO':
                north[r['destino']] += int(r['aih'])
        self.assertEqual(north,{'Central':4241,'Metropolitana':366,'Sul':3,'Outra UF':20,'ES_SEM_REGIAO':0})
        regions = [r for r in read('AC-T04_retencao_evasao_atracao.csv')
                   if r['familia']=='UNIAO_SEM_DUPLICACAO' and r['regiao']=='Norte']
        self.assertEqual(sum(int(r['residentes']) for r in regions),4667)
        self.assertEqual(sum(int(r['retidas']) for r in regions),37)

    def test_derivados_e_denominadores(self):
        qa = read('derivados/AC-QA_validacao_derivados.csv')
        self.assertEqual(len(qa),42)
        self.assertTrue(all(r['resultado']=='IGUAL' for r in qa))
        data = read('derivados/AC-S02_serie_estadual.csv')
        self.assertEqual({r['estrato']:int(r['aih_uniao']) for r in data if r['frequencia']=='acumulado'},
            {'AC5':3016,'AC5_sem_0406020302':2734,'AC5_0406020302':282,'AC5_complexidade_3':2295,'AC6':5284,'AC6a':1479,'AC6b':3805})
        rows = read('derivados/AC-S03_fluxos_regionais.csv')
        north = {r['estrato']:(int(r['residentes']),int(r['retidas']))
                 for r in rows if (r['frequencia'],r['regiao'])==('acumulado','Norte')}
        self.assertEqual(north, {'AC5':(217,37),'AC5_sem_0406020302':(124,37),'AC5_0406020302':(93,0),
                                 'AC5_complexidade_3':(160,0),'AC6':(966,0),'AC6a':(108,0),'AC6b':(858,0)})
        for r in rows:
            for pct,nums,den in [('retencao_pct',('retidas',),'den_destinos_total'),
                                 ('evasao_pct',('evasao_interregional','evasao_interestadual'),'den_destinos_total'),
                                 ('atracao_pct',('atracao_interregional','atracao_interestadual'),'den_origens_total')]:
                if int(r[den]):
                    self.assertAlmostEqual(float(r[pct]),100*sum(int(r[n]) for n in nums)/int(r[den]))
                else:
                    self.assertEqual(r[pct], '')
        annual=Counter()
        for r in read('derivados/AC-S05_OD_regional.csv'):
            annual[r['estrato'],r['regiao_res'],r['regiao_at']]+=int(r['aih'])
        acc=Counter({(r['estrato'],r['regiao_res'],r['regiao_at']):int(r['aih'])
                     for r in read('derivados/AC-S07_OD_estratos_acumulada.csv')})
        self.assertEqual(annual,acc)

    def test_agregacao_e_manifesto(self):
        manifests=read('MANIFESTO_SHA256.csv')
        actual = {p.relative_to(DATA).as_posix() for p in DATA.rglob('*')
                  if p.is_file() and p.relative_to(DATA).parts[0]!='reproducao_rc1'}
        self.assertEqual(actual, {r['arquivo'] for r in manifests}|{'MANIFESTO_SHA256.csv'})
        for r in manifests:
            data=(DATA/r['arquivo']).read_bytes()
            self.assertEqual(len(data),int(r['bytes']))
            self.assertEqual(hashlib.sha256(data).hexdigest(),r['sha256'])
        for n in ('AC-BASE-02_localizacao_regional_anual.csv','AC-BASE-03_OD_regional_anual.csv',
                  'derivados/AC-S07_OD_estratos_acumulada.csv'):
            rows=read(n)
            self.assertTrue(set(rows[0]).isdisjoint({'codigo','competencia','cnes','municipio_res','municipio_at','numero'}))
            self.assertTrue(all(v in AREAS|{'Outra UF','ES_SEM_REGIAO','INDETERMINADA'} for row in rows
                                for k,v in row.items() if k.startswith('regiao_')))
