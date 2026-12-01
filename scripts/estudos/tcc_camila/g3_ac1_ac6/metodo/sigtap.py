"""Reconciliação integral por edição e consulta à descrição clínica e compatibilidades."""
from comum import *
from validar_sigtap_originais import records
from concurrent.futures import ProcessPoolExecutor
import re
OLD=read(CP/'AC-BASE-01_preliminar.csv')
BYMONTH=defaultdict(dict)
for r in OLD: BYMONTH[r['competencia']][r['codigo']]=r
def sliced(z,names,table,columns,codes,m):
    layout=list(csv.DictReader(io.StringIO(z.read(names[table+'_layout.txt']).decode('latin1'))))
    offs={r['Coluna'].strip():slice(int(r['Inicio'])-1,int(r['Fim'])) for r in layout}
    assert set(columns)<=offs.keys(),(table,columns)
    width=max(x.stop for x in offs.values()); raw=z.read(names[table+'.txt']); sep=b'\r\n' if raw[width:width+2]==b'\r\n' else b'\n'; step=width+len(sep)
    # Fixed-width records keep line breaks embedded in narrative descriptions intact.
    assert len(raw)%step in (0,width),(m,table,len(raw),width)
    for start in range(0,len(raw),step):
        if raw[start:start+10] not in codes:continue
        line=raw[start:start+width]
        assert len(line)==width and line[offs['DT_COMPETENCIA']]==m.encode() and raw[start+width:start+step] in (sep,b'')
        yield tuple(' '.join(line[offs[col]].decode('latin1').strip().split()) for col in columns)
def month(r):
    m=r['competencia'];path=Path(r['caminho']);assert sha(path)==r['sha256_entrada']
    with zipfile.ZipFile(path) as z:
        names={Path(n).name:n for n in z.namelist() if not n.endswith('/')}
        layout=z.read(names['tb_procedimento_layout.txt']).decode('latin1'); headings={v['Coluna'] for v in csv.DictReader(io.StringIO(layout))}
        complexity=next(k for k in ['TP_COMPLEXIDADE','CO_COMPLEXIDADE'] if k in headings)
        cols=['CO_PROCEDIMENTO','NO_PROCEDIMENTO',complexity,'TP_SEXO','VL_IDADE_MINIMA','VL_IDADE_MAXIMA','QT_MAXIMA_EXECUCAO','CO_FINANCIAMENTO']
        items=list(records(z,'tb_procedimento',cols,m)); by={v[0]:v for v in items}; assert len(by)==len(items)
        old=BYMONTH[m]; keys=sorted(set(old)|{k for k in by if memberships(k)}); filterkeys={k.encode() for k in keys}|{b'0406010684'}
        codefacts={'finalidade':('tb_descricao',['DS_PROCEDIMENTO']),'modalidade':('rl_procedimento_modalidade',['CO_MODALIDADE']),'registro':('rl_procedimento_registro',['CO_REGISTRO']),'habilitacoes':('rl_procedimento_habilitacao',['CO_HABILITACAO','NU_GRUPO_HABILITACAO']),'servico_classificacao':('rl_procedimento_servico',['CO_SERVICO','CO_CLASSIFICACAO']),'cid_permitido':('rl_procedimento_cid',['CO_CID','ST_PRINCIPAL']),'compativeis':('rl_procedimento_compativel',['CO_REGISTRO_PRINCIPAL','CO_PROCEDIMENTO_COMPATIVEL','CO_REGISTRO_COMPATIVEL','TP_COMPATIBILIDADE','QT_PERMITIDA'])}
        facts=defaultdict(lambda:defaultdict(set)); absent=[]
        for field,(table,fields) in codefacts.items():
            if table+'.txt' not in names:absent.append(field);continue
            col='CO_PROCEDIMENTO_PRINCIPAL' if field=='compativeis' else 'CO_PROCEDIMENTO'
            for c,*values in sliced(z,names,table,[col,*fields],filterkeys,m):facts[c][field].add('/'.join(values))
        defs={}
        for table,columns,target in [('tb_registro',['CO_REGISTRO','NO_REGISTRO'],'03'),('tb_modalidade',['CO_MODALIDADE','NO_MODALIDADE'],'02')]:
            defs[table]=dict(records(z,table,columns,m))[target]
        form=next(v[3] for v in records(z,'tb_forma_organizacao',['CO_GRUPO','CO_SUB_GRUPO','CO_FORMA_ORGANIZACAO','NO_FORMA_ORGANIZACAO'],m) if ''.join(v[:3])=='040603')
        details=[];diff=[];semantic=[]
        for c in [*keys,'0406010684']:
            present=c in by; _,desc,complexity_value,sex,amin,amax,maxi,fin=by.get(c,('','','','','','','',''))
            at={k:' '.join(sorted(facts[c][k])) for k in codefacts}
            eligible=present and '02' in facts[c]['modalidade'] and '03' in facts[c]['registro']
            row=dict(competencia=m,codigo=c,familias='|'.join(memberships(c)),presente=str(int(present)),complexidade=complexity_value,modalidade=at['modalidade'],registro=at['registro'],elegivel_aih_principal=str(int(eligible)),descricao=desc)
            if c in keys:
                before=old.get(c,{})
                for k in ['presente','descricao','complexidade','modalidade','registro','elegivel_aih_principal','familias']:
                    if before.get(k)!=row[k]:diff.append(dict(competencia=m,codigo=c,campo=k,derivado=before.get(k,'AUSENTE'),original=row[k]))
            review='REVER ABRANGÊNCIA DA REVERSÃO NO RÓTULO' if c=='0406010617' else 'REGRA CLÍNICA DO MANDATO'
            row.update(finalidade=at['finalidade'],sexo_sigtap=sex,idade_min_sigtap=amin,idade_max_sigtap=amax,qt_maxima_sigtap=maxi,financiamento=fin,registro_clinico=review,status='VIGENTE_ELEGIVEL' if eligible else 'NAO_VIGENTE' if not present else 'VIGENTE_INCOMPATIVEL',fonte=path.name,sha256_original=r['sha256_entrada'])
            if c in keys:details.append(row)
            semantic.append(dict(competencia=m,codigo=c,inclusao='catalogo' if c in keys else 'temporário excluído pelo mandato',descricao=desc,finalidade=at['finalidade'],habilitacoes=at['habilitacoes'],servico_classificacao=at['servico_classificacao'],relacao_cid=at['cid_permitido'],compativeis_como_principal=at['compativeis'],tabelas_ausentes='|'.join(absent)))
    rec=dict(competencia=m,arquivo=path.name,sha256_original=r['sha256_entrada'],procedimentos_na_tabela=len(by),forma_040603=form,dominio_dinamico=' '.join(sorted(c for c in by if c.startswith('040603'))),campo_complexidade=complexity,divergencias=len(diff),instrumento_03=defs['tb_registro'],modalidade_02=defs['tb_modalidade'],tabelas_ausentes='|'.join(absent))
    return details,diff,semantic,rec
if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool: res=list(pool.map(month,read(QA/'inventario_sigtap.csv'),chunksize=2))
    rows=[r for d,_,_,_ in res for r in d];diff=[r for _,d,_,_ in res for r in d];checks=[r for *_,r in res]; attrs=[r for _,_,d,_ in res for r in d]
    save(PROD/'AC-BASE-01_catalogo_mensal.csv.gz',rows);save(PROD/'AC-BASE-01_compatibilidades.csv.gz',attrs)
    save(QA/'SIGTAP_contraprova.csv',checks);save(QA/'SIGTAP_divergencias.csv',diff,['competencia','codigo','campo','derivado','original'])
    versions=defaultdict(list)
    for r in rows:
        if r['presente']=='1':
            k=tuple(r[a] for a in ['codigo','familias','descricao','finalidade','complexidade','modalidade','registro','status']);versions[k].append(r['competencia'])
    fields='codigo familias descricao finalidade complexidade modalidade registro status'.split()
    save(QA/'SIGTAP_versoes_clinicas.csv',({**dict(zip(fields,k)),'meses':len(v),'competencias':' '.join(v)} for k,v in sorted(versions.items())))
    stats={f:{'codigos':len({r['codigo'] for r in rows if f in r['familias'].split('|')}),'elegiveis':sum(r['elegivel_aih_principal']=='1' and f in r['familias'].split('|') for r in rows),'media':sum(r['elegivel_aih_principal']=='1' and r['complexidade']=='2' and f in r['familias'].split('|') for r in rows)} for f in FAMILIAS}
    js(QA/'SIGTAP_balanco.json',dict(competencias=len(checks),codigos=len({r['codigo'] for r in rows}),combinacoes=len(rows),elegiveis=sum(r['elegivel_aih_principal']=='1' for r in rows),diferencas=len(diff),familias=stats));print(obj(QA/'SIGTAP_balanco.json'))
