"""Agrega somente competências com 27 partições íntegras, sem transformar ausência de arquivo em zero."""
from pathlib import Path
import argparse,collections,csv,gzip,json
from processar_rd import UFS,MESES,FAMILIAS,is_es_region,hashfile,write

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--processamento',type=Path,required=True);p.add_argument('--saida',type=Path,required=True);a=p.parse_args();a.saida.mkdir(parents=True,exist_ok=False)
 coverage=[];complete=[];identities=set()
 for m in MESES:
  valid=[]
  for u in UFS:
   d=a.processamento/'particoes'/u/m;rec=d/'recibo.json';status='AUSENTE';j=None
   if rec.exists():
    try:
     j=json.loads(rec.read_text(encoding='utf8'));assert j['uf']==u and j['competencia']==m;assert set(j['saidas'])=={'celulas.csv.gz','exclusoes_codigo.csv'};assert all(hashfile(d/n)==h for n,h in j['saidas'].items());status='INTEGRO';identities.add(json.dumps(j['identidade'],sort_keys=True));valid.append(d)
    except Exception:status='DIVERGENTE'
   coverage.append(dict(competencia=m,uf=u,status=status,candidatos_fora_elegibilidade=j['controles'].get('candidatos_fora_elegibilidade',0) if status=='INTEGRO' else '',aih_uniao=j['controles'].get('aih_uniao',0) if status=='INTEGRO' else ''))
  if len(valid)==27:complete.append((m,valid))
 write(a.saida/'AC-QA_cobertura_RD.csv',coverage);assert len(identities)<=1,'Identidades diferentes: não agregar';months={m for m,_ in complete};years={y for y in range(2014,2025) if all(f'{y}{m:02d}' in months for m in range(1,13))};print(f'Competências completas: {len(months)}/132; anos completos: {len(years)}/11')
 if not complete:return 2
 od=collections.Counter();cn=collections.Counter();code=collections.Counter();north_dest=collections.Counter();control=collections.Counter()
 for m,dirs in complete:
  for d in dirs:
   j=json.loads((d/'recibo.json').read_text(encoding='utf8'));control[m,'linhas_familia']+=j['controles'].get('linhas_familia',0)
   with gzip.open(d/'celulas.csv.gz','rt',encoding='utf8') as f:
    for r in csv.DictReader(f):
     assert r['competencia']==m and r['uf_arquivo']==j['uf'];n=int(r['aih']);fam=r['familia'];rr,ra=r['regiao_res'],r['regiao_at'];od[m,fam,rr,ra]+=n;code[m,fam,r['codigo'],r['uf_arquivo'],r['uf_res']]+=n
     if r['uf_arquivo']=='ES':cn[m,fam,r['cnes'],r['municipio_at'],ra]+=n
     if rr=='Norte' and ra!='Norte':north_dest[m,fam,ra]+=n
 for m in months:assert sum(n for (mm,*_),n in od.items() if mm==m)==control[m,'linhas_familia'],f'margens {m}'
 def save_counter(name,c,fields):write(a.saida/name,[dict(zip([*fields,'aih'],(*k,n))) for k,n in sorted(c.items())],[*fields,'aih'])
 save_counter('AC-BASE-02_localizada_mensal.csv',cn,['competencia','familia','cnes','municipio_at','regiao_at']);save_counter('AC-BASE-03_OD_mensal.csv',od,['competencia','familia','regiao_res','regiao_at']);save_counter('AC-QA_procedimento_uf.csv',code,['competencia','familia','codigo','uf_arquivo','uf_res']);save_counter('AC-T05_Norte_destinos_mensais.csv',north_dest,['competencia','familia','destino']);
 # Anuais somente anos completos. AC1 e AC2 nunca são somados como total de famílias.
 annual=collections.Counter();
 for (m,f,r,t),n in od.items():
  if int(m[:4]) in years:annual[int(m[:4]),f,r,t]+=n
 state=[];region=[];regions=['Central','Metropolitana','Norte','Sul']
 for y in sorted(years):
  for f in FAMILIAS:
   pairs={(r,t):n for (yy,ff,r,t),n in annual.items() if yy==y and ff==f};resident=sum(n for (r,t),n in pairs.items() if is_es_region(r));local=sum(n for (r,t),n in pairs.items() if is_es_region(t));out=sum(n for (r,t),n in pairs.items() if is_es_region(r) and t.startswith('UF_'));inflow=sum(n for (r,t),n in pairs.items() if r.startswith('UF_') and is_es_region(t));unknown=sum(n for (r,t),n in pairs.items() if r=='INDETERMINADA' and is_es_region(t));inside=sum(n for (r,t),n in pairs.items() if is_es_region(r) and is_es_region(t));assert resident==inside+out and local==inside+inflow+unknown
   state.append(dict(ano=y,familia=f,aih_residentes=resident,aih_atendidas_es=local,aih_residentes_no_es=inside,evasao_uf=out,atracao_uf=inflow,origem_ignorada=unknown,evasao_pct=100*out/resident if resident else '',atracao_pct=100*inflow/local if local else ''))
   for r in regions:
    res=sum(n for (o,t),n in pairs.items() if o==r);at=sum(n for (o,t),n in pairs.items() if t==r);own=pairs.get((r,r),0);ev_other=sum(n for (o,t),n in pairs.items() if o==r and t in regions and t!=r);ev_uf=sum(n for (o,t),n in pairs.items() if o==r and t.startswith('UF_'));dest_ign=res-own-ev_other-ev_uf;at_other=sum(n for (o,t),n in pairs.items() if t==r and o in regions and o!=r);at_uf=sum(n for (o,t),n in pairs.items() if t==r and o.startswith('UF_'));orig_ign=at-own-at_other-at_uf;assert min(dest_ign,orig_ign)>=0
    region.append(dict(ano=y,familia=f,regiao=r,aih_residentes=res,aih_atendidas=at,propria=own,outra_regiao_es=ev_other,outra_uf=ev_uf,destino_indeterminado=dest_ign,atracao_outra_regiao=at_other,atracao_outra_uf=at_uf,origem_indeterminada=orig_ign,retencao_pct=100*own/res if res else '',evasao_conhecida_pct=100*(ev_other+ev_uf)/res if res else '',evasao_dos_destinos_comparaveis_pct=100*(ev_other+ev_uf)/(res-dest_ign) if res-dest_ign else '',atracao_conhecida_pct=100*(at_other+at_uf)/at if at else '',atracao_das_origens_comparaveis_pct=100*(at_other+at_uf)/(at-orig_ign) if at-orig_ign else ''))
 if state:write(a.saida/'AC-T01_estado_anual.csv',state);write(a.saida/'AC-T02_T03_T04_regiao_anual.csv',region);save_counter('AC-T28_OD_anual.csv',annual,['ano','familia','regiao_res','regiao_at'])
 (a.saida/'STATUS.txt').write_text(f'Competências completas: {len(months)}/132; anos completos: {len(years)}/11. Resultados candidatos; não liberados até contraprova SIGTAP, revisão clínica, tratamento de códigos incompatíveis e controle de qualidade final.\n',encoding='utf8');return 0 if len(months)==132 else 2
if __name__=='__main__':raise SystemExit(main())
