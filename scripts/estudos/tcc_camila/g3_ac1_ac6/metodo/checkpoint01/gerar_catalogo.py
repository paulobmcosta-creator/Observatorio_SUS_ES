"""Deriva catálogo candidato mensal do produto histórico já adquirido; não promove D a definitivo."""
from pathlib import Path
import csv, gzip, hashlib, collections
ROOT=Path(__file__).resolve().parent
INTERVALOS=ROOT.parents[5]/'resultados_publicos/tcc_camila/arquivos_homologados/07_DOCUMENTACAO_METODOLOGICA/intervalos_sigtap.csv.gz'
MESES=[f'{y}{m:02d}' for y in range(2014,2025) for m in range(1,13)]
FIXOS={
'AC2':'0406030014 0406030022 0406030030 0406030049 0406030065 0406030073',
'AC3':'0406010927 0406010935 0406010943 0406010951',
'AC4':'0406010617 0406010625 0406010633 0406010641 0406010650 0406010668 0406010676',
'AC5':'0406020043 0406020051 0406020124 0406020302 0406020310 0406020329 0406020337 0406020345 0406020353 0406020361 0406020370 0406020388 0406020418 0406020426 0406020434 0406020442 0406020450 0406020485 0406020582',
'AC6':'0406040052 0406040060 0406040079 0406040087 0406040095 0406040109 0406040117 0406040125 0406040133 0406040150 0406040168 0406040176 0406040184 0406040281'}
FIXOS={k:set(v.split()) for k,v in FIXOS.items()}
FAMILIAS=['AC1',*FIXOS]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(path,rows,fields=None):
 rows=list(rows)
 if fields is None: fields=list(rows[0]) if rows else []
 with Path(path).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def memberships(c):return (['AC1'] if c.startswith('040603') else [])+[k for k,v in FIXOS.items() if c in v]
def catalog(path):
 b=Path(path).read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='596c6ce2dff9fa05826c68d33acef5749be90700','Blob original divergente'
 with gzip.open(path,'rt',encoding='utf-8') as f: src=list(csv.DictReader(f))
 expanded={}
 for r in src:
  c=r['codigo']; fam=memberships(c)
  if not fam:continue
  months=[m for m in MESES if r['inicio']<=m<=r['fim']]
  assert len(months)==int(r['meses']),(c,r['inicio'],r['fim'])
  for m in months:
   assert (m,c) not in expanded,(m,c)
   expanded[m,c]=dict(competencia=m,codigo=c,familias='|'.join(fam),presente=r['presente'],complexidade=r['complexidade'],modalidade=r['modalidade'],registro=r['registro'],elegivel_aih_principal=int(r['presente']=='1' and '02' in r['modalidade'].split() and '03' in r['registro'].split()),descricao=r['descricao'],versao_atributos=r['versao_atributos'],classe_origem=r['classe'],status='CANDIDATO_REVISAO_CLINICA_E_ORIGINAIS')
 codes={c for m,c in expanded}; assert len(codes)==60 and set.union(*FIXOS.values())<=codes
 assert set(expanded)=={(m,c) for m in MESES for c in codes}
 assert all(r['classe_origem']=='D' for r in expanded.values())
 return [expanded[k] for k in sorted(expanded)]
def main():
 rows=catalog(INTERVALOS);write(ROOT/'AC-BASE-01_preliminar.csv',rows)
 bycode=collections.defaultdict(list)
 for r in rows:bycode[r['codigo']].append(r)
 summary=[]
 for c,rs in sorted(bycode.items()):
  eligible=[r for r in rs if r['elegivel_aih_principal']];present=[r for r in rs if r['presente']=='1'];summary.append(dict(codigo=c,familias=rs[0]['familias'],meses_catalogados=len(rs),meses_presente=len(present),meses_aih_principal=len(eligible),inicio_presente=present[0]['competencia'] if present else '',fim_presente=present[-1]['competencia'] if present else '',complexidades='|'.join(sorted({r['complexidade'] for r in present})),descricao_ultima=present[-1]['descricao'] if present else '',status='PROVISORIO'))
 write(ROOT/'AC-QA_catalogo_por_codigo.csv',summary)
 summary=[]
 for fam in FAMILIAS:
  rr=[r for r in rows if fam in r['familias'].split('|')]; present=[r for r in rr if r['presente']=='1']; el=[r for r in rr if r['elegivel_aih_principal']];summary.append(dict(familia=fam,codigos=len({r['codigo'] for r in rr}),celulas_codigo_mes=len(rr),presentes=len(present),elegiveis_aih_principal=len(el),nao_vigentes=len(rr)-len(present),meses_com_dominio=len({r['competencia'] for r in el}),celulas_media_complexidade=sum(r['complexidade']=='2' for r in el),celulas_alta_complexidade=sum(r['complexidade']=='3' for r in el),status='CATALOGO_DERIVADO_VERIFICADO; PRODUCAO_NAO_PROCESSADA; AC1_COMPLETUDE_DINAMICA_PENDENTE' if fam=='AC1' else 'CATALOGO_DERIVADO_VERIFICADO; PRODUCAO_NAO_PROCESSADA'))
 write(ROOT/'AC-QA_catalogo_por_familia.csv',summary);print(*summary,sep='\n')
if __name__=='__main__':main()
