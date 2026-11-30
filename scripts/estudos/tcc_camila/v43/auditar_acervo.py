"""Conciliar os 318 objetos com a produção de duas execuções independentes."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path

from conferir_saida import compare
from reproduzir_estudo import ROOT, read, save, sha

ACADEMIC = "resultados_publicos/tcc_camila/arquivos_homologados/"
INSTITUTION = "resultados_publicos/observatorio_sus_es/arquivos_homologados/"
GENERATORS = {
    "academico": "gerar_academico.py; scripts/entrega_academica_camila.py; scripts/camila_v33/visuais.py",
    "v34": "scripts/estudos/tcc_camila/v34; geradores históricos v3.4",
    "v341": "scripts/estudos/tcc_camila/v341; geradores históricos v3.4.1",
    "publico": "scripts/estudos/tcc_camila/projecao.py e produtos.py",
    "metadados": "gerar_metadados.py; scripts/corrigir_servicos_camila.py",
    "documental": "",
}


def rows(path):
    """Carregar catálogo tabular com campos em UTF-8."""
    with path.open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))


def emit(path, data):
    """Registrar linhas em CSV com cabeçalho estável."""
    with path.open("w",encoding="utf-8",newline="") as stream:
        w=csv.DictWriter(stream,fieldnames=list(data[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(data)


def locate(path, exec_root, academic):
    """Resolver uma saída de gerador sem aceitar o próprio original como réplica."""
    base=path.removeprefix(ACADEMIC).removeprefix(INSTITUTION)
    p=Path(base)
    parts=p.parts
    if parts[0]=="09_COMPLEMENTO_v34":
        return "v34",exec_root/"v34"/Path(*parts[1:]),"SIM, CNES, SIH/RD, SIA/PA e SIGTAP conforme a família"
    if parts[0]=="10_SOBREPOSICOES_v341" and "05_referencias" not in parts:
        fr="Observatorio" if path.startswith(INSTITUTION) else "TCC"
        v=exec_root/"v341"
        if "01_materiais" in parts:
            return "v341",v/"C"/fr/p.name,"CNES, SIH/RD-ES, PA/ES e SIGTAP"
        if "04_controles" in parts:
            return "v341",v/"C/Controles"/p.name,"CNES, SIH/RD-ES, PA/ES e SIGTAP"
        for f in [v/"A"/p.name,v/"B"/p.name]:
            if f.is_file():
                return "v341",f,"CNES, SIH/RD-ES, PA/ES e SIGTAP"
        return "v341",v/"B"/p.name,"CNES, SIH/RD-ES, PA/ES e SIGTAP"
    if base.startswith("arquivos/resultados_publicos/"):
        return "publico",exec_root/"aberto"/Path(*parts[-2:]),"Agregados homologados da edição aberta"
    if parts[0] in {"01_BASES_E_INDICADORES","02_TABELAS","03_GRAFICOS","04_MAPAS_E_FLUXOS"}:
        return "academico",academic/"academico"/p,"SIM, SIH/RD, SIA/PA, CNES, SIGTAP, PDR e RIPSA por recorte"
    if p.name in {"dicionario_indicadores_v34.csv"}:
        return "v34",exec_root/"v34"/p.name,"Dicionário da edição anterior e definições aprovadas"
    if p.name in {"catalogo_clinico.csv","intervalos_sigtap.csv.gz","procedimentos.csv.gz","decisoes_sr_por_competencia.csv"}:
        return "metadados",exec_root/"metadados"/p.name,"SIGTAP, CNES, SIA/PA e parâmetros clínicos homologados"
    return "documental",None,"Edição histórica e metadados de referência"


def compare_visual_receipt(ref, new, left_visuals, right_visuals):
    """Conferir recibo de renderização, incluindo o motivo de SHA visual variável."""
    a,b=rows(ref),rows(new)
    fields=("id","frente","tabela","linhas_tabela","sha256_tabela","png","largura","altura","verificado")
    left={r["id"]:r for r in a}
    right={r["id"]:r for r in b}
    if len(left)!=len(a) or len(right)!=len(b) or left.keys()!=right.keys():
        return "DIVERGENTE","chaves do recibo visual divergentes"
    for key, prior in left.items():
        observed=right[key]
        if any(prior[f]!=observed[f] for f in fields):
            return "DIVERGENTE",f"{key}: campos de validação visual divergentes"
        x,y=left_visuals(prior),right_visuals(observed)
        if sha(x)!=prior["svg"] or sha(y)!=observed["svg"]:
            return "DIVERGENTE",f"{key}: hash declarado no recibo inconsistente"
        result, detail=compare(x,y)
        if result not in {"BIT A BIT","EQUIVALENTE"}:
            return "DIVERGENTE",f"{key}: {detail}"
    cls="BIT A BIT" if sha(ref)==sha(new) else "EQUIVALENTE"
    return cls,f"{len(a)} linhas; campos, tabelas de pontos e PNG iguais; hashes SVG conferidos com metadados variáveis"

def main(args):
    """Registrar identidade, equivalência, divergência ou ausência por arquivo."""
    entries=rows(args.escopo)
    cached={r["caminho_original"]:r for r in rows(args.comparacoes_anteriores)} if args.comparacoes_anteriores else {}
    assert len(entries)==318 and len({r["arquivo_homologado"] for r in entries})==318
    args.saida.mkdir(parents=True,exist_ok=True)
    summary=[]
    reference_names={"Quadro_Denominadores_CNES_SIA_SIH_2024.csv","pdr_es_2024_tcc_v1.csv"}
    historic_roots=[args.custodia/n for n in (
        "mandato-v3.2.1","mandato-v3.3","mandato-v3.3.1","mandato-v3.4","mandato-v3.4.1","mandato-v3.4.2")]
    docs={}
    for path in (p for root in historic_roots for p in root.rglob("*") if p.is_file() and p.suffix in {".csv",".gz"}):
        docs.setdefault(path.name,[]).append(path)
    scientific_index={}
    idx=ROOT/ACADEMIC/"00_LEIA_PRIMEIRO/inventario_produtos.csv"
    for item in rows(idx):
        for rel in (item.get("tabela",""),item.get("figura","")):
            if rel:
                scientific_index[ACADEMIC+rel]=item
                if rel.endswith(".svg"):
                    scientific_index[ACADEMIC+rel[:-4]+".png"]=item
    for entry in entries:
        path=entry["arquivo_homologado"]
        ref=ROOT/path
        digest=sha(ref)
        assert digest==entry["sha256_original"] and ref.stat().st_size==int(entry["bytes"]),path
        fam, a, oficial=locate(path,args.exec_a,args.aca_a)
        _, b, _=locate(path,args.exec_b,args.aca_b)
        result="NÃO REPRODUZIDO"
        proof="Saída do gerador ainda ausente"
        level="A"
        repeat=""
        if ref.name in reference_names:
            result,proof="REFERÊNCIA CONFERIDA","Artefato histórico referencial verificado por tamanho e SHA-256"
        if fam=="documental":
            matched=next((p for p in docs.get(ref.name,[]) if p.stat().st_size==ref.stat().st_size and sha(p)==digest),None)
            if matched:
                result,proof="REFERÊNCIA CONFERIDA","Registro da edição histórica conferido em "+matched.relative_to(args.custodia).as_posix()
        if a and a.is_file():
            try:
                pin=cached.get(path,{})
                if (pin.get("status_final") in {"BIT A BIT","EQUIVALENTE"}
                    and pin.get("sha256_original")==digest and pin.get("sha256_saida")==sha(a)
                    and b and b.is_file() and pin.get("sha256_saida_b")==sha(b)):
                    result=pin["status_final"]
                    proof=pin["evidencia_numerica"] or pin["evidencia_visual"]
                    repeat=pin["comparacao_entre_execucoes"]
                elif ref.name=="figuras_verificadas.csv":
                    def ref_vis(r):
                        prefix=ACADEMIC if r["frente"]=="TCC" else INSTITUTION
                        return ROOT/prefix/"10_SOBREPOSICOES_v341/01_materiais"/(r["id"]+".svg")
                    def run_vis(root, r):
                        return root/"v341/C"/r["frente"]/(r["id"]+".svg")
                    result,proof=compare_visual_receipt(ref,a,ref_vis,lambda r:run_vis(args.exec_a,r))
                    if b and b.is_file():
                        status,detail=compare_visual_receipt(a,b,lambda r:run_vis(args.exec_a,r),lambda r:run_vis(args.exec_b,r))
                        repeat=status+" · "+detail
                else:
                    result,proof=compare(ref,a)
                    if b and b.is_file():
                        repeat, detail=compare(a,b)
                        repeat += " · "+detail
                if result in ("BIT A BIT","EQUIVALENTE"):
                    level="B"
            except Exception as ex:
                result="DIVERGENTE"
                proof=f"Erro ao verificar a saída: {type(ex).__name__} {ex}"
        typ={"png":"figura raster","svg":"figura vetorial","geojson":"geometria","parquet":"matriz de dados"}.get(ref.suffix[1:],"tabela ou registro")
        pendencia={"NÃO REPRODUZIDO":"Recuperar insumo/gerador e executar o percurso",
            "DIVERGENTE":"Classificar diferença antes de aceitar a equivalência"}.get(result,"")
        eligible=level=="B" and path in args.c_confirmados
        if eligible:
            level="C (encadeado com CP02 v4.2)"
        meta=scientific_index.get(path,{})
        out=dict(identificador=meta.get("id",ref.name.split(".")[0]),caminho_original=path,formato=ref.suffix[1:],bytes_original=entry["bytes"],
            sha256_original=digest,tipo=typ,indicador_ou_funcao=meta.get("titulo",ref.parent.name),origens_oficiais=meta.get("fonte",oficial),
            intermediarios=meta.get("base",fam),script_gerador=GENERATORS[fam],parametros=meta.get("numerador_denominador","Recorte histórico conforme o gerador"),
            dependencias="Consultar guia de instalação",dados_necessarios=oficial,referencia=path,
            saida_a=a.relative_to(args.raiz).as_posix() if a and a.is_file() else "",
            sha256_saida=sha(a) if a and a.is_file() else "",saida_b=b.relative_to(args.raiz).as_posix() if b and b.is_file() else "",
            sha256_saida_b=sha(b) if b and b.is_file() else "",comparacao=result,evidencia_numerica=proof if typ not in {"figura raster","figura vetorial"} else "",
            evidencia_visual=proof if typ in {"figura raster","figura vetorial"} else "",comparacao_entre_execucoes=repeat,
            nivel_demonstrado=level,status_final=result,pendencia=pendencia)
        summary.append(out)
        print(len(summary),result,path,flush=True)
    assert len(summary)==318
    emit(args.saida/"MATRIZ_REPRODUCAO_INTEGRAL_318.csv",summary)
    emit(args.saida/"INVENTARIO_REPRODUCAO_318.csv",[{k:r[k] for k in (
        "identificador","caminho_original","formato","bytes_original","sha256_original","tipo","indicador_ou_funcao")} for r in summary])
    emit(args.saida/"MATRIZ_FONTES_E_DEPENDENCIAS.csv",[{k:r[k] for k in (
        "identificador","caminho_original","origens_oficiais","intermediarios","script_gerador","parametros","dependencias","dados_necessarios")} for r in summary])
    pending=[r for r in summary if r["status_final"] in {"DIVERGENTE","NÃO REPRODUZIDO"}]
    if pending:
        emit(args.saida/"PENDENCIAS_DE_REPRODUCAO.csv",pending)
    tabular=[r for r in summary if r["formato"] in ("csv","gz","parquet")]
    visual=[r for r in summary if r["formato"] in ("svg","png","geojson")]
    emit(args.saida/"REGISTRO_TABELAS.csv",tabular)
    emit(args.saida/"REGISTRO_FIGURAS_E_MAPAS.csv",visual)
    totals=Counter(r["status_final"] for r in summary)
    save(args.saida/"resumo.json",{"inventariados":318,"receitas_identificadas":sum(bool(r["script_gerador"]) for r in summary),
        "saidas_regeneradas":sum(bool(r["saida_a"]) for r in summary),"situacoes":totals,
        "niveis":Counter(r["nivel_demonstrado"] for r in summary),
        "repeticoes_verificadas":sum(r["comparacao_entre_execucoes"].startswith(("BIT A BIT","EQUIVALENTE")) for r in summary)})
    print(totals,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("escopo","raiz","exec-a","exec-b","aca-a","aca-b","saida","custodia"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--comparacoes-anteriores",type=Path)
    inputs=parser.parse_args()
    inherited=rows(inputs.escopo)
    inputs.c_confirmados={r["arquivo_homologado"] for r in inherited if "reconstrução tabular" in r["alcance_da_verificacao"]}
    main(inputs)
