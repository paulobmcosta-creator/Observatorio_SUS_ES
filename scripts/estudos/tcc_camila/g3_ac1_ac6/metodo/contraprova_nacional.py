"""Reagregação SQL independente a partir da projeção nacional de vínculos; apenas resultados agregados são exportados."""
from comum import *
import duckdb, tempfile
def sqlcsv(path):
    return "read_csv("+("'"+str(path).replace("'","''")+"'")+", header=true, all_varchar=true)"
def await_ready(predicate):
    import time
    clock=time.monotonic()
    while not predicate():
        if '--acompanhar' not in sys.argv or time.monotonic()-clock>800:raise RuntimeError('Produto de entrada ainda indisponível')
        time.sleep(3)
def run():
    temp=PRIV/'sql_temporario';temp.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=temp) as area, duckdb.connect(str(Path(area)/'prova.duckdb')) as con:
        con.execute("SET threads=2");con.execute("SET memory_limit='1300MB'");con.execute("SET preserve_insertion_order=false")
        con.execute("CREATE TABLE v(m VARCHAR,u VARCHAR,numero VARCHAR,codigo VARCHAR,cnes VARCHAR,res VARCHAR,mun_at VARCHAR,admissao VARCHAR,alta VARCHAR,uniao INTEGER)")
        schema="{"+','.join("'"+k+"':'VARCHAR'" for k in ['numero','codigo','cnes','res','mun_at','admissao','alta','uniao'])+"}"
        for yr in range(2014,2025):
            paths=[str(PRIV/'particoes'/m/u/'vinculos_privados.csv.gz') for m in MESES if m.startswith(str(yr)) for u in UFS]
            assert len(paths)==324
            await_ready(lambda: all((Path(p).parent/'recibo.json').is_file() for p in paths))
            con.execute("INSERT INTO v SELECT regexp_extract(replace(filename,chr(92),'/'),'/([0-9]{6})/([A-Z]{2})/vinculos_privados',1),regexp_extract(replace(filename,chr(92),'/'),'/([0-9]{6})/([A-Z]{2})/vinculos_privados',2),numero,codigo,coalesce(cnes,''),coalesce(res,''),coalesce(mun_at,''),coalesce(admissao,''),coalesce(alta,''),cast(uniao as integer) FROM read_csv(?,columns="+schema+",header=true,auto_detect=false,delim=',',quote='\"',escape='\"',filename=true)",[paths])
        con.execute("CREATE TABLE mun AS SELECT codigo,uf,regiao_es FROM "+sqlcsv(QA/'dominio_municipal.csv'))
        con.execute("CREATE TABLE resi AS SELECT codigo,uf FROM "+sqlcsv(QA/'residuais_oficiais.csv'))
        con.execute("CREATE TABLE cat AS SELECT competencia,codigo,familias,complexidade,elegivel_aih_principal FROM "+sqlcsv(PROD/'AC-BASE-01_catalogo_mensal.csv.gz'))
        con.execute("""CREATE TABLE classificado AS SELECT v.*,coalesce(o.uf,i.uf,'INDETERMINADA') AS ur,
                    case when o.regiao_es is not null then o.regiao_es when ur='ES' then 'ES_SEM_REGIAO' when ur='INDETERMINADA' then ur else 'UF_'||ur end AS rr,
                    case when u!='ES' then 'UF_'||u when a.uf='ES' then a.regiao_es else 'ES_SEM_REGIAO' end AS ra,
                    (u='ES' or ur='ES') AS pertence
                    FROM v LEFT JOIN mun o ON v.res=o.codigo LEFT JOIN mun a ON v.mun_at=a.codigo LEFT JOIN resi i ON v.res=i.codigo""")
        q=lambda sql:con.execute(sql).fetchall()
        geo=q("""SELECT CASE WHEN v.pertence THEN 'UNIAO_ES' ELSE 'DEMAIS_AIH_NACIONAIS' END AS escopo,
                    count(*) AS aih, count(*) FILTER(WHERE o.codigo IS NULL) AS origem_sem_municipio,
                    count(*) FILTER(WHERE a.codigo IS NULL) AS destino_sem_municipio,
                    count(*) FILTER(WHERE a.codigo IS NOT NULL AND a.uf!=v.u) AS uf_mov_diverge,
                    count(*) FILTER(WHERE v.ur='INDETERMINADA') AS origem_uf_ignorada,
                    count(*) FILTER(WHERE v.u!='ES' AND starts_with(v.res,'32') AND v.ur!='ES') AS prefixo32_sem_comprovacao
                    FROM classificado v LEFT JOIN mun o ON o.codigo=v.res LEFT JOIN mun a ON a.codigo=v.mun_at GROUP BY ALL ORDER BY ALL""")
        save(QA/'RD_territorio_brasil_e_uniao.csv',(dict(zip('escopo aih origem_sem_municipio destino_sem_municipio uf_mov_diverge origem_uf_ignorada prefixo32_sem_comprovacao'.split(),r)) for r in geo))
        assert q("SELECT count(*) FROM classificado WHERE (uniao=1)!=pertence OR length(m)!=6 OR length(u)!=2")[0][0]==0
        assert q("SELECT count(*) FROM classificado v LEFT JOIN cat ON m=competencia AND v.codigo=cat.codigo WHERE elegivel_aih_principal IS DISTINCT FROM '1'")[0][0]==0
        con.execute("""CREATE VIEW membros AS SELECT v.*,unnest(string_split(cat.familias,'|')) AS familia,cat.complexidade
                    FROM classificado v JOIN cat ON m=competencia AND v.codigo=cat.codigo WHERE pertence""")
        def cubetest(label,query,file,keys,total='aih'):
            new=dict((tuple(v[:-1]),v[-1]) for v in q(query))
            old=Counter()
            for r in read(file):old[tuple(r[k] for k in keys)]+=int(r[total])
            assert new==dict(old),(label,len(new),len(old),list((Counter(new)-old).items())[:2],list((old-Counter(new)).items())[:2])
            return dict(comparacao=label,chaves=len(new),soma=sum(new.values()),diferencas=0)
        await_ready(lambda: (PROD/'AC_codigos_por_competencia.csv').is_file())
        checks=[cubetest('AC-BASE-02 mês, família, código, CNES, município e UF atendimento',"SELECT m,familia,codigo,cnes,mun_at,u,count(*) FROM membros GROUP BY ALL",PROD/'AC-BASE-02_localizacao_mensal.csv.gz','competencia familia codigo cnes municipio_at uf_atendimento'.split()),
                cubetest('AC-BASE-03 mês, família, código, municípios, regiões e UFs OD',"SELECT m,familia,codigo,res,rr,ur,mun_at,ra,u,count(*) FROM membros GROUP BY ALL",PROD/'AC-BASE-03_origem_destino.csv.gz','competencia familia codigo municipio_res regiao_res uf_res municipio_at regiao_at uf_atendimento'.split())]
        national={(m,u):v for m,u,v in q("SELECT m,u,count(*) FROM classificado GROUP BY ALL")}
        for r in read(QA/'RD_cobertura_recibos.csv'):
            assert national.get((r['competencia'],r['uf']),0)==int(r['selecionados_brasil'])
        code={(m,c):(a,b,d,t) for m,c,a,b,d,t in q("SELECT m,codigo,count(*) FILTER(WHERE ur='ES'),count(*) FILTER(WHERE u='ES'),count(*) FILTER(WHERE ur='ES' AND u='ES'),count(*) FROM classificado WHERE pertence GROUP BY ALL")}
        for r in read(PROD/'AC_codigos_por_competencia.csv'):
            m,c=r['competencia'],r['codigo'];vals=tuple(r[k] for k in ['residentes_es','atendidas_es','residentes_atendidos_es','aih_uniao'])
            if r['status']=='VIGENTE_ELEGIVEL':assert tuple(map(int,vals))==code.get((m,c),(0,0,0,0))
            else:assert not any(vals) and (m,c) not in code
        checks.append(dict(comparacao='Contagens ou lacunas estruturais por código, mês e quatro perspectivas',chaves=7920,soma=sum(v[-1] for v in code.values()),diferencas=0))
        all_scopes=q("""SELECT count(*),count(*) FILTER(WHERE pertence),count(*) FILTER(WHERE numero IS NULL OR NOT regexp_full_match(numero,'[0-9]{13}') OR numero='0000000000000'),
            count(*) FILTER(WHERE pertence AND (numero IS NULL OR NOT regexp_full_match(numero,'[0-9]{13}') OR numero='0000000000000')) FROM classificado""")[0]
        con.execute("""CREATE TABLE repetidos AS SELECT numero,count(*) AS n,sum(uniao) AS e,
            count(distinct (m,u)) AS np, count(distinct m) AS nm,count(distinct u) AS nu,
            count(distinct (codigo,cnes,res,mun_at,admissao,alta)) AS assinaturas,
            count(distinct (m,u)) FILTER(WHERE uniao=1) AS np_es,
            count(distinct m) FILTER(WHERE uniao=1) AS nm_es,count(distinct u) FILTER(WHERE uniao=1) AS nu_es,
            count(distinct (codigo,cnes,res,mun_at,admissao,alta)) FILTER(WHERE uniao=1) AS assinaturas_es
            FROM v WHERE regexp_full_match(numero,'[0-9]{13}') AND numero!='0000000000000' GROUP BY numero HAVING count(*)>1""")
        dup=q("""SELECT CASE WHEN np=1 THEN 'INTRAPARTICAO' WHEN nm=1 THEN 'INTERUF_MESMO_MES' WHEN nu=1 THEN 'INTERCOMPETENCIA_MESMA_UF' ELSE 'INTERCOMPETENCIA_E_UF' END tipo,
            CASE WHEN assinaturas=1 THEN 'MESMO_PROCEDIMENTO_ESTAB_TERRITORIOS_DATAS' ELSE 'ATRIBUTOS_DISTINTOS' END descricao,
            CASE WHEN e=0 THEN 'SOMENTE_FORA_ES' WHEN e=1 THEN 'UMA_LINHA_NA_UNIAO' ELSE 'REPETICAO_NA_UNIAO' END vinculo,
            count(*),sum(n),sum(e),sum(greatest(e-1,0)) FROM repetidos GROUP BY ALL ORDER BY ALL""")
        save(QA/'RD_duplicidades_perfis.csv',(dict(zip('tipo atributos escopo grupos registros_brasil registros_uniao excedentes_uniao'.split(),v)) for v in dup),'tipo atributos escopo grupos registros_brasil registros_uniao excedentes_uniao'.split())
        ctl=q("""SELECT count(*),count(*) FILTER(WHERE e>0),count(*) FILTER(WHERE e>1),coalesce(sum(greatest(e-1,0)),0),
            count(*) FILTER(WHERE e>1 AND nm_es>1),count(*) FILTER(WHERE e>1 AND nu_es>1),count(*) FILTER(WHERE e>1 AND e>np_es),
            count(*) FILTER(WHERE e>1 AND assinaturas_es=1),count(*) FILTER(WHERE e>1 AND assinaturas_es>1) FROM repetidos""")[0]
        d=dict(zip('grupos_repetidos_brasil grupos_tocam_es grupos_repetidos_na_uniao excedentes_autorizacao_uniao grupos_intercompetencia_uniao grupos_interuf_uniao grupos_com_repeticao_intraparticao_uniao grupos_mesma_assinatura_uniao grupos_assinaturas_distintas_uniao'.split(),ctl))
        d.update(dict(zip('selecionados_brasil selecionados_uniao numeros_invalidos_brasil numeros_invalidos_uniao'.split(),all_scopes)))
        js(QA/'RD_duplicidades.json',d)
        # Side-by-side conservation of principal records and distinct valid authorizations. This does not identify patients.
        distinct=q("""SELECT left(m,4),familia,count(*),count(distinct numero) FILTER(WHERE regexp_full_match(numero,'[0-9]{13}') AND numero!='0000000000000'),
              count(*) FILTER(WHERE numero IS NULL OR NOT regexp_full_match(numero,'[0-9]{13}') OR numero='0000000000000') FROM membros GROUP BY ALL ORDER BY ALL""")
        save(QA/'RD_autorizacoes_sensibilidade_anual.csv',(dict(zip(['ano','familia','registros_aih_principal','autorizacoes_validas_distintas_no_ano','numero_invalido'],r)) for r in distinct))
        assert sum(r['diferencas'] for r in checks)==0;save(QA/'RD_contraprova_SQL.csv',checks)
        print('SQL',checks,d,flush=True)
if __name__=='__main__':run()