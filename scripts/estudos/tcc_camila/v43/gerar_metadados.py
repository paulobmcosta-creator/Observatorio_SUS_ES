"""Reconstruir os anexos tabulares derivados das tabelas históricas de normas."""

import csv
from pathlib import Path
import sys

import pandas as pd
from corrigir_servicos_camila import dominio_oficial

from reproduzir_estudo import read, sha

config,saida=map(Path,sys.argv[1:])
p={k:(config.parent/v).resolve() for k,v in read(config).items()}
dir_=saida/"metadados"
dir_.mkdir(exist_ok=True)
for grupo,nome,papel in [
    ("catalogo_clinico.csv","catalogo_clinico.csv","agregados_oferta"),
    ("intervalos_sigtap.csv.gz","intervalos_sigtap.csv.gz","agregados_oferta"),
    ("procedimentos.csv.gz","procedimentos.csv.gz","historico_sigtap"),
]:
    base=p[papel]
    inp=base/nome
    assert sha(inp)==read(base/"recibo.json")["saidas"][nome]
    d=pd.read_csv(inp,dtype=str,keep_default_na=False)
    d.to_csv(dir_/grupo,index=False,lineterminator="\n")
with p["manifesto_fontes"].open(encoding="utf-8-sig",newline="") as stream:
    fontes={r["competencia"]:Path(r["caminho"]) for r in csv.DictReader(stream) if r["sistema"]=="SIGTAP"}
assert len(fontes)==132
tab=dominio_oficial(fontes,p["historico_sigtap"]/"servicos.csv.gz")
tab.to_csv(dir_/"decisoes_sr_por_competencia.csv",index=False,lineterminator="\n")
print(len(tab),"linhas de domínio SIGTAP")
