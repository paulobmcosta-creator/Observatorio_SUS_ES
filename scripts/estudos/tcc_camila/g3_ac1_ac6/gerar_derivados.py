from pathlib import Path
import csv, sys, zipfile, hashlib, io, json
import pandas as pd
import numpy as np
Z=Path(sys.argv[1]); O=Path(sys.argv[2]); O.mkdir(parents=True,exist_ok=True)
reconstruido=Z.is_dir()
class LeitorReconstruido:
    """Lê intermediários locais produzidos por reconstruir_fontes.py."""
    def read(self,n):return (Z/n).read_bytes()
z=LeitorReconstruido() if reconstruido else zipfile.ZipFile(Z)
expected='1c4ef8c12e4334494ca8413436d7e54f369eaeddb2637b6a1314569c614a5450'
checks=[]
def check(name,condition,n=None):
    checks.append({'controle':name,'chaves':n,'resultado':'IGUAL' if condition else 'DIVERGENCIA'}); assert condition,name
def read(n):return pd.read_csv(io.BytesIO(z.read(n)),compression='gzip' if n.endswith('.gz') else None,dtype=str,keep_default_na=False)
def save(df,n):df.to_csv(O/n,index=False,encoding='utf-8',lineterminator='\n')
def h(b):return hashlib.sha256(b).hexdigest()
if reconstruido:
    from reconstruir_fontes import digest
    sealed=['AC-QA/RD_cobertura_recibos.csv','AC-QA/SIGTAP_contraprova.csv',
            'AC-QA/piloto_validado.json','AC-QA/RD_contraprova_SQL.csv',
            'produtos/AC-BASE-01_catalogo_mensal.csv.gz','produtos/AC-BASE-02_localizacao_mensal.csv.gz',
            'produtos/AC-BASE-03_origem_destino.csv.gz','produtos/AC_codigos_por_competencia.csv',
            'produtos/AC-T01_serie_estadual.csv','produtos/AC-T04_retencao_evasao_atracao.csv']
    check('insumos da reconstrução presentes',all((Z/n).is_file() for n in sealed),len(sealed))
    identidade=json.loads((Z/'AC-QA/identidade.json').read_text(encoding='utf8'))
    bases=['produtos/AC-BASE-01_catalogo_mensal.csv.gz','AC-QA/SIGTAP_dominio_integral.csv.gz',
           'AC-QA/dominio_municipal.csv','AC-QA/residuais_oficiais.csv']
    check('identidade de entradas usada na leitura RD',all(identidade[Path(n).name]==digest(Z/n) for n in bases),len(bases))
    actual=[(n,(Z/n).stat().st_size,digest(Z/n)) for n in sealed]
    with (O/'PROVENIENCIA_RECONSTRUCAO.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['arquivo','bytes','sha256'])
        writer.writerows(actual)
    check('manifesto da reconstrução',all((Z/n).stat().st_size==b and digest(Z/n)==h for n,b,h in actual),len(actual))
else:
    check('SHA256 ZIP',h(Z.read_bytes())==expected)
    check('CRC ZIP',z.testzip() is None)
    m=read('MANIFESTO_SHA256.csv')
    check('manifesto principal',all(len(z.read(r.arquivo))==int(r.bytes) and h(z.read(r.arquivo))==r.sha256 for r in m.itertuples()),len(m))
# coverage verification from supplied receipts (not independent raw-file audit)
cover=read('AC-QA/RD_cobertura_recibos.csv')
check('RD cobertura 27 x 132',len(cover)==3564 and cover.uf.nunique()==27 and cover.competencia.nunique()==132 and not cover.duplicated(['uf','competencia']).any() and cover.groupby('competencia').uf.nunique().eq(27).all(),len(cover))
check('RD hashes historicos e lidos (recibos)',cover.sha256_historico.eq(cover.sha256_lido).all(),len(cover))
sg=read('AC-QA/SIGTAP_contraprova.csv');check('SIGTAP contraprova documentada',len(sg)==132 and sg.competencia.nunique()==132 and sg.divergencias.eq('0').all(),len(sg))
pil=json.loads(z.read('AC-QA/piloto_validado.json'));check('piloto documentado',pil['particoes']==81 and pil['controles_pareados']==972 and pil['diferencas']==0,972)
sql=read('AC-QA/RD_contraprova_SQL.csv');check('SQL contraprova documentada',len(sql)==3 and sql.diferencas.eq('0').all(),3)
# Campo aih_uniao é contador esparso: AC-REP/consolidar.py usa qa.get('aih_uniao',0); os 3564 recibos estão presentes e conferidos.
check('RD totais dos recibos',int(cover.registros.astype(int).sum())==133176970 and int(cover.selecionados_brasil.astype(int).sum())==1716550 and int(cover.aih_uniao.replace('', '0').astype(int).sum())==48242,len(cover))
cat=read('produtos/AC-BASE-01_catalogo_mensal.csv.gz');check('catalogo mensal',len(cat)==7920 and not cat.duplicated(['competencia','codigo']).any(),len(cat));
fixed5=set(cat.loc[cat.familias=='AC5','codigo']);fixed6=set(cat.loc[cat.familias=='AC6','codigo']);mixed=set('0406040052 0406040060 0406040079 0406040109 0406040117 0406040125'.split()); patch={'0406020302'}; embo={'0406020124'}
check('particao de codigos',len(fixed5)==19 and len(fixed6)==14 and mixed<=fixed6 and len(fixed6-mixed)==8 and patch<=fixed5 and embo<=fixed5)
parts={'AC5':fixed5,'AC5_sem_0406020302':fixed5-patch,'AC5_0406020302':patch,'AC5_complexidade_3':fixed5,'AC6':fixed6,'AC6a':fixed6-mixed,'AC6b':mixed}
months=sorted(cat.competencia.unique());check('132 meses consecutivos',months==list(pd.period_range('2014-01','2024-12',freq='M').strftime('%Y%m')),len(months));
for f,codes in [('AC5',fixed5),('AC6',fixed6)]:
 c=cat[cat.codigo.isin(codes)];check(f+' elegibilidade integral',len(c)==132*len(codes) and c.elegivel_aih_principal.eq('1').all(),len(c))
d=read('produtos/AC-BASE-03_origem_destino.csv.gz');d['aih']=d.aih.astype(int);d=d[d.familia.isin(['AC5','AC6'])].copy();check('chaves OD unicas',not d.duplicated([c for c in d if c!='aih']).any(),len(d));check('contagens positivas',d.aih.gt(0).all());check('universo ES e territórios conhecidos',((d.uf_res=='ES')|(d.uf_atendimento=='ES')).all() and not d.regiao_res.str.contains('IGNOR|SEM_REGIAO').any() and not d.regiao_at.str.contains('IGNOR|SEM_REGIAO').any())
regs=['Norte','Central','Metropolitana','Sul']; columns=['residentes_es','atendidas_es','residentes_atendidos_es','evasao_interestadual','atracao_interestadual','aih_uniao']
def metrics(x):
 r=x.uf_res.eq('ES');a=x.uf_atendimento.eq('ES');q=x.aih
 return dict(zip(columns,[int(q[r].sum()),int(q[a].sum()),int(q[r&a].sum()),int(q[r&~a].sum()),int(q[a&~r].sum()),int(q.sum())]))
def pct(a,b):return 100*a/b if b else np.nan
def regional(x,reg):
 r=x.uf_res.eq('ES')&x.regiao_res.eq(reg);a=x.uf_atendimento.eq('ES')&x.regiao_at.eq(reg);er=r&x.uf_atendimento.eq('ES')&~a;ei=r&x.uf_atendimento.ne('ES');ar=a&x.uf_res.eq('ES')&~r;ai=a&x.uf_res.ne('ES');q=x.aih
 vals=[int(q[m].sum()) for m in [r,a,r&a,er,ei,ar,ai]]; nr,na,ret,evr,evi,atr,ati=vals
 assert nr==ret+evr+evi and na==ret+atr+ati
 return dict(zip(['residentes','atendidas','retidas','evasao_interregional','evasao_interestadual','atracao_interregional','atracao_interestadual'],vals))|{'den_destinos_total':nr,'den_destinos_comparaveis':nr,'den_origens_total':na,'den_origens_comparaveis':na,'retencao_pct':pct(ret,nr),'evasao_pct':pct(evr+evi,nr),'atracao_pct':pct(atr+ati,na)}
allx=[];state=[];regio=[];dest=[];od=[]
for k,codes in parts.items():
 x=d[d.codigo.isin(codes)].copy()
 if k=='AC5_complexidade_3':x=x[x.complexidade=='3'].copy()
 x['estrato']=k;allx.append(x)
 for freq, periods in [('mensal',months),('anual',[str(a) for a in range(2014,2025)]),('acumulado',['2014-2024'])]:
  for p in periods:
   s=x if freq=='acumulado' else x[x.competencia.str.startswith(p)]
   key={'frequencia':freq,'periodo':p,'estrato':k}; a=metrics(s);state.append(key|a|{'retencao_estadual_pct':pct(a['residentes_atendidos_es'],a['residentes_es']),'evasao_interestadual_pct':pct(a['evasao_interestadual'],a['residentes_es']),'atracao_interestadual_pct':pct(a['atracao_interestadual'],a['atendidas_es'])});
   for reg in regs: regio.append(key|{'regiao':reg}|regional(s,reg))
   n=s[(s.uf_res=='ES')&(s.regiao_res=='Norte')];den=int(n.aih.sum()); known=int(n.loc[n.regiao_at!='Norte','aih'].sum());
   for dst in regs+['Outra UF']:
    q=int(n.loc[n.uf_atendimento.ne('ES') if dst=='Outra UF' else (n.uf_atendimento.eq('ES')&n.regiao_at.eq(dst)),'aih'].sum());dest.append(key|{'destino':dst,'aih':q,'den_residentes_norte':den,'den_saidas':known,'pct_residentes':pct(q,den),'pct_saidas':pct(q,known) if dst!='Norte' else np.nan})
   if freq!='mensal':
    for (orig,dst),v in s.groupby(['regiao_res','regiao_at']).aih.sum().items():od.append(key|{'regiao_res':orig,'regiao_at':dst,'aih':int(v)})
S=pd.DataFrame(state);R=pd.DataFrame(regio);D=pd.DataFrame(dest);OD=pd.DataFrame(od);X=pd.concat(allx,ignore_index=True)
# Verify all original family/month totals and independent split from code-month table
C=read('produtos/AC_codigos_por_competencia.csv');C=C[C.codigo.isin(fixed5|fixed6)].copy();C[columns]=C[columns].astype(int)
for k,codes in parts.items():
 c=C[C.codigo.isin(codes)].copy();
 if k=='AC5_complexidade_3':c=c[c.complexidade=='3']
 want=c.groupby('competencia')[columns].sum().reindex(months,fill_value=0);got=S[(S.frequencia=='mensal')&(S.estrato==k)].set_index('periodo')[columns].reindex(months);check(k+' OD versus codigo-mes 6 margens',(want.values==got.values).all(),len(months)*6)
# reconcile each family to the original regional and state tables, across all years
T=read('produtos/AC-T01_serie_estadual.csv');T=T[T.familia.isin(['AC5','AC6'])];t=S[(S.frequencia=='anual')&S.estrato.isin(['AC5','AC6'])].merge(T,left_on=['periodo','estrato'],right_on=['ano_processamento','familia'],suffixes=('_novo','_orig'));check('T01 original',len(t)==22 and all((t[c+'_novo'].astype(int)==t[c+'_orig'].astype(int)).all() for c in columns),len(t)*6)
T4=read('produtos/AC-T04_retencao_evasao_atracao.csv');T4=T4[T4.familia.isin(['AC5','AC6'])];r=R[(R.frequencia=='anual')&R.estrato.isin(['AC5','AC6'])].merge(T4,left_on=['periodo','estrato','regiao'],right_on=['ano_processamento','familia','regiao'],suffixes=('_novo','_orig')); rc=['residentes','atendidas','retidas','evasao_interregional','evasao_interestadual','atracao_interregional','atracao_interestadual','den_destinos_total','den_destinos_comparaveis','den_origens_total','den_origens_comparaveis'];check('T04 original',len(r)==88 and all((r[c+'_novo'].astype(int)==r[c+'_orig'].astype(int)).all() for c in rc),len(r)*len(rc))
# independent location projection (ES perspective)
L=read('produtos/AC-BASE-02_localizacao_mensal.csv.gz');L['aih']=L.aih.astype(int);L=L[(L.uf_atendimento=='ES')&L.familia.isin(['AC5','AC6'])];
for k,codes in parts.items():
 l=L[L.codigo.isin(codes)]; l=l[l.complexidade=='3'] if k=='AC5_complexidade_3' else l
 want=l.groupby(['competencia','regiao_at']).aih.sum();got=R[(R.frequencia=='mensal')&(R.estrato==k)].set_index(['periodo','regiao']).atendidas;check(k+' OD versus BASE-02 regional',(want.reindex(got.index,fill_value=0).values==got.values).all() and want.sum()==got.sum(),len(got))
# arithmetic partitions, no percentage summation
for table,keys,cols in [(S,['frequencia','periodo'],columns),(R,['frequencia','periodo','regiao'],rc),(D,['frequencia','periodo','destino'],['aih'])]:
 for full,a,b in [('AC5','AC5_sem_0406020302','AC5_0406020302'),('AC6','AC6a','AC6b')]:
  def sel(k):return table[table.estrato==k].set_index(keys)[cols].sort_index()
  check(full+' reconciliacao estratos '+','.join(keys),(sel(full)==sel(a)+sel(b)).all().all(),len(sel(full))*len(cols))
# check clinical decision totals
acc=S[S.frequencia=='acumulado'].set_index('estrato');check('totais homologados AC5/AC6',acc.aih_uniao.to_dict()=={'AC5':3016,'AC5_sem_0406020302':2734,'AC5_0406020302':282,'AC5_complexidade_3':2295,'AC6':5284,'AC6a':1479,'AC6b':3805},7)
check('AC4 codigo zero',read('produtos/AC_codigos_por_competencia.csv').query("codigo == '0406010617'").aih_uniao.astype(int).sum()==0,132)
ph=X[X.estrato=='AC5_0406020302'].copy();ph['fase']=np.where(ph.competencia<='201606','201401-201606','201607-202412');phase=pd.DataFrame([{'fase':k}|metrics(v) for k,v in ph.groupby('fase')]);check('fases AC5',phase.aih_uniao.tolist()==[22,260],2)
# code/stratum map including clinical caveats and original attribution
maprows=[]
for r in cat[cat.codigo.isin(fixed5|fixed6)].itertuples():
 for k,codes in parts.items():
  if r.codigo in codes and (k!='AC5_complexidade_3' or r.complexidade=='3'):
   maprows.append({'competencia':r.competencia,'codigo':r.codigo,'estrato':k,'complexidade':r.complexidade,'descricao':r.descricao,'finalidade':r.finalidade,'status':r.status,'sha256_original':r.sha256_original})
save(pd.DataFrame(maprows),'AC-S01_catalogo_estratos.csv');save(S,'AC-S02_serie_estadual.csv');save(R,'AC-S03_fluxos_regionais.csv');save(D,'AC-S04_destinos_Norte.csv');save(OD,'AC-S05_OD_regional.csv');save(phase,'AC-S06_fases_codigo_AC5.csv');save(X,'AC-S07_base_OD_estratos.csv');save(pd.DataFrame(checks),'AC-QA_validacao_derivados.csv');print(acc[columns].to_string());print(R[(R.frequencia=='acumulado')&(R.regiao=='Norte')][['estrato','residentes','retidas','evasao_interregional','evasao_interestadual','retencao_pct']].to_string(index=False));print('PASS',len(checks),'checks')