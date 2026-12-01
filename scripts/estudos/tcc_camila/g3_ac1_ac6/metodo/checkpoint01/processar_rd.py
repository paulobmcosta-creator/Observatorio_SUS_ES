"""Complementação AC1–AC6: RD por PROC_REA, IDENT=1, sem filtro de CID, com recibos e agregação."""
from pathlib import Path
import argparse,csv,gzip,hashlib,json,struct,tempfile,subprocess,sys,shutil,collections,os,re,datetime
import numpy as np
from gerar_catalogo import ROOT,MESES,FAMILIAS,write
from validar_sigtap_originais import hashfile,read
UFMAP=dict(zip('11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53'.split(),'RO AC AM RR PA AP TO MA PI CE RN PB PE AL SE BA MG ES RJ SP PR SC RS MS MT GO DF'.split()))
UFS=sorted(UFMAP.values());FIELDS='CNES MUNIC_MOV MUNIC_RES DIAG_PRINC DT_INTER IDENT ANO_CMPT MES_CMPT PROC_REA N_AIH'.split(); CELL_FIELDS='competencia uf_arquivo familia codigo cnes municipio_res municipio_at regiao_res regiao_at uf_res ano_admissao cid_circulatorio aih'.split()

def read_dbf(path,cols=FIELDS,block=100000):
 with Path(path).open('rb') as f:
  header=f.read(32);n,h,t=struct.unpack_from('<IHH',header,4);offset=1;schema={}
  while f.tell()<h:
   desc=f.read(1)
   if desc==b'\r':break
   desc+=f.read(31); name=desc[:11].split(b'\0')[0].decode('ascii').strip();length=desc[16];schema[name]=(offset,length);offset+=length
  if set(cols)-schema.keys():raise ValueError(f'Campos ausentes: {set(cols)-schema.keys()}')
  if offset!=t:raise ValueError('Comprimento DBF divergente')
  dtype=np.dtype(dict(names=['estado',*cols],formats=['S1',*[f'S{schema[c][1]}' for c in cols]],offsets=[0,*[schema[c][0] for c in cols]],itemsize=t)); f.seek(h)
  remaining=n
  while remaining:
   count=min(block,remaining);buf=f.read(count*t)
   if len(buf)!=count*t:raise ValueError('DBF truncado')
   yield np.frombuffer(buf,dtype=dtype);remaining-=count

def norm(b):return b.decode('latin1').strip() if isinstance(b,(bytes,np.bytes_)) else str(b).strip()
def region(m,pdr,uf=None):
 if not re.fullmatch(r'\d{6}',m):return 'ES_SEM_REGIAO' if uf=='ES' else 'INDETERMINADA' if uf is None else 'UF_'+uf
 if uf is not None and UFMAP.get(m[:2])!=uf:return 'ES_SEM_REGIAO' if uf=='ES' else 'UF_'+uf
 if m in pdr:return pdr[m]
 u=UFMAP.get(m[:2]);return 'ES_SEM_REGIAO' if u=='ES' else 'UF_'+u if u else 'INDETERMINADA'
def is_es_region(r):return r in {'Central','Metropolitana','Norte','Sul','ES_SEM_REGIAO'}
def prepare_catalog(path):
 d=collections.defaultdict(dict);known=collections.defaultdict(set)
 for r in read(path):
  m,c=r['competencia'],r['codigo'];assert m in MESES and re.fullmatch(r'\d{10}',c);assert c not in known[m],(m,c);known[m].add(c)
  if r['elegivel_aih_principal']=='1':d[m][c]=tuple(r['familias'].split('|'))
 assert set(d)==set(MESES),'catálogo incompleto por competência'
 for m,cs in d.items():assert set(FAMILIAS)<=set(x for fs in cs.values() for x in fs)
 return d,known

def process_dbf(path,month,uf,cat,known,pdr):
 counts=collections.Counter();qa=collections.Counter();invalid=collections.Counter();seen_aih=set();eligible=np.array([c.encode() for c in cat],dtype='S10');candidates=np.array([c.encode() for c in known],dtype='S10')
 for a in read_dbf(path):
  active=a['estado']==b' ';deleted=a['estado']==b'*';assert (active|deleted).all(),'status DBF inválido';qa['registros']+=len(a);qa['ativos']+=int(active.sum());qa['excluidos']+=int(deleted.sum())
  if not ((np.char.strip(a['ANO_CMPT'][active])==month[:4].encode()) & (np.char.strip(a['MES_CMPT'][active])==month[4:].encode())).all():raise ValueError('Competência RD divergente')
  main=active & (np.char.strip(a['IDENT'])==b'1');qa['ident1']+=int(main.sum());proc=np.char.strip(a['PROC_REA']);cand=main & (np.isin(proc,candidates)|np.char.startswith(proc,b'040603'));selected=main & np.isin(proc,eligible)
  for b in a[cand & ~selected]:
   res=norm(b['MUNIC_RES']);at=norm(b['MUNIC_MOV']);
   if uf=='ES' or res.startswith('32'):invalid[norm(b['PROC_REA'])]+=1
  for b in a[selected]:
   res,at=norm(b['MUNIC_RES']),norm(b['MUNIC_MOV']);ur=UFMAP.get(res[:2],'INDETERMINADA') if re.fullmatch(r'\d{6}',res) else 'INDETERMINADA'
   if uf!='ES' and ur!='ES':continue
   qa['aih_uniao']+=1
   num=norm(b['N_AIH']);qa['aih_numero_ausente']+=int(not num or not num.isdigit());qa['aih_numero_repetido_na_particao']+=int(bool(num) and num in seen_aih)
   if num:seen_aih.add(num)
   rr,ra=region(res,pdr),region(at,pdr,uf);qa['municipio_at_uf_divergente']+=int(UFMAP.get(at[:2])!=uf);qa['residencia_indeterminada']+=int(ur=='INDETERMINADA');qa['es_sem_regiao_res']+=int(rr=='ES_SEM_REGIAO');qa['es_sem_regiao_at']+=int(ra=='ES_SEM_REGIAO')
   code=norm(b['PROC_REA']);cn=norm(b['CNES']);ad=norm(b['DT_INTER']);
   try:ad=str(datetime.datetime.strptime(ad,'%Y%m%d').year) if re.fullmatch(r'\d{8}',ad) else 'IGNORADO'
   except ValueError:ad='IGNORADO'
   cid=norm(b['DIAG_PRINC']);circ=int(re.fullmatch(r'I\d{2}[0-9A-Z]?',cid) is not None)
   qa['aih_fora_cid_circulatorio']+=1-circ
   for fam in cat[code]:counts[(month,uf,fam,code,cn,res,at,rr,ra,ur,ad,circ)]+=1
   qa['linhas_familia']+=len(cat[code])
 assert qa['registros']==qa['ativos']+qa['excluidos'];assert sum(counts.values())==qa['linhas_familia'];qa['candidatos_fora_elegibilidade']=sum(invalid.values());return counts,dict(qa),invalid

def process_file(row,root,out,cat,known,pdr,identity):
 uf,m=row['uf'],row['competencia'];p=(root/row['caminho_dbc']).resolve();digest=row['sha256'].lower();assert re.fullmatch('[0-9a-f]{64}',digest),'SHA-256 inválido';name=p.stem.upper();assert name=='RD'+uf+m[2:],f'Nome/competência divergente: {p.name}'
 dest=out/'particoes'/uf/m;rec=dest/'recibo.json';files=['celulas.csv.gz','exclusoes_codigo.csv'];
 if rec.exists():
  j=json.loads(rec.read_text(encoding='utf8'))
  if j['origem_sha256']!=digest or j['identidade']!=identity or any(hashfile(dest/f)!=j['saidas'][f] for f in files):raise ValueError('Recibo existente divergente; usar nova área de saída')
  return 'REUTILIZADO'
 if dest.exists():raise ValueError('Partição incompleta existente; revisar manualmente em vez de sobrescrever')
 if hashfile(p)!=digest:raise ValueError('Hash original divergente')
 dest.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
  t=Path(tmp);dbf=p
  if p.suffix.lower()=='.dbc':
   shutil.copyfile(p,t/'original.dbc');subprocess.run([sys.executable,'-c',"from pyreaddbc.readdbc import _dbc2dbf; _dbc2dbf('original.dbc','leitura.dbf')"],cwd=t,check=True);dbf=t/'leitura.dbf'
  elif p.suffix.lower()!='.dbf':raise ValueError('Extensão não suportada')
  counts,qa,invalid=process_dbf(dbf,m,uf,cat[m],known[m],pdr);stage=t/'saida';stage.mkdir()
  with gzip.open(stage/files[0],'wt',encoding='utf-8',newline='') as f:
   w=csv.writer(f);w.writerow(CELL_FIELDS);w.writerows((*k,n) for k,n in sorted(counts.items()))
  write(stage/files[1],[dict(competencia=m,uf=uf,codigo=c,aih=n) for c,n in sorted(invalid.items())],['competencia','uf','codigo','aih'])
  receipt=dict(uf=uf,competencia=m,arquivo=p.name,origem_sha256=digest,identidade=identity,controles=qa,saidas={f:hashfile(stage/f) for f in files});(stage/'recibo.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False),encoding='utf8');os.replace(stage,dest)
 return 'PROCESSADO'

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--inventario',required=True,type=Path);p.add_argument('--raiz-rd',required=True,type=Path);p.add_argument('--saida',required=True,type=Path);p.add_argument('--catalogo',type=Path,default=ROOT/'AC-BASE-01_preliminar.csv');p.add_argument('--pdr',type=Path,default=ROOT/'insumos/pdr_es_2024_derivado.csv');p.add_argument('--competencia');p.add_argument('--uf',choices=UFS);p.add_argument('--limite',type=int);a=p.parse_args();a.saida.mkdir(parents=True,exist_ok=True)
 rows=read(a.inventario);need={'uf','competencia','caminho_dbc','sha256'};assert rows and need<=set(rows[0]),'Inventário deve conter hashes de custódia, não hashes recém-criados'
 inv={}
 for row in rows:
  if row['uf'] not in UFS or row['competencia'] not in MESES:continue
  key=(row['uf'],row['competencia']);assert key not in inv,f'Duplicidade inventário: {key}';inv[key]=row
 cat,known=prepare_catalog(a.catalogo);pdr={r['municipio_cnes']:r['regiao'] for r in read(a.pdr)};assert len(pdr)==78 and collections.Counter(pdr.values())=={'Norte':14,'Central':15,'Metropolitana':23,'Sul':26}; identity={x:hashfile(v) for x,v in [('catalogo',a.catalogo),('pdr',a.pdr),('script',Path(__file__))]};qa=[];n=0
 for m in MESES:
  for u in UFS:
   row=inv.get((u,m));attempt=not ((a.competencia and m!=a.competencia) or (a.uf and u!=a.uf) or (a.limite is not None and n>=a.limite));status='SEM_INVENTARIO' if row is None else 'NAO_EXECUTADO';error=''
   if row and attempt:
    n+=1
    try:status=process_file(row,a.raiz_rd,a.saida,cat,known,pdr,identity);print(u,m,status,flush=True)
    except Exception as e:status='ERRO';error=str(e);print(u,m,status,error,flush=True)
   qa.append(dict(uf=u,competencia=m,status=status,erro=error))
 write(a.saida/'AC-QA_execucao.csv',qa);print('Processamento por partição; use agregar_rd.py para auditar recibos. Nenhuma inferência de zero a partir de partição ausente.')
if __name__=='__main__':main()
