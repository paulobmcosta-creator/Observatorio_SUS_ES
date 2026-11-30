"""Contraprovar os experimentos v4.2 e regenerar o comparativo e as figuras."""

import argparse
import csv
from itertools import combinations
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
REGIONS = ["Central","Metropolitana","Norte","Sul"]
OTHER = [v for v in REGIONS if v != "Norte"]
KIT = [("ES",["ES"],2014,["ES"],2024),("Norte",["Norte"],2014,["Norte"],2024),
       ("Norte_demas",OTHER,2024,["Norte"],2024)]
ADVICE = {
    "Poisson":("EXPLORATÓRIO","Referência para avaliar sobredispersão; erros nominais não acomodam a dependência."),
    "Quasi-Poisson":("SENSIBILIDADE","Reescala incerteza por dispersão; coeficientes coincidem com Poisson sob a mesma média."),
    "Binomial negativa":("SENSIBILIDADE","Variância quadrática; comparar influência, dispersão e estimativas com quasi. Dependência residual permanece."),
    "Fay–Feuer":("COMPLEMENTAR","Intervalo de taxa direta sob Poisson independente dentro de território/ano."),
    "Fay–Feuer + Bonferroni":("PRINCIPAL CANDIDATO","Contrastes de áreas disjuntas em 2014 e 2024; IC condicional. SIH interpreta AIHs, com possível recorrência."),
    "Kitagawa":("COMPLEMENTAR","Explicita composição etária e taxas específicas para diferenças brutas de idade conhecida."),
    "Linear":("EXPLORATÓRIO","Referência descritiva; IC t sob independência, somente 11 anos."),
    "Theil–Sen":("COMPLEMENTAR","Inclinação robusta descritiva; melhor para comunicar direção e escala, sem p confirmatório."),
    "Mann–Kendall":("EXPLORATÓRIO","Tau e p nominal, com Holm para as seis séries; autocorrelação pode invalidar p."),
    "Prais–Winsten":("SENSIBILIDADE","Inclinações log e rho estimado com 11 observações; não assumir precisão condicional como confirmação."),
    "Segmentada exploratória":("EXPLORATÓRIO","Triagem de nós e instabilidade. Não usar como Joinpoint NCI confirmatório."),
}


def write_csv(path, rows):
    """Salvar com cabeçalho explícito e serialização estável."""
    with path.open("w",encoding="utf8",newline="") as f:
        w = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def verify(results, strata, series, weights, kit):
    """Recalcular 36 contraprovas históricas e conferir os 51 estratos de Kitagawa."""
    checks, kit_checks = [], []
    def check(item, x, y):
        if not math.isclose(float(x),float(y),rel_tol=5e-12,abs_tol=1e-10):
            raise ValueError(f"Contraprova divergente: {item}")
        checks.append(dict(contraprova=item,R=x,Python=y))

    def cube(system, year, areas):
        x = strata.query("sistema==@system and ano==@year and territorio in @areas and sexo=='T' and idade_inicio>=0")
        counts = x.groupby("idade_inicio")[["eventos","habitantes"]].sum()
        if len(counts)!=17 or not counts.habitantes.gt(0).all():
            raise ValueError("Denominador estratificado incompleto")
        return counts

    for (t,i),d in series.groupby(["territorio","indicador"]):
        id_ = f"{t}-{i}"
        ts = list(d.sort_values("ano")[["ano","valor"]].itertuples(index=False,name=None))
        med = np.median([(b[1]-a[1])/(b[0]-a[0]) for a,b in combinations(ts,2)])
        check(id_,results.query("id==@id_ and metodo=='Theil–Sen'").valor.item(),med)
    for system in ("SIM","SIH"):
        for year in (2014,2024):
            left,right = cube(system,year,["Norte"]),cube(system,year,OTHER)
            for census in (2010,2022):
                p = weights[weights.censo==census].set_index("idade_inicio").peso_todas
                a,b = [float((p*x.eventos/x.habitantes).sum()*1e5) for x in (left,right)]
                id_ = f"{system}-DSR-{year}-{census}"
                ref = results[results.id.eq(id_)]
                check(id_+" taxa Norte",ref.query("alvo=='Norte'").valor.item(),a)
                check(id_+" razão",ref.query("medida=='razão de taxas'").valor.item(),a/b)
                check(id_+" diferença",ref[ref.medida.str.startswith("diferença")].valor.item(),a-b)
    key = ["id","ano1","ano2","idade"]
    if len(kit)!=51 or kit.duplicated(key).any():
        raise ValueError("Kitagawa exige 51 chaves únicas de contraste e idade")
    for label,first,y,last,z in KIT:
        a,b = cube("SIM",y,first),cube("SIM",z,last)
        id_ = "KIT-"+label
        result = results[results.id.eq(id_)]
        known = 1e5*(b.eventos.sum()/b.habitantes.sum()-a.eventos.sum()/a.habitantes.sum())
        check(id_,result[result.medida.str.startswith("diferença")].valor.item(),known)
        check(id_+" fechamento",result[result.medida.str.startswith("componente")].valor.sum(),known)
        wa = a.habitantes/a.habitantes.sum()
        wb = b.habitantes/b.habitantes.sum()
        ra,rb = 1e5*a.eventos/a.habitantes,1e5*b.eventos/b.habitantes
        ref = kit.query("id==@label and ano1==@y and ano2==@z").set_index("idade").sort_index()
        comp,taxa = (wb-wa)*(ra+rb)/2,(rb-ra)*(wa+wb)/2
        if not ref.index.equals(comp.index):
            raise ValueError(f"Faixas divergentes em {id_}")
        np.testing.assert_allclose(ref.comp,comp,rtol=5e-12,atol=1e-10)
        np.testing.assert_allclose(ref.taxa,taxa,rtol=5e-12,atol=1e-10)
        for age,row in ref.iterrows():
            kit_checks.append(dict(id=label,ano1=y,ano2=z,idade=age,composicao_R=row.comp,
                composicao_Python=comp[age],taxas_R=row.taxa,taxas_Python=taxa[age]))
    limits = results[results["inf"].notna() & results["sup"].notna()]
    if not ((limits["inf"]<=limits["valor"]) & (limits["valor"]<=limits["sup"])).all():
        raise ValueError("Intervalo divergente")
    return checks,kit_checks


def comparison(results, diagnostics, sensitivity):
    """Reconstituir a síntese histórica com todas as combinações exploratórias."""
    rows = []
    for (id_,method), r in results.groupby(["id","metodo"],sort=False):
        d = diagnostics[diagnostics.id.eq(id_+"-PW" if method=="Prais–Winsten" else id_)]
        rec,note = ADVICE[method]
        values = "; ".join(f"{x.medida}: {x.valor:.5g}" for x in r.itertuples() if pd.notna(x.valor))
        intervals = "; ".join(f"[{x.inf:.5g}, {x.sup:.5g}]" for x in r.itertuples() if pd.notna(x.inf))
        sens = "; ".join(f"{x.cenario}={x.valor:.4g}" for x in sensitivity[sensitivity.id.eq(id_)].itertuples()
                        if pd.notna(x.valor))
        rows.append(dict(id=id_,metodo=method,n=int(d.iloc[0].n) if len(d) else "",resultado=values,
                         intervalos=intervals,recomendacao=rec,parecer=note,sensibilidade=sens))
    return rows


def figures(results, dest):
    """Reproduzir as duas representações gráficas históricas."""
    dest.mkdir(exist_ok=True)
    plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"none","svg.hashsalt":"v42-tcc-camila",
                        "axes.spines.top":False,"axes.spines.right":False,"axes.titlelocation":"left"})
    def export(fig, name):
        fig.savefig(dest/(name+".svg"),metadata={"Date":None},bbox_inches="tight")
        fig.savefig(dest/(name+".png"),dpi=165,bbox_inches="tight")
        plt.close(fig)

    selected=results[(results.metodo=="Fay–Feuer + Bonferroni") & (results.medida=="diferença por 100 mil")]
    labels=[]
    fig,ax=plt.subplots(figsize=(8.3,5.6))
    for j,r in enumerate(selected.itertuples()):
        system,_,year,census=r.id.split("-")
        labels.append(f"{system} {year} · Brasil/Censo {census}")
        ax.errorbar(r.valor,j,xerr=[[r.valor-r.inf],[r.sup-r.valor]],marker="o",
                    color="#176071" if census=="2022" else "#a44e34",capsize=4)
    ax.set_yticks(range(len(labels)),labels)
    ax.invert_yaxis()
    ax.axvline(0,color="#6a7b81")
    ax.set_title("Norte e as demais Regiões de Saúde conhecidas",weight="bold")
    ax.set_xlabel("Diferença de taxas (Norte − demais), por 100 mil habitantes\nIC condicionais por projeção de intervalos gama marginais")
    ax.grid(axis="x",alpha=.2)
    export(fig,"contrastes_exploratorios")

    fig,ax=plt.subplots(figsize=(8,4.5))
    rows=results[(results.metodo=="Kitagawa") & results.medida.str.startswith("componente")]
    for i,(_, group) in enumerate(rows.groupby("alvo",sort=False)):
        ax.barh(i-.15,group.valor.iloc[0],height=.27,color="#176071",label="Composição etária" if i==0 else None)
        ax.barh(i+.15,group.valor.iloc[1],height=.27,color="#a44e34",label="Taxas específicas" if i==0 else None)
    ax.axvline(0,color="#6a7b81")
    ax.set_yticks(range(3),["ES · 2024−2014","Norte · 2024−2014","Norte−demais · 2024"])
    ax.set_title("Componentes da diferença de mortalidade bruta",weight="bold")
    ax.set_xlabel("Óbitos por 100 mil habitantes · idade conhecida")
    ax.legend(loc="upper center",bbox_to_anchor=(0.5,-.16),ncol=2,frameon=False)
    export(fig,"kitagawa_idade_conhecida")


def main(source, dest):
    """Ler a execução R, emitir controles e registrar as cardinalidades."""
    if dest.resolve().is_relative_to(ROOT):
        raise ValueError("Use destino externo ao checkout")
    dest.mkdir(parents=True,exist_ok=True)
    results, diagnostics, sensitivity, strata, series, weights, kit = [pd.read_csv(source/name) for name in (
        "RESULTADOS_MODELOS.csv","DIAGNOSTICOS_MODELOS.csv","ANALISES_SENSIBILIDADE.csv",
        "INSUMO_ESTRATOS.csv","INSUMO_SERIES.csv","INSUMO_PESOS.csv","KITAGAWA_ESTRATOS.csv")]
    checks, kit_checks = verify(results,strata,series,weights,kit)
    compare = comparison(results,diagnostics,sensitivity)
    write_csv(dest/"CONTRAPROVAS_INDEPENDENTES.csv",checks)
    write_csv(dest/"CONTRAPROVA_KITAGAWA_ESTRATOS.csv",kit_checks)
    write_csv(dest/"COMPARACAO_METODOS.csv",compare)
    figures(results,dest/"figuras")
    print(f"{len(results)} resultados, {len(compare)} comparações, {len(checks)} contraprovas históricas e {len(kit_checks)} por faixa")


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--insumos",required=True,type=Path)
    p.add_argument("--saida",required=True,type=Path)
    a=p.parse_args()
    main(a.insumos,a.saida)
