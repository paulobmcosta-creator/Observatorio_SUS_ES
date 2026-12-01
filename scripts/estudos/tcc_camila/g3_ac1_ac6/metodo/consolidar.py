"""Consolida exclusivamente competências completas, reconcilia margens e preserva resíduos territoriais."""
from comum import *
from rd_g3 import CELL,EXC,REGS
import re
AREAS=['Norte','Central','Metropolitana','Sul']
GROUPS=FAMILIAS+['AC1_SEM_AC2','UNIAO_SEM_DUPLICACAO']
STATE_FIELDS=['residentes_es','atendidas_es','residentes_atendidos_es','evasao_interestadual','atracao_interestadual','origem_uf_ignorada','aih_uniao']
def plus(x,key,step):x[key]+=step
def cntsave(path,c,fields):
    save(path,(dict(zip([*fields,'aih'],[*k,n])) for k,n in sorted(c.items())),[*fields,'aih'])
def pct(a,b):return round(100*a/b,6) if b else ''
def state(pairs):
    # OD includes homes identified only up to ES, and origin unknown at ES institutions.
    persons=lambda r:r in REGS or r=='ES_SEM_REGIAO'
    rr=sum(v for (o,d),v in pairs.items() if persons(o)); at=sum(v for (o,d),v in pairs.items() if persons(d))
    inside=sum(v for (o,d),v in pairs.items() if persons(o) and persons(d))
    out=sum(v for (o,d),v in pairs.items() if persons(o) and d.startswith('UF_'))
    inc=sum(v for (o,d),v in pairs.items() if persons(d) and o.startswith('UF_'))
    unk=sum(v for (o,d),v in pairs.items() if persons(d) and o=='INDETERMINADA')
    assert rr==inside+out and at==inside+inc+unk and sum(pairs.values())==rr+at-inside
    return dict(zip(STATE_FIELDS,[rr,at,inside,out,inc,unk,sum(pairs.values())]))
def ratios(s):
    return dict(den_evasao_total=s['residentes_es'],den_evasao_comparavel=s['residentes_es'],den_atracao_total=s['atendidas_es'],den_atracao_comparavel=s['atendidas_es']-s['origem_uf_ignorada'],retencao_estadual_pct=pct(s['residentes_atendidos_es'],s['residentes_es']),evasao_interestadual_pct=pct(s['evasao_interestadual'],s['residentes_es']),atracao_interestadual_pct=pct(s['atracao_interestadual'],s['atendidas_es']),atracao_origens_comparaveis_pct=pct(s['atracao_interestadual'],s['atendidas_es']-s['origem_uf_ignorada']))
def region_stats(pairs,region):
    rr=sum(v for (o,d),v in pairs.items() if o==region); at=sum(v for (o,d),v in pairs.items() if d==region)
    stayed=pairs.get((region,region),0); outreg=sum(v for (o,d),v in pairs.items() if o==region and d in REGS and d!=region); outuf=sum(v for (o,d),v in pairs.items() if o==region and d.startswith('UF_'))
    inreg=sum(v for (o,d),v in pairs.items() if d==region and o in REGS and o!=region); inuf=sum(v for (o,d),v in pairs.items() if d==region and o.startswith('UF_'))
    ud=rr-stayed-outreg-outuf;uo=at-stayed-inreg-inuf
    assert ud==sum(v for (o,d),v in pairs.items() if o==region and d=='ES_SEM_REGIAO')
    assert uo==sum(v for (o,d),v in pairs.items() if d==region and o in {'ES_SEM_REGIAO','INDETERMINADA'})
    return dict(residentes=rr,atendidas=at,retidas=stayed,evasao_interregional=outreg,evasao_interestadual=outuf,destino_sem_regiao=ud,atracao_interregional=inreg,atracao_interestadual=inuf,origem_sem_regiao_ou_ignorada=uo,den_destinos_total=rr,den_destinos_comparaveis=rr-ud,den_origens_total=at,den_origens_comparaveis=at-uo,retencao_pct=pct(stayed,rr),retencao_comparavel_pct=pct(stayed,rr-ud),evasao_pct=pct(outreg+outuf,rr),evasao_comparavel_pct=pct(outreg+outuf,rr-ud),atracao_pct=pct(inreg+inuf,at),atracao_comparavel_pct=pct(inreg+inuf,at-uo))
def consolidate():
    certified={(r['competencia'],r['uf']):r for r in read(QA/'inventario_rd.csv')};identity=obj(QA/'identidade.json')
    catalog={(r['competencia'],r['codigo']):r for r in read(PROD/'AC-BASE-01_catalogo_mensal.csv.gz')}
    validmunicipal={r['codigo']:r['uf'] for r in read(QA/'dominio_municipal.csv')}
    coverage=[];receipts=[];layouts={}; totals=Counter();rawblocks=[]
    od=Counter();loc=Counter();cod=defaultdict(Counter);bydiag=Counter();byad=Counter();monthly=defaultdict(Counter); strict=defaultdict(Counter);exclusions=Counter();resid=Counter();controls=[];codes_month=defaultdict(set)
    for mes in MESES:
        if '--acompanhar' in sys.argv:
            import time
            clock=time.monotonic()
            while not all((PRIV/'particoes'/mes/u/'recibo.json').is_file() for u in UFS):
                if time.monotonic()-clock>240:raise TimeoutError('Partições ainda ausentes: '+mes)
                time.sleep(3)
        group=Counter(); refs=[]
        for uf in UFS:
            partition=PRIV/'particoes'/mes/uf
            rec=obj(partition/'recibo.json');i=certified[mes,uf];qa=rec['controles']
            assert (rec['uf'],rec['competencia'],rec['origem'],rec['identidade'])==(uf,mes,i['sha256'],identity)
            assert set(rec['saidas'])=={'celulas.csv.gz','exclusoes.csv.gz','municipios_ressalvas.csv.gz','vinculos_privados.csv.gz'}
            assert all(sha(partition/n)==h for n,h in rec['saidas'].items()) and qa['registros']==int(i['registros_dbf']) and qa['ativos']==int(i['ativos']) and qa['excluidos']==int(i['excluidos'])
            refs.append((uf,rec));jpub={k:v for k,v in rec.items() if k not in ['layout','contraprova_piloto']};layouts[rec['layout_sha256']]=rec['layout'];receipts.append(jpub)
            coverage.append(dict(competencia=mes,uf=uf,dbc=Path(i['caminho_dbc']).name,sha256_historico=i['sha256'],sha256_lido=rec['origem'],sha256_recibo=sha(partition/'recibo.json'),layout=rec['layout_sha256'],controle='INTEGRO',**qa))
        assert len(refs)==27
        for uf,rec in refs:
            partition=PRIV/'particoes'/mes/uf; qa=rec['controles'];totals.update(qa);per=Counter()
            for r in read(partition/'celulas.csv.gz'):
                c=r['codigo'];cat=catalog[mes,c]; assert cat['elegivel_aih_principal']=='1';n=int(r['aih']); assert n>0
                fam=cat['familias'].split('|');groups=fam+(['AC1_SEM_AC2'] if 'AC1' in fam and 'AC2' not in fam else [])+['UNIAO_SEM_DUPLICACAO']
                res=r['municipio_res']; at=r['municipio_at'];ur=r['uf_res'];rr=r['regiao_res'];ra=r['regiao_at'];cn=r['cnes']
                assert uf=='ES' or ur=='ES'
                key=(rr,ra);cod[mes,c][key]+=n;groups_expected=len(fam);per['uniao']+=n;per['familias']+=groups_expected*n
                for f in groups:
                    monthly[mes,f][key]+=n
                    if cat['complexidade']=='3':strict[mes,f][key]+=n
                    bydiag[mes,f,r['cid']]+=n;byad[mes,f,r['ano_admissao']]+=n
                at_status='MUNICIPIO_VALIDO' if validmunicipal.get(at)==uf else 'UF_DIVERGENTE' if at in validmunicipal else 'SEM_MUNICIPIO_VALIDO'
                res_status='MUNICIPIO_VALIDO' if res in validmunicipal else 'SOMENTE_UF' if ur!='INDETERMINADA' else 'INDETERMINADA'
                for f in fam:
                    loc[mes,f,c,cat['complexidade'],cn,at,ra,uf,at_status,'ATENDIMENTO_ES' if uf=='ES' else 'APENAS_RESIDENTES_ES_FORA']+=n
                    od[mes,f,c,cat['complexidade'],res,rr,ur,res_status,at,ra,uf,at_status]+=n
            assert per['uniao']==qa.get('aih_uniao',0)
            group.update(per)
            for r in read(partition/'exclusoes.csv.gz'):exclusions[mes,uf,*[r[k] for k in EXC]]+=int(r['aih'])
            for r in read(partition/'municipios_ressalvas.csv.gz'):resid[mes,uf,r['tipo'],r['codigo_informado'],r['uf']]+=int(r['aih'])
        assert group['uniao']==sum(monthly[mes,'UNIAO_SEM_DUPLICACAO'].values())
        assert group['familias']==sum(sum(monthly[mes,f].values()) for f in FAMILIAS)
        assert monthly[mes,'AC2']+monthly[mes,'AC1_SEM_AC2']==monthly[mes,'AC1']
        summed=Counter()
        for f in ['AC1','AC3','AC4','AC5','AC6']:summed.update(monthly[mes,f])
        assert summed==monthly[mes,'UNIAO_SEM_DUPLICACAO']
        for f in GROUPS:controls.append(dict(competencia=mes,familia=f,particoes_integrais=len(refs),**state(monthly[mes,f])))
        if mes.endswith('12'):print(iso_now(),mes[:4],'margens conferidas',flush=True)
    assert len(coverage)==3564; fields=list(dict.fromkeys(k for r in coverage for k in r));save(QA/'RD_cobertura_recibos.csv',coverage,fields)
    js(QA/'RD_layouts.json',layouts);js(QA/'RD_totais.json',dict(particoes=len(coverage),competencias=len(MESES),anos=len(set(m[:4] for m in MESES)),totais=totals,identidade=identity))
    save(QA/'RD_recibos.csv.gz',({'competencia':j['competencia'],'uf':j['uf'],'origem':j['origem'],'layout':j['layout_sha256'],'fim':j['fim'],'saidas_sha256':json.dumps(j['saidas'],sort_keys=True),'controles':json.dumps(j['controles'],sort_keys=True)} for j in receipts))
    cntsave(QA/'RD_exclusoes_codigo_competencia.csv.gz',exclusions,['competencia','uf_atendimento',*EXC]);cntsave(QA/'RD_residuos_municipais.csv',resid,['competencia','uf_arquivo','tipo','codigo_informado','uf_atribuida'])
    cntsave(QA/'RD_diagnostico_principal.csv',bydiag,['competencia','familia','categoria_cid']);cntsave(QA/'RD_ano_admissao.csv',byad,['competencia_processamento','familia','ano_admissao'])
    save(QA/'RD_margens_mensais.csv',controls)
    cntsave(PROD/'AC-BASE-02_localizacao_mensal.csv.gz',loc,['competencia','familia','codigo','complexidade','cnes','municipio_at','regiao_at','uf_atendimento','status_municipio_at','universo'])
    cntsave(PROD/'AC-BASE-03_origem_destino.csv.gz',od,['competencia','familia','codigo','complexidade','municipio_res','regiao_res','uf_res','status_municipio_res','municipio_at','regiao_at','uf_atendimento','status_municipio_at'])
    series=[]
    for (m,c),cat in sorted(catalog.items()):
        s=state(cod[m,c]);eligible=cat['elegivel_aih_principal']=='1';assert eligible or not s['aih_uniao']
        series.append(dict(competencia=m,codigo=c,familias=cat['familias'],complexidade=cat['complexidade'],status=cat['status'],particoes=27,**{k:v if eligible else '' for k,v in s.items()}))
    save(PROD/'AC_codigos_por_competencia.csv',series)
    peryear=defaultdict(Counter);sensitivity=defaultdict(Counter)
    for (m,f),pairs in monthly.items():peryear[m[:4],f].update(pairs)
    for (m,f),pairs in strict.items():sensitivity[m[:4],f].update(pairs)
    state_rows=[];regional=[];destinations=[]; contrasts=[];sens=[];annual_od=Counter()
    for yr in sorted({m[:4] for m in MESES}):
        assert sum(m.startswith(yr) for m in MESES)==12
        for f in GROUPS:
            pairs=peryear[yr,f];s=state(pairs);state_rows.append(dict(ano_processamento=yr,familia=f,competencias=12,**s,**ratios(s)))
            for (rr,ra),n in pairs.items():annual_od[yr,f,rr,ra]+=n
            st=state(sensitivity[yr,f])
            for k in STATE_FIELDS:
                sens.append(dict(ano_processamento=yr,familia=f,perspectiva=k,criterio_clinico=s[k],alta_complexidade_3=st[k],diferenca=s[k]-st[k]))
            for region in AREAS:regional.append(dict(ano_processamento=yr,familia=f,regiao=region,**region_stats(pairs,region)))
            for ter,areas in [('Norte',{'Norte'}),('Central + Metropolitana + Sul',{'Central','Metropolitana','Sul'})]:
                contrasts.append(dict(ano_processamento=yr,familia=f,territorio=ter,aih_residentes=sum(n for (o,d),n in pairs.items() if o in areas),aih_localizadas=sum(n for (o,d),n in pairs.items() if d in areas)))
            nd=region_stats(pairs,'Norte'); dep=nd['evasao_interregional']+nd['evasao_interestadual']
            for dest in ['Central','Metropolitana','Sul',*['UF_'+u for u in UFS if u!='ES'],'ES_SEM_REGIAO']:
                n=pairs.get(('Norte',dest),0); typ='INTERESTADUAL' if dest.startswith('UF_') else 'INDETERMINADO' if dest=='ES_SEM_REGIAO' else 'INTERREGIONAL'
                destinations.append(dict(ano_processamento=yr,familia=f,destino=dest,tipo=typ,aih=n,den_residentes_norte=nd['residentes'],den_destinos_comparaveis=nd['den_destinos_comparaveis'],den_saidas_conhecidas=dep,participacao_residentes_pct=pct(n,nd['residentes']),participacao_saidas_conhecidas_pct=pct(n,dep) if typ!='INDETERMINADO' else ''))
    save(PROD/'AC-T01_serie_estadual.csv',state_rows);save(PROD/'AC-T04_retencao_evasao_atracao.csv',regional)
    for name,measure in [('AC-T02_producao_localizada.csv','atendidas'),('AC-T03_utilizacao_residentes.csv','residentes')]:
        result=[]
        for (yr,f),pairs in sorted(peryear.items()):
            pos=1 if measure=='atendidas' else 0
            for region in [*AREAS,'ES_SEM_REGIAO']:
                result.append(dict(ano_processamento=yr,familia=f,regiao=region,aih=sum(n for k,n in pairs.items() if k[pos]==region),perspectiva=measure))
        save(PROD/name,result)
    save(PROD/'AC-T05_destinos_externos_Norte.csv',destinations);save(PROD/'AC_contraste_Norte_demais.csv',contrasts);save(PROD/'AC_sensibilidade_complexidade.csv',sens)
    cntsave(PROD/'AC_OD_regional_anual.csv',annual_od,['ano_processamento','familia','regiao_res','regiao_at'])
    print(len(coverage),'partições;',len(series),'código-mês;',totals['aih_uniao'],'AIHs de interesse',flush=True)
if __name__=='__main__':consolidate()