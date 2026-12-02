"""Tests of historical-cache identity and the publication roles for G3.1."""
import csv
import hashlib
import importlib.util
import tempfile
import unittest
from unittest.mock import patch
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
SCRIPT = BASE / 'scripts/estudos/tcc_camila/g3_ac1_ac6/reconstruir_fontes.py'
PUBLIC = BASE / 'resultados_publicos/tcc_camila/complementacao_hospitalar_G3/reproducao_rc1'
SPEC = importlib.util.spec_from_file_location('reconstruir_fontes', SCRIPT)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

def records(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        r=csv.DictReader(f)
        return r.fieldnames, list(r)

class FonteHistorica(unittest.TestCase):
    def test_universo_manifesto(self):
        _,rows=records(MOD.DEFAULT)
        coverage=Counter(r['competencia'] for r in rows if r['sistema']=='RD')
        self.assertEqual(len(coverage),132)
        self.assertTrue(all(v==27 for v in coverage.values()))
        self.assertEqual(len(rows),3697)
        self.assertEqual(len({r['arquivo'] for r in rows}),3697)
        self.assertTrue(all('://ftp' in r['url'] for r in rows))

    def test_recusa_cache_de_outra_edicao(self):
        good=b'bytes esperados'
        row=dict(arquivo='RDES2401.dbc', bytes=len(good), sha256=hashlib.sha256(good).hexdigest(),
                 url='ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Dados/RDES2401.dbc')
        with tempfile.TemporaryDirectory() as tmp:
            cache=Path(tmp)
            file=cache/row['arquivo']
            with self.assertRaises(FileNotFoundError):
                MOD.source(row, cache, {}, False)
            file.write_bytes(good)
            self.assertEqual(MOD.source(row,cache,{},False),file.resolve())
            file.write_bytes(b'divergente')
            with self.assertRaisesRegex(ValueError,'cache não corresponde'):
                MOD.source(row,cache,{},False)
            self.assertEqual(file.read_bytes(),b'divergente')
            with self.assertRaisesRegex(ValueError,'fora do contrato'):
                MOD.source(dict(row,url='https://example.invalid/RDES2401.dbc'),cache,{},False)


    def test_transferencia_em_cache_verifica_hash_antes_de_promover(self):
        expected=b'conteudo correto'
        incorrect=b'conteudo diverso'
        self.assertEqual(len(expected),len(incorrect))
        row=dict(arquivo='RDES2401.dbc', bytes=len(expected), sha256=hashlib.sha256(expected).hexdigest(),
                 url='ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Dados/RDES2401.dbc')
        with tempfile.TemporaryDirectory() as tmp, patch.object(MOD.ftplib,'FTP') as ftp:
            cache=Path(tmp)
            control=ftp.return_value.__enter__.return_value
            control.size.return_value=len(expected)
            control.retrbinary.side_effect=lambda cmd,write,**kwargs:write(incorrect)
            with self.assertRaisesRegex(ValueError,'edição divergente'):
                MOD.source(row,cache,{},True)
            self.assertFalse((cache/row['arquivo']).exists())
            self.assertEqual(len(list(cache.glob('*.divergente'))),1)
            control.retrbinary.side_effect=lambda cmd,write,**kwargs:write(expected)
            self.assertEqual(MOD.source(row,cache,{},True).read_bytes(),expected)

class DivulgacaoCandidata(unittest.TestCase):
    def test_resolucao_e_totais(self):
        f,codes=records(PUBLIC/'AC_uniao_codigo_competencia.csv')
        self.assertEqual(f,['competencia','codigo','familias','status','aih_uniao'])
        self.assertEqual(len(codes),7920)
        self.assertEqual(sum(r['aih_uniao']=='' for r in codes),200)
        self.assertEqual(sum(int(r['aih_uniao']) for r in codes if r['aih_uniao']),48242)
        f,strata=records(PUBLIC/'AC-S02_uniao_mensal.csv')
        self.assertEqual(f,['competencia','estrato','aih_uniao'])
        self.assertEqual(len(strata),924)
        cnt=Counter()
        for r in strata:cnt[r['estrato']]+=int(r['aih_uniao'])
        self.assertEqual(cnt,{'AC5':3016,'AC5_sem_0406020302':2734,'AC5_0406020302':282,
                              'AC5_complexidade_3':2295,'AC6':5284,'AC6a':1479,'AC6b':3805})

    def test_manifesto(self):
        _,rows=records(PUBLIC/'SHA256.csv')
        files={r['arquivo'] for r in rows}
        self.assertEqual(files,{p.name for p in PUBLIC.iterdir() if p.is_file()}-{'SHA256.csv'})
        for r in rows:
            p=PUBLIC/r['arquivo']
            self.assertEqual(MOD.digest(p),r['sha256'])
            self.assertEqual(p.stat().st_size,int(r['bytes']))
