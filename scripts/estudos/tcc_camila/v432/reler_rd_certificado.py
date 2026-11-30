"""Reproduzir os cubos RD da v4.2 a partir dos DBCs certificados, localmente."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from observatorio_sus.estudos.camila import assistencia, territorio
from observatorio_sus.extract.envelope_datasus import UFS
from observatorio_sus.io.custodia import escritor_unico, sha256_arquivo, sincronizar_diretorio

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT/"scripts"))
from oferta_producao_camila import blocos

FIELDS = "ANO_CMPT MES_CMPT MUNIC_RES MUNIC_MOV DIAG_PRINC IDENT SEXO COD_IDADE IDADE DT_INTER".split()
COLS = "municipio_res regiao_res municipio_at regiao_at sexo_sih unidade_idade idade diagnostico ano_admissao aih".split()


def partition(job):
    """Conferir um DBC, agrupar as AIHs elegíveis e publicar um recibo local."""
    row, out = job
    src = Path(row["caminho"])
    name, comp = src.stem.upper(), row["competencia"]
    uf = name[2:4]
    pin = row["sha256_esperado"]
    dest = out/"RD"/comp
    dest.mkdir(parents=True,exist_ok=True)
    original = dest/(name+".csv")
    receipt = dest/(name+".json")
    if sha256_arquivo(src) != pin:
        raise ValueError(f"SHA-256 do DBC divergente: {name}")
    if receipt.is_file():
        rec = json.loads(receipt.read_text(encoding="utf8"))
        if (rec["pin"],rec["competencia"],rec["uf"],rec["saida_sha256"]) != (pin,comp,uf,sha256_arquivo(original)):
            raise ValueError(f"Recibo anterior inconsistente: {name}")
        return comp
    if original.is_file():
        raise ValueError(f"Saída sem recibo; preserve a evidência em outro destino: {name}")
    with src.open("rb") as stream:
        records, header, width = struct.unpack_from("<IHH",stream.read(32),4)
    if shutil.disk_usage(dest).free < header + records*width + src.stat().st_size:
        raise OSError(f"Espaço insuficiente para decodificar {name}")
    region = territorio.mapa()
    cube, qa = Counter(), Counter()
    with TemporaryDirectory(prefix=".rd-",dir=dest) as tmp:
        tmp = Path(tmp)
        shutil.copyfile(src,tmp/"original.dbc")
        if sha256_arquivo(tmp/"original.dbc")!=pin:
            raise ValueError(f"Cópia de trabalho DBC divergente: {name}")
        subprocess.run([sys.executable,"-c",
            "from pyreaddbc.readdbc import _dbc2dbf; _dbc2dbf('original.dbc','out.dbf')"],cwd=tmp,check=True)
        for batch, total in blocos(tmp/"out.dbf",FIELDS):
            active = batch["estado"] == b" "
            removed = batch["estado"] == b"*"
            if not (active | removed).all() or total != records:
                raise ValueError(f"Cabeçalho ou marcador DBF divergente: {name}")
            qa["ativos"] += int(active.sum())
            qa["excluidos"] += int(removed.sum())
            if not ((batch["ANO_CMPT"][active] == comp[:4].encode()) &
                    (batch["MES_CMPT"][active] == comp[4:].encode())).all():
                raise ValueError(f"Competência RD divergente: {name}")
            selected = active & (batch["IDENT"]==b"1") & np.char.startswith(np.char.strip(batch["DIAG_PRINC"]),b"I")
            if uf != "ES":
                selected &= np.char.startswith(batch["MUNIC_RES"],b"32")
            for r in batch[selected]:
                cid = assistencia.causa(r["DIAG_PRINC"].decode("latin1").strip())
                if not re.fullmatch(r"I[0-9]{2}[A-Z0-9]?",cid):
                    continue
                res, at = [r[k].decode("latin1").strip() for k in ("MUNIC_RES","MUNIC_MOV")]
                date = assistencia.iso(r["DT_INTER"].decode("latin1").strip())
                cube[res,assistencia.situacao(res,region),at,assistencia.situacao(at,region),
                     r["SEXO"].decode().strip(),r["COD_IDADE"].decode().strip(),r["IDADE"].decode().strip(),
                     cid,date.year if date else 0] += 1
        if qa["ativos"] + qa["excluidos"] != records:
            raise ValueError(f"Total de registros não conciliado: {name}")
        qa["cabecalho"] = records
        stage = tmp/"dados.csv"
        with stage.open("w",encoding="utf8",newline="") as stream:
            w = csv.writer(stream,lineterminator="\n")
            w.writerow(COLS)
            w.writerows((*key,count) for key,count in sorted(cube.items()))
        rec = dict(pin=pin,arquivo=name,competencia=comp,uf=uf,aih=cube.total(),qa=dict(qa),
                   saida_sha256=sha256_arquivo(stage))
        draft = tmp/"recibo.json"
        draft.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
        stage.rename(original)
        draft.rename(receipt)
        sincronizar_diretorio(dest)
    return comp


def executar(args):
    """Ler o inventário aprovado ou uma partição nominal de contraprova."""
    out = args.saida.resolve()
    if out.is_relative_to(ROOT) or args.workers < 1:
        raise ValueError("Use saída externa e um número positivo de processos")
    with args.inventario.open(encoding="utf-8-sig",newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r["sistema"]=="RD"]
    rows = [r for r in rows if not args.arquivo or r["arquivo"].upper()==args.arquivo.upper()]
    calendar = {f"{y}{m:02}" for y in range(2014,2025) for m in range(1,13)}
    keys = set()
    for r in rows:
        src = (args.inventario.resolve().parent / r["caminho"]).resolve()
        comp = r["competencia"]
        name = src.stem.upper()
        key = (comp,name[2:4])
        if (r["situacao"]!="íntegro" or not re.fullmatch("[0-9a-f]{64}",r["sha256_esperado"]) or
            src.name.upper()!=r["arquivo"].upper() or src.suffix.lower()!=".dbc" or
            name != "RD"+key[1]+comp[-4:] or comp not in calendar or key[1] not in UFS or
            src.is_relative_to(out) or key in keys):
            raise ValueError("Identidade inválida, repetida ou sem certificação no inventário RD")
        r["caminho"] = str(src)
        keys.add(key)
    expected = {(m,uf) for m in calendar for uf in UFS}
    if (args.arquivo and len(rows)!=1) or (not args.arquivo and keys!=expected):
        raise ValueError("Cobertura do recorte RD não conciliada")
    out.mkdir(parents=True,exist_ok=True)
    with escritor_unico(out), ProcessPoolExecutor(max_workers=args.workers) as pool:
        counts = Counter(pool.map(partition,((r,out) for r in rows),chunksize=2))
    print(json.dumps(dict(particoes=sum(counts.values()),competencias=len(counts),por_competencia=counts),ensure_ascii=False))


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inventario",required=True,type=Path)
    p.add_argument("--saida",required=True,type=Path)
    p.add_argument("--arquivo",help="Partição nominal para contraprova")
    p.add_argument("--workers",type=int,default=2)
    executar(p.parse_args())
