"""Executar os geradores versionados em custódia com uma raiz de trabalho nova."""

import argparse
import csv
import os
from pathlib import Path
import runpy
import subprocess
import sys

from reproduzir_estudo import read, save, sha


def junction(source, dest):
    """Criar um alias local para leitura dos insumos, sem copiar ou mover originais."""
    if dest.is_dir() and dest.resolve() == source.resolve():
        return
    if os.name == "nt":
        env = dict(os.environ, OBS_V43_LINK=str(dest), OBS_V43_TARGET=str(source))
        subprocess.run(["pwsh", "-NoProfile", "-Command",
            "New-Item -ItemType Junction -Path $env:OBS_V43_LINK -Target $env:OBS_V43_TARGET | Out-Null"],
            check=True, env=env)
    else:
        dest.symlink_to(source, target_is_directory=True)


def run(config, output, passos):
    """Reutilizar a configuração explícita e registrar cada script executado."""
    roles = {k:(config.parent / v).resolve() for k,v in read(config).items()}
    w = output / "estrutura_historica_v34"
    w.mkdir(exist_ok=True)
    dados = roles["edicao_operacional"]
    scripts = dados / "codigo"
    sys.path.insert(0, str(scripts))
    import apoio

    def folder(n):
        """Adaptar o contrato anterior de pastas à execução isolada."""
        destino = w/"B"/n
        destino.mkdir(parents=True, exist_ok=True)
        return w, roles["custodia"], roles["academico_anterior"], destino

    apoio.folder = folder
    for label, source in [("B",output/"v34"),("projecoes",dados/"projecoes"),
                          ("originais-assistencia",dados/"originais-assistencia")]:
        junction(source,w/label)
    proveniencia = {}

    for item in passos:
        script=scripts/(item+".py")
        try:
            runpy.run_path(str(script),run_name="__main__")
            state="executado"
        except Exception as ex:
            state=f"falha: {type(ex).__name__} {ex}"
        print(item,state,flush=True)
        proveniencia[item]={"sha256_codigo":sha(script),"estado":state}
    save(output/"execucao_controles.json",proveniencia)
    return any(v["estado"]!="executado" for v in proveniencia.values())


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("saida", type=Path)
    parser.add_argument("--passos", nargs="+", choices=["complementos","contraprovar","sobreposicao","dicionarizar","checkpoints"], default=["complementos","contraprovar","sobreposicao","dicionarizar","checkpoints"])
    a=parser.parse_args()
    sys.exit(run(a.config.resolve(), a.saida.resolve(), a.passos))
