"""Conferir o conjunto exploratório publicado e confrontar uma reexecução local."""

import argparse
import csv
from decimal import Decimal, InvalidOperation
import hashlib
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
STATS = ROOT/"resultados_publicos/tcc_camila/analises_estatisticas_v4.2"
CONTROL = ROOT/"docs/estudos/tcc_camila/v4.3/controles_v4.3.2"
SCHEMAS = {
    "RESULTADOS_MODELOS.csv":(92,"id metodo alvo medida","valor inf sup p"),
    "COMPARACAO_METODOS.csv":(58,"id metodo","n"),
    "DIAGNOSTICOS_MODELOS.csv":(21,"id","n dispersao acf1 cook_max rho"),
    "ANALISES_SENSIBILIDADE.csv":(105,"id cenario medida","valor"),
    "KITAGAWA_ESTRATOS_v4.3.2.csv":(51,"id ano1 ano2 idade","comp taxa"),
    "MULTIPLICIDADE_KENDALL.csv":(6,"id","p_nominal acf1_linear p_holm_exploratorio"),
    "FLUXOS_DESCRITIVOS.csv":(44,"ano regiao","residentes propria retencao_pct evasao evasao_pct atracao atendimento atracao_pct entre_regioes hhi_uf fracao_evasao_destino"),
    "INVENTARIO_MODELOS.csv":(66,"id metodo alvo status",""),
    "INVENTARIO_UNIDADES.csv":(10,"indicador territorio sexo","n anos ausentes zeros menor_5 minimo maximo exposicao_ausente exposicao_nao_positiva"),
    "ENTRADAS_MODELOS.csv":(9,"fonte","tamanho"),
    "CONTRAPROVAS_INDEPENDENTES.csv":(36,"contraprova","R Python"),
    "CONTRAPROVA_KITAGAWA_ESTRATOS.csv":(51,"id ano1 ano2 idade","composicao_R composicao_Python taxas_R taxas_Python"),
}


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def table(path, keys):
    """Validar estrutura e unicidade das chaves de uma tabela CSV."""
    with path.open(encoding="utf-8-sig",newline="") as stream:
        reader=csv.DictReader(stream)
        fields=tuple(reader.fieldnames or [])
        if not fields or len(set(fields))!=len(fields) or not set(keys)<=set(fields):
            raise ValueError(f"Esquema inválido: {path.name}")
        values={}
        for row in reader:
            key=tuple(row[f] for f in keys)
            if None in row or None in row.values() or any(v=="" for v in key) or key in values:
                raise ValueError(f"Linha incompleta ou chave repetida: {path.name} {key}")
            values[key]=row
    return fields,values


def numeric(left, right, column):
    """Comparar números finitos, preservando ausentes e valores-p muito pequenos."""
    if not left or not right:
        return left==right
    try:
        a,b=Decimal(left),Decimal(right)
    except InvalidOperation:
        return False
    if not a.is_finite() or not b.is_finite():
        return False
    if a==b:
        return True
    if a==0 or b==0 or (a==a.to_integral_value() and b==b.to_integral_value()):
        return False
    a,b=float(a),float(b)
    return math.isclose(a,b,rel_tol=5e-12,abs_tol=0 if column.startswith("p") else 1e-10)


def compare(orig, other, keys, numbers):
    """Confrontar esquema, chaves, valores, zeros e ausências."""
    fields, a=table(orig,keys)
    other_fields,b=table(other,keys)
    if fields!=other_fields or set(a)!=set(b):
        raise ValueError(f"Esquema ou chaves divergentes em {orig.name}")
    for k in a:
        for col in fields:
            equal=numeric(a[k][col],b[k][col],col) if col in numbers else a[k][col]==b[k][col]
            if not equal:
                raise ValueError(f"Valor divergente em {orig.name}, chave {k}, campo {col}")
    return len(a)


def verify(local=None, proof=None):
    """Conferir hashes, cardinalidades, chaves e reexecução opcional."""
    for base in (STATS,CONTROL):
        _, manifest=table(base/"MANIFESTO_PUBLICO.csv",["arquivo"])
        for (name,), row in manifest.items():
            p=(base/name).resolve()
            if not p.is_relative_to(base.resolve()) or p.stat().st_size!=int(row["bytes"]) or sha(p)!=row["sha256"]:
                raise ValueError(f"Manifesto divergente: {name}")
    for name,(size,keystr,numstr) in SCHEMAS.items():
        keys,nums=keystr.split(),numstr.split()
        ref=STATS/name
        fields, rows=table(ref,keys)
        if len(rows)!=size or not set(nums)<=set(fields):
            raise ValueError(f"Cardinalidade ou campos esperados divergentes: {name}")
        for r in rows.values():
            if any(not numeric(r[col],r[col],col) for col in nums):
                raise ValueError(f"Dado numérico inválido: {name}")
        if local and name!="ENTRADAS_MODELOS.csv":
            p=proof if name.startswith(("CONTRAPROVA","COMPARACAO")) else local
            target="KITAGAWA_ESTRATOS.csv" if name=="KITAGAWA_ESTRATOS_v4.3.2.csv" else name
            compare(ref,p/target,keys,nums)
    _, evidence=table(CONTROL/"MATRIZ_REPRODUCAO_318.csv",["caminho_original"])
    _, origins=table(ROOT/"docs/estudos/tcc_camila/CATALOGO_RESULTADOS_318.csv",["arquivos_publicos_correspondentes"])
    if len(evidence)!=318 or set(evidence)!=set(origins):
        raise ValueError("Cobertura divergente dos controles de reprodução")
    _, references=table(CONTROL/"MATRIZ_FONTES_E_DEPENDENCIAS.csv",["caminho_original"])
    if set(references)!=set(evidence):
        raise ValueError("Dependências sem correspondência na matriz de 318 itens")
    _, inputs=table(STATS/"ENTRADAS_MODELOS.csv",["fonte"])
    for (name,), row in inputs.items():
        path=(ROOT/name).resolve()
        if not path.is_relative_to(ROOT):
            raise ValueError(f"Insumo externo ao checkout: {name}")
        payload=path.read_bytes()
        if name=="config/estudos/pesos_brasil_censos.csv":
            payload=payload.replace(b"\r\n",b"\n")
        if len(payload)!=int(row["tamanho"]) or hashlib.sha256(payload).hexdigest()!=row["sha256"]:
            raise ValueError(f"Insumo de referência divergente: {name}")
    for key,row in evidence.items():
        if row["sha256_original"]!=origins[key]["sha256_original"]:
            raise ValueError(f"Hash histórico divergente: {key}")
    print(f"{len(SCHEMAS)} tabelas estatísticas e {len(evidence)} registros de reprodução conferidos")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--execucao-r",type=Path)
    p.add_argument("--contraprovas",type=Path)
    a=p.parse_args()
    if bool(a.execucao_r)!=bool(a.contraprovas):
        p.error("Indique as duas pastas da reexecução")
    verify(a.execucao_r,a.contraprovas)
