"""Fixtures artificiais exclusivamente para testar a lógica, não constituem dados do SUS."""
import unittest,tempfile,struct,csv,gzip,collections,json,sys,subprocess
from pathlib import Path
from gerar_catalogo import catalog,ROOT,MESES,INTERVALOS
from processar_rd import process_dbf,prepare_catalog,region,FIELDS,hashfile,process_file
from validar_sigtap_originais import read,records
from zipfile import ZipFile

def fixture(path,rows):
 lens=dict(CNES=7,MUNIC_MOV=6,MUNIC_RES=6,DIAG_PRINC=4,DT_INTER=8,IDENT=1,ANO_CMPT=4,MES_CMPT=2,PROC_REA=10,N_AIH=13)
 h=33+32*len(FIELDS);t=1+sum(lens[x] for x in FIELDS);head=bytearray(32);head[0]=3;struct.pack_into('<IHH',head,4,len(rows),h,t)
 with open(path,'wb') as f:
  f.write(head)
  for field in FIELDS:
   d=bytearray(32);d[:len(field)]=field.encode();d[11]=ord('C');d[16]=lens[field];f.write(d)
  f.write(b'\r')
  for status,r in rows:
   f.write(status.encode()+b''.join(str(r.get(k,'')).encode().ljust(lens[k],b' ') for k in FIELDS))
  f.write(b'\x1a')
class Tests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.dir=Path(self.t.name);self.cat,self.known=prepare_catalog(ROOT/'AC-BASE-01_preliminar.csv');self.pdr={r['municipio_cnes']:r['regiao'] for r in read(ROOT/'insumos/pdr_es_2024_derivado.csv')};self.base=dict(CNES='1234567',MUNIC_MOV='320320',MUNIC_RES='320016',DIAG_PRINC='Z000',DT_INTER='20231231',IDENT='1',ANO_CMPT='2024',MES_CMPT='01',PROC_REA='0406030014',N_AIH='1234567890123')
 def tearDown(self):self.t.cleanup()
 def test_catalog(self):
  r=catalog(INTERVALOS);self.assertEqual(len(r),7920);self.assertEqual(sum(x['elegivel_aih_principal'] for x in r),7720);self.assertEqual(self.cat['202401']['0406030014'],('AC1','AC2'));self.assertNotIn('0406010684',self.cat['202401']);self.assertNotIn('0406030162',self.cat['201401']);self.assertIn('0406030162',self.cat['202412'])
 def test_reader_overlap_no_cid_filter(self):
  p=self.dir/'RDES2401.dbf';fixture(p,[(' ',self.base),(' ',dict(self.base,N_AIH='2222222222222',PROC_REA='0406010927',DIAG_PRINC='I250')),('*',self.base),(' ',dict(self.base,IDENT='5')),(' ',dict(self.base,PROC_REA='0406010684')),(' ',dict(self.base,N_AIH='3333333333333',PROC_REA='0406039999'))]);c,q,x=process_dbf(p,'202401','ES',self.cat['202401'],self.known['202401'],self.pdr);self.assertEqual(q['aih_uniao'],2);self.assertEqual(q['linhas_familia'],3);self.assertEqual(q['aih_fora_cid_circulatorio'],1);self.assertEqual(x['0406039999'],1);self.assertEqual(q['excluidos'],1);self.assertEqual(set(k[2] for k in c),{'AC1','AC2','AC3'});self.assertEqual({k[7] for k in c},{'Norte'})
 def test_residency_outside(self):
  p=self.dir/'RDRJ2401.dbf';fixture(p,[(' ',dict(self.base,MUNIC_MOV='330455')),(' ',dict(self.base,MUNIC_RES='330455',MUNIC_MOV='330455'))]);c,q,_=process_dbf(p,'202401','RJ',self.cat['202401'],self.known['202401'],self.pdr);self.assertEqual(q['aih_uniao'],1);self.assertEqual({k[8] for k in c},{'UF_RJ'})
 def test_resume_hash(self):
  p=self.dir/'RDES2401.dbf';fixture(p,[(' ',self.base)]);out=self.dir/'out';row=dict(uf='ES',competencia='202401',caminho_dbc=p.name,sha256=hashfile(p));self.assertEqual(process_file(row,self.dir,out,self.cat,self.known,self.pdr,{'test':'fixture'}),'PROCESSADO');self.assertEqual(process_file(row,self.dir,out,self.cat,self.known,self.pdr,{'test':'fixture'}),'REUTILIZADO');with_bad=dict(row,sha256='0'*64);self.assertRaises(ValueError,process_file,with_bad,self.dir,out,self.cat,self.known,self.pdr,{'test':'fixture'})
 def test_missing_partitions(self):
  proc=self.dir/'absent';proc.mkdir();out=self.dir/'aggregate';r=subprocess.run([sys.executable,str(ROOT/'agregar_rd.py'),'--processamento',str(proc),'--saida',str(out)],capture_output=True,text=True);self.assertEqual(r.returncode,2);self.assertEqual(len(read(out/'AC-QA_cobertura_RD.csv')),3564);self.assertFalse((out/'AC-T01_estado_anual.csv').exists())
 def test_layout(self):
  p=self.dir/'sig.zip';with_layout='Coluna,Inicio,Fim\nCO_PROCEDIMENTO,1,10\nCO_MODALIDADE,11,12\nDT_COMPETENCIA,13,18\n';
  with ZipFile(p,'w') as z:z.writestr('rl_procedimento_modalidade_layout.txt',with_layout);z.writestr('rl_procedimento_modalidade.txt','040603001402202401\r\n')
  with ZipFile(p) as z:self.assertEqual(list(records(z,'rl_procedimento_modalidade',['CO_PROCEDIMENTO','CO_MODALIDADE'],'202401')),[('0406030014','02')])
if __name__=='__main__':unittest.main(verbosity=2)
