"""Contraprova do catálogo derivado nos 132 ZIP oficiais, sem downloads nem edição de fontes."""
from pathlib import Path
from zipfile import ZipFile
import argparse,csv,io,hashlib,collections
from gerar_catalogo import ROOT, MESES, FIXOS, memberships, write

def hashfile(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
 return h.hexdigest()
def read(p):
 with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def records(z,table,columns,month):
 # Os layouts do SIGTAP são a autoridade para os offsets; não se presumem posições fixas.
 names={Path(x).name:x for x in z.namelist() if not x.endswith('/')}
 layout=list(csv.DictReader(io.StringIO(z.read(names[table+'_layout.txt']).decode('latin1'))))
 pos={r['Coluna'].strip():slice(int(r['Inicio'])-1,int(r['Fim'])) for r in layout};size=max(x.stop for x in pos.values())
 if not set(columns)<=set(pos):raise ValueError(f'{table}: campos ausentes {set(columns)-set(pos)}')
 with z.open(names[table+'.txt']) as f:
  for raw in f:
   ln=raw.rstrip(b'\r\n')
   if len(ln)!=size:raise ValueError(f'{table}: comprimento {len(ln)} != {size}')
   if 'DT_COMPETENCIA' in pos and ln[pos['DT_COMPETENCIA']].decode('ascii')!=month:raise ValueError(f'{table}: competencia divergente')
   yield tuple(ln[pos[x]].decode('latin1').strip() for x in columns)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--manifesto',required=True,type=Path,help='entradas.csv de proveniencia SIGTAP (funcao=historico) ou modelo');p.add_argument('--raiz',required=True,type=Path);p.add_argument('--saida',required=True,type=Path);p.add_argument('--catalogo',type=Path,default=ROOT/'AC-BASE-01_preliminar.csv');a=p.parse_args()
 a.saida.mkdir(parents=True,exist_ok=False); manifest=[r for r in read(a.manifesto) if r.get('funcao','historico')=='historico'];m={r['competencia']:r for r in manifest};assert len(m)==len(manifest),'competências duplicadas'
 # Indexa nomes sob a custódia uma vez. Ambiguidade só é resolvida por hash previamente registrado.
 paths=collections.defaultdict(list)
 for f in a.raiz.rglob('*.zip'):paths[f.name].append(f)
 expected={(r['competencia'],r['codigo']):r for r in read(a.catalogo)}; qa=[]; diffs=[]; details=[]
 for mes in MESES:
  row=m.get(mes)
  if not row:qa.append(dict(competencia=mes,status='SEM_MANIFESTO',arquivo='',sha256='',detalhe=''));continue
  name=row['arquivo_oficial']; digest=row['sha256_entrada'].lower();matches=[f for f in paths[Path(name).name] if hashfile(f)==digest]
  if not matches:qa.append(dict(competencia=mes,status='ORIGINAL_NAO_LOCALIZADO_OU_HASH_DIVERGENTE',arquivo=name,sha256=digest,detalhe=''));continue
  try:
   with ZipFile(matches[0]) as z:
    procs=list(records(z,'tb_procedimento',['CO_PROCEDIMENTO','NO_PROCEDIMENTO','CO_COMPLEXIDADE'],mes)); by={c:(d,k) for c,d,k in procs}; assert len(by)==len(procs),'procedimentos duplicados'
    mod=collections.defaultdict(set);reg=collections.defaultdict(set)
    for c,v in records(z,'rl_procedimento_modalidade',['CO_PROCEDIMENTO','CO_MODALIDADE'],mes):mod[c].add(v)
    for c,v in records(z,'rl_procedimento_registro',['CO_PROCEDIMENTO','CO_REGISTRO'],mes):reg[c].add(v)
   expected_codes={c for (m,c),r in expected.items() if m==mes}; observed={c for c in by if memberships(c)}; issues=0
   for c in sorted(expected_codes|observed):
    old=expected.get((mes,c));present=c in by;desc,comp=by.get(c,('',''));mo=' '.join(sorted(mod[c])) if present else '';rg=' '.join(sorted(reg[c])) if present else ''
    eligible=int(present and '02' in mo.split() and '03' in rg.split());new=dict(competencia=mes,codigo=c,familias='|'.join(memberships(c)),presente=int(present),complexidade=comp,modalidade=mo,registro=rg,elegivel_aih_principal=eligible,descricao=desc,status='ORIGINAL_CONFERIDO_REVISAO_CLINICA_PENDENTE')
    details.append(new)
    checks={'presente':str(int(present)),'complexidade':comp,'modalidade':mo,'registro':rg,'descricao':desc,'elegivel_aih_principal':str(eligible)}
    for key,v in checks.items():
     if old is None or old.get(key,'')!=v:diffs.append(dict(competencia=mes,codigo=c,campo=key,derivado=old.get(key,'') if old else 'NAO_CATALOGADO',original=v));issues+=1
   qa.append(dict(competencia=mes,status='CONFERIDO_COM_DIVERGENCIA' if issues else 'CONFERIDO_SEM_DIVERGENCIA',arquivo=name,sha256=digest,detalhe=f'{issues} diferenças de atributos'))
  except Exception as e:qa.append(dict(competencia=mes,status='ERRO_LAYOUT_OU_LEITURA',arquivo=name,sha256=digest,detalhe=str(e)))
 write(a.saida/'AC-QA_SIGTAP_originais.csv',qa);write(a.saida/'AC-QA_SIGTAP_divergencias.csv',diffs,['competencia','codigo','campo','derivado','original']);write(a.saida/'AC-BASE-01_contraprova_originais.csv',details,['competencia','codigo','familias','presente','complexidade','modalidade','registro','elegivel_aih_principal','descricao','status'])
 ok=sum(r['status']=='CONFERIDO_SEM_DIVERGENCIA' for r in qa);print(f'SIGTAP sem divergência: {ok}/132; não equivale à aprovação clínica.');return 0 if ok==132 else 2
if __name__=='__main__':raise SystemExit(main())
