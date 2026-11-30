"""Gerar B09 a partir dos cubos nacionais RD certificados."""

import csv
from collections import Counter
from pathlib import Path
import sys

from indicadores_sih_nacional_camila import territorios
from observatorio_sus.estudos.camila.sim import GRUPOS
from reproduzir_estudo import read, sha


def gerar(checkpoint, saida):
    """Somar AIHs de residentes por competência, território, CID e UF de atendimento."""
    contador=Counter()
    parts=sorted((checkpoint/"RD").glob("*/RD*.json"))
    assert len(parts)==3564
    by_year = {m.name:0 for m in sorted((checkpoint/"RD").iterdir()) if m.is_dir()}
    for note in parts:
        r=read(note)
        comp,uf=r["competencia"],r["uf"]
        by_year[comp]+=1
        path=note.with_suffix(".csv")
        assert sha(path)==r["saida_sha256"]
        with path.open(encoding="utf-8-sig",newline="") as f:
            for x in csv.DictReader(f):
                if not x["municipio_res"].startswith("32"):
                    continue
                code=int(x["diagnostico"][1:3])
                groups=["G0",*(key for key,(low,high) in GRUPOS.items() if low<=code<=high)]
                for a in territorios(x["regiao_res"]):
                    for group in groups:
                        contador[comp,a,group,uf]+=int(x["aih"])
    assert len(by_year)==132 and set(by_year.values())=={27}
    saida.parent.mkdir(parents=True,exist_ok=True)
    with saida.open("w",encoding="utf8",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["competencia","territorio","grupo","uf_atendimento","aih"])
        w.writerows((*k,n) for k,n in sorted(contador.items()))
    print(len(contador),"chaves em B09")

if __name__=="__main__":
    gerar(*map(Path,sys.argv[1:]))
