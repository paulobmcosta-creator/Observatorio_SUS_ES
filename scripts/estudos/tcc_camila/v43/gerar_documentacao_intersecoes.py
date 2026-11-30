"""Executar a documentação histórica de interseções em diretório independente."""

from pathlib import Path
import runpy
import shutil
import sys

from reproduzir_estudo import TCC, read, save, sha

config,output=map(Path,sys.argv[1:])
roles={k:(config.parent/v).resolve() for k,v in read(config).items()}
old=roles["custodia"]/"mandato-v3.4.1"
stage=output/"v341"
sys.path.insert(0,str(TCC/"v341"))
import comum
comum.paths=lambda:(stage,old,roles["academico_v34"],output/"v34/INTEGRACAO")
for n in ("guia_de_leitura.md","roteiro_complementar.md"):
    shutil.copyfile(old/"C/TCC"/n,stage/"C/TCC"/n)
steps={}
for name in ("documentar","revisar_figuras"):
    p=old/"codigo"/(name+".py")
    runpy.run_path(str(p),run_name="__main__")
    steps[name]={"codigo_sha256":sha(p),"estado":"executado"}
save(output/"execucao_documentacao_v341.json",steps)
