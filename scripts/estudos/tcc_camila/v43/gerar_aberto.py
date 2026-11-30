"""Recriar as projeções abertas da edição histórica com entradas fixadas por hash."""

from pathlib import Path
import shutil
import sys

from reproduzir_estudo import ROOT, TCC, read, sha

sys.path.insert(0,str(TCC))
from projecao import projetar
from produtos import gerar

def run(output):
    """Resolver os oito agregados certificados e executar os geradores abertos."""
    catalogo=ROOT/"resultados_publicos/tcc_camila/arquivos_homologados"
    shadow=output/"entradas_abertas"
    cfg=read(TCC/"fontes_agregadas.json")
    for role, spec in cfg.items():
        rel=Path(spec["caminho"])
        options=[p for p in catalogo.rglob(rel.name) if p.is_file() and p.stat().st_size==spec["bytes"]]
        candidates=[p for p in options if sha(p)==spec["sha256"]]
        if len(candidates)!=1:
            raise ValueError(f"Agregado certificado ambíguo ou ausente: {role}")
        dest=shadow/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(candidates[0],dest)
    saida=output/"aberto"
    projetar(shadow,saida/"dados")
    gerar(saida/"dados",saida)
    print("Projeções e figuras abertas produzidas")


if __name__=="__main__":
    run(Path(sys.argv[1]).resolve())
