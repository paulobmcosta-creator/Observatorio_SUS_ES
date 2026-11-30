"""Regenerar tabelas e figuras acadêmicas com os cubos v4.2 e geradores históricos."""

import json
from pathlib import Path
import shutil
import sys
from types import SimpleNamespace

import numpy as np
import pandas as pd

import conferir_recortes_leitos_camila
import corrigir_entrega_camila
import corrigir_servicos_camila
import entrega_academica_camila as entrega
import fechar_cobertura_sih_camila as sih
import visuais
from gerar_b09 import gerar as gerar_b09

from reproduzir_estudo import ROOT, read, save, sha


def table(p):
    """Preservar códigos e categorias literais das tabelas."""
    return pd.read_csv(p, dtype={n:str for n in ("codigo","municipio","municipio_res","municipio_at",
        "sexo_sim","chave","cnes","TP_LEITO","CODLEITO","uf_res_ibge")})


def run(config, dest):
    """Preparar tabelas com evidência de origem e chamar os renderizadores originais."""
    p = {k:(config.parent / v).resolve() for k,v in read(config).items()}
    acervo = p["academico_anterior"]
    cp = p["checkpoint_v42"]
    etapa = p["agregados_oferta"]
    stage = dest / "academico"
    temp = dest / "intermediarios"
    mid33 = temp/"checkpoint-B"
    mid33.mkdir(parents=True,exist_ok=True)
    catalogo = p["catalogo_v321"]
    referencias = {f.name: f for f in acervo.rglob("*.csv*") if f.name != "manifesto_sha256.csv"}
    inv = pd.read_csv(catalogo, dtype=str, keep_default_na=False).set_index("id")
    evidence = {}

    def ref(n):
        """Ler a referência para controles do gerador ou agregados de nível B."""
        return table(referencias[n])

    def emit(n, df, inputs, script, level="C"):
        """Gravar uma saída inédita com entradas rastreáveis."""
        path = stage / referencias[n].relative_to(acervo)
        path.parent.mkdir(parents=True,exist_ok=True)
        df.to_csv(path,index=False,lineterminator="\n")
        evidence[path.relative_to(stage).as_posix()] = {"entradas":list(inputs),
            "gerador":script,"nivel_candidato":level}
        return df

    def from42(n, relative):
        """Materializar composição legível do agregado reconstruído v4.2."""
        return emit(n, table(cp/relative), ["v4.2/CP02/"+relative],"gerar_academico.py")

    b01 = from42("B01.csv","SIM_taxas/indicadores.csv")
    b02 = from42("B02.csv","SIM_taxas/especificas.csv")
    b03 = from42("B03.csv","I50_b03_reconstruida.csv")
    b04 = from42("B04.csv","SIH_tabelas/B04.csv")
    b05 = from42("B05.csv","SIH_tabelas/B05.csv")
    from42("T04.csv","SIH_tabelas/T04.csv")
    for n in ("B06.csv","B07.csv","T05.csv","T06.csv","T07.csv","T15.csv.gz"):
        from42(n,"Tabelas_assistenciais/"+n)
    for n in ("T20.csv","T21.csv.gz","T22.csv.gz","T23.csv.gz","T25.csv.gz","T26.csv.gz",
              "T27.csv","T29.csv","T29_longa.csv.gz","controle_320405.csv","estabilidade_municipal.csv.gz"):
        df = from42(n,"V33/checkpoint-B/"+n)
        df.to_csv(mid33/n,index=False)
    for n,source in [("T24.csv.gz","T24_reconstruida.csv"),("T31.csv","T31_reconstruida.csv")]:
        from42(n,source).to_csv(mid33/n,index=False)
    od = pd.concat([table(f).assign(ano=int(f.name.split("_")[1])) for f in sorted(cp.glob("RD_*_OD.csv"))])
    t30 = pd.concat([table(f) for f in sorted(cp.glob("RD_*_idade_sexo.csv"))])
    assert len(od.ano.unique())==len(t30.ano.unique())==11
    emit("T28.csv.gz",od,["v4.2/CP02/RD_*_OD.csv"],"gerar_academico.py")
    emit("T30.csv.gz",t30,["v4.2/CP02/RD_*_idade_sexo.csv"],"gerar_academico.py")
    t30.to_csv(mid33/"T30.csv.gz",index=False)
    pdr = table(ROOT/"metadata/territorio/pdr_es_2024_tcc_v1.csv")
    geo = pdr[["cod_municipio_cnes","cod_municipio_ibge","regiao_nome"]].rename(
        columns={"cod_municipio_cnes":"municipio","cod_municipio_ibge":"chave","regiao_nome":"regiao"}).astype(str)
    mort = table(mid33/"T26.csv.gz").query("grupo=='G0' and estrato=='total'").copy()
    if "chave" in mort:
        mort = mort.drop(columns="chave")
    mort = mort.merge(geo[["municipio","chave"]],on="municipio",validate="many_to_one")
    mort = mort.rename(columns={"taxa_100mil":"bruta_100mil"})
    mun = emit("T08.csv",mort[ref("T08.csv").columns],["T26","PDR"],"gerar_academico.py")
    bal = mun.groupby("ano",as_index=False).agg(obitos_mapeados=("obitos","sum"),habitantes=("habitantes","sum"))
    totals = b01.query("territorio=='ES' and sexo_sim=='T' and grupo=='G0' and universo=='todas' and censo==2022")
    bal = bal.merge(totals[["ano","obitos"]].rename(columns={"obitos":"obitos_es"}),on="ano")
    bal["obitos_sem_municipio"]=bal.obitos_es-bal.obitos_mapeados
    emit("T09.csv",bal[ref("T09.csv").columns],["T08","B01"],"gerar_academico.py")
    od["competencia"] = od.ano.astype(str) + "01"
    od["uf_res_ibge"] = od.municipio_res.fillna("").str[:2]
    od.to_csv(temp/"fluxos_mensais.csv",index=False)
    od[od.uf_res_ibge.eq("32")].to_csv(temp/"municipios.csv",index=False)
    controle = b04.query("territorio=='ES' and sexo=='T'").copy()
    controle["habitantes"] = controle.habitantes.astype(int)
    controle.to_csv(temp/"indicadores_anuais.csv",index=False)
    sih.fluxo_regional(temp)
    emit("T01.csv",table(temp/"indicadores_regionais.csv"),["T28"],"fechar_cobertura_sih_camila.fluxo_regional")
    emit("T11.csv",table(temp/"matriz_regional_anual.csv"),["T28"],"fechar_cobertura_sih_camila.fluxo_regional")
    den = cp/"SIM_taxas/RIPSA_DEM101_QA_TOTAIS.csv"
    sih.indicadores_municipais(temp,den)
    emit("T03.csv",table(temp/"indicadores_municipais.csv"),["T28", "RIPSA"],"fechar_cobertura_sih_camila.indicadores_municipais")
    fs=table(cp/"T31_reconstruida.csv").query("territorio=='ES'").rename(columns={"atendimento":"atendimento_es",
        "interregional_es":"interregional_intra_es"})
    origins=od[od.uf_atendimento.eq("ES") & od.regiao_res.eq("INDETERMINADO_OU_EXTERIOR")].groupby("ano").aih.sum()
    fs["origem_indeterminada_no_es"]=fs.ano.map(origins).fillna(0).astype(int)
    fs["aih_residentes_no_es"]=fs.aih_residentes-fs.evasao_aih
    fs["competencias"]=12
    t02=emit("T02.csv",fs[ref("T02.csv").columns],["T31","T28"],"gerar_academico.py")
    rows=[]
    for d in sorted((cp/"RD").iterdir()):
        items=sorted(d.glob("RD*.json"))
        if not items:
            continue
        months={read(f)["uf"]:1 for f in items}
        assert len(months)==27
        rows.append({"ano":int(d.name[:4]),"mes":int(d.name[4:]),"competencia":int(d.name),**months,"ufs_validadas":len(months)})
    emit("B08.csv",pd.DataFrame(rows)[ref("B08.csv").columns],["3.564 recibos RD v4.2"],"gerar_academico.py")
    b09=stage/referencias["B09.csv"].relative_to(acervo)
    gerar_b09(cp,b09)
    evidence[b09.relative_to(stage).as_posix()]={"entradas":["v4.2/CP02/RD"],"gerador":"gerar_b09.py","nivel_candidato":"C"}
    lt=temp/"reposicao-lt/202412"
    shutil.copytree(p["reposicao_lt"],lt,dirs_exist_ok=True)
    conferir_recortes_leitos_camila.conferir_recortes(temp)
    for number, nm in [(13,"municipios"),(14,"regioes")]:
        emit(f"T{number}.csv",table(temp/f"recortes-lt-202412/{nm}.csv"),["LTES2412", "PDR", "CP04"],
             "conferir_recortes_leitos_camila.py")
    inv_src=pd.read_csv(p["manifesto_fontes"],encoding="utf8")
    ed={str(x.competencia):Path(x.caminho) for x in inv_src[inv_src.sistema.eq("SIGTAP")].itertuples()}
    assert len(ed)==132
    dominio=corrigir_servicos_camila.dominio_oficial(ed,p["historico_sigtap"]/"servicos.csv.gz")
    cont, inter, _=corrigir_servicos_camila.historico_sr(etapa,ROOT/"metadata/territorio/pdr_es_2024_tcc_v1.csv",dominio)
    for n, df in ((17,cont[cont.decisao.ne("Provisório")]),(18,inter),(19,cont[cont.decisao.eq("Provisório")])):
        emit(f"T{n}.csv",df,["CNES/SR","SIGTAP","PDR"],"corrigir_servicos_camila.historico_sr")
    def new(n):
        path=stage/referencias[n].relative_to(acervo)
        return table(path)
    est=new("T05.csv")
    pa=new("T06.csv")
    sub=new("T07.csv")
    sub["ano"]=sub.competencia//100
    pm=new("B07.csv")
    clin=table(etapa/"catalogo_clinico.csv")
    sim=totals[["ano","territorio","obitos","habitantes","bruta_100mil","direta_100mil"]]
    sim=b01.query("grupo=='G0' and censo==2022 and sexo_sim=='T' and universo=='todas'")[sim.columns]
    t10=sim.merge(b04.query("sexo=='T'")[["ano","territorio","aih_residentes","evasao_pct","utilizacao_bruta_100mil",
        "padronizada_censo2022_100mil"]],on=["ano","territorio"],validate="one_to_one")
    t10=t10.merge(est.query("id=='SR_CARD'")[["ano","territorio","media_mensal"]].rename(
        columns={"media_mensal":"estabelecimentos_sr116_media"}),on=["ano","territorio"],how="left")
    prod=sub.query("grupo_clinico=='soma_especificos_elegiveis'").groupby(["ano","territorio"]).agg(
        meses=("aprovadas","count"),aprovadas=("aprovadas","sum")).reset_index()
    prod.loc[prod.meses.ne(12),"aprovadas"]=np.nan
    emit("T10.csv",t10.merge(prod,on=["ano","territorio"],how="left"),["B01","B04","T05","T07"],"gerar_academico.py")
    b04=b04.assign(ordem=b04.territorio.map({t:i for i,t in enumerate((*sih.REGIOES,"ES sem Norte"))})).sort_values(
        ["ano","ordem"],kind="stable").drop(columns="ordem")
    b05=b05.assign(ordem=b05.sexo.map({"T":0,"M":1,"F":2,"IGN":3})).sort_values(
        ["ano","ordem"],kind="stable").drop(columns="ordem")
    e=entrega.Entrega(stage)
    entrega.figuras.iniciar()
    entrega.mapa_e_graficos(e,p["ambiente_malhas"],geo,mun,b01,b02,b03,b04,b05,new("T01.csv"),t02,
        od,est,pa,pm,sub,clin,etapa,"","","","")
    # A edição corretiva preserva os pontos e identifica o período e território no desenho.
    corrigir_entrega_camila.redesenhar(stage,p["ambiente_malhas"],inv.loc[inv.figura.ne("")])
    access = SimpleNamespace(w=temp,e=stage,p=p["custodia"],tabela=lambda id_: new(id_+".csv"))
    visuals=visuais.executar(access)
    visuals.to_csv(dest/"figuras_v33.csv",index=False)
    save(dest/"geracao_academica.json",evidence)
    print("Tabelas individuais e figuras acadêmicas",len(evidence),len(e.itens),len(visuals),flush=True)


if __name__=="__main__":
    run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
