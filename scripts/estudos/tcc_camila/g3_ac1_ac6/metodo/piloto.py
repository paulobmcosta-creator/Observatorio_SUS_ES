from comum import *
from rd_g3 import PILOT
key=obj(QA/'identidade.json');inv={(r['competencia'],r['uf']):r for r in read(QA/'inventario_rd.csv')}
counts=Counter(); c=Counter(); ids=defaultdict(list);parts=[]; fam=[]; ods=[];code=[]; ex=[]; totals=Counter()
for m in sorted(PILOT):
    for u in UFS:
        path=PRIV/'particoes'/m/u;j=obj(path/'recibo.json');proof=j['contraprova_piloto'];assert proof
        assert key==j['identidade'] and j['origem']==inv[m,u]['sha256'] and all(sha(path/n)==h for n,h in j['saidas'].items())
        qa=j['controles']; cells=read(path/'celulas.csv.gz');nm=Counter();ncode=Counter();nof=Counter(); inc=Counter()
        for r in cells:
            n=int(r['aih']);ncode[r['codigo']]+=n
            for f in memberships(r['codigo']):
                nm[f]+=n;nof[f,r['regiao_res'],r['regiao_at']]+=n
        assert dict(nm)==proof['por_familia'] and dict(ncode)==proof['por_codigo'] and {'|'.join(k):v for k,v in nof.items()}==proof['margens_od']
        for f in FAMILIAS:fam.append(dict(competencia=m,uf=u,familia=f,principal=nm[f],independente=proof['por_familia'].get(f,0)))
        for k,v in ncode.items():code.append(dict(competencia=m,uf=u,codigo=k,principal=v,independente=proof['por_codigo'][k]))
        for k,v in nof.items():ods.append(dict(competencia=m,uf=u,familia=k[0],residencia=k[1],atendimento=k[2],principal=v,independente=proof['margens_od']['|'.join(k)]))
        for r in read(path/'exclusoes.csv.gz'):ex.append(dict(competencia=m,uf=u,**r))
        for r in read(path/'vinculos_privados.csv.gz'):
            n=r['numero']
            if len(n)==13 and n.isdigit() and int(n)>0:ids[n].append((m,u,int(r['uniao'])))
        for fld,v in proof['controles'].items():
            assert qa.get(fld,0)==v
            parts.append(dict(competencia=m,uf=u,controle=fld,principal=qa.get(fld,0),independente=v))
        counts[m]+=1;totals.update(qa)
assert set(counts)==PILOT and set(counts.values())=={27}
duplicates=[v for v in ids.values() if len(v)>1]; rep_union=[v for v in duplicates if any(x[2] for x in v)]
js(QA/'piloto_duplicidades.json',dict(universo='3 competências não consecutivas, todas as UFs; reocorrências por autorização válida, sem deduplicação',numeros_nacionais_repetidos=len(duplicates),grupos_com_uniao=len(rep_union),grupos_com_uniao_intercompetencia=sum(len({r[0] for r in v})>1 for v in rep_union),grupos_com_uniao_interuf=sum(len({r[1] for r in v})>1 for v in rep_union),linhas_excedentes_dentro_uniao=sum(max(sum(r[2] for r in v)-1,0) for v in rep_union)))
save(QA/'piloto_confrontos.csv',parts);save(QA/'piloto_familias.csv',fam);save(QA/'piloto_codigos.csv',code);save(QA/'piloto_OD.csv',ods);save(QA/'piloto_exclusoes.csv',ex,['competencia','uf','codigo','motivo','mes_admissao','vigente_na_admissao','escopo','aih'])
js(QA/'piloto_validado.json',dict(particoes=sum(counts.values()),competencias=sorted(counts),registros_lidos=totals['registros'],selecionados_brasil=totals['selecionados_brasil'],uniao=totals['aih_uniao'],cid_fora_ou_ignorado=totals['cid_fora_ou_ignorado'],controles_pareados=len(parts),diferencas=0,municipios_invalidos_res=totals['municipio_res_invalido'],municipios_invalidos_at=totals['municipio_at_invalido'],contraprova='leitor binário independente e seleção escalar no DBF oficial; descompressor pyreaddbc comum',timestamp=iso_now()))
print(obj(QA/'piloto_validado.json'))
