"""Conferir chaves e integridade da edição editorial sem recalcular indicadores."""

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "docs/estudos/tcc_camila/v4.0"
REVISED = ROOT / "resultados_publicos/tcc_camila/revisao_editorial_v40"


def rows(name):
    with (DOCS / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify():
    nodes = rows("NOS.csv")
    relations = rows("RELACOES_PRODUTOS.csv")
    products = {item["id_produto"] for item in nodes}
    relationship_ids = {item["id_relacao"] for item in relations}
    if len(products) != len(nodes) or len(relationship_ids) != len(relations):
        raise ValueError("Identificador repetido")
    for item in relations:
        if item["id_produto_origem"] not in products or item["id_produto_destino"] not in products:
            raise ValueError(f"Relação sem produto: {item['id_relacao']}")
        for path in filter(None, item["arquivos_evidencia"].split(";")):
            if not (ROOT / path).is_file():
                raise FileNotFoundError(path)
    pages = (DOCS / "MAPA_RELACOES.html").read_text(encoding="utf-8")
    dataset = re.search(r'<script id="dataset" type="application/json">(.*?)</script>', pages)
    view = json.loads(dataset.group(1))
    if view["nodes"] != nodes or view["edges"] != relations:
        raise ValueError("Mapa e tabelas divergem")
    revisions = rows("MANIFESTO_TRANSFORMACOES.csv")
    for item in revisions:
        target = REVISED / item["arquivo_revisado"]
        if sha256(ROOT / item["arquivo_original"]) != item["sha256_original"]:
            raise ValueError(f"Original alterado: {item['arquivo_original']}")
        if sha256(target) != item["sha256_revisado"]:
            raise ValueError(f"Revisão divergente: {target.name}")
        if target.suffix == ".svg":
            ElementTree.parse(target)
    print(f"{len(products)} nós, {len(relations)} relações, {len(revisions)} revisões; mapa e manifestos íntegros.")
    print(dict(Counter(item["nivel_confirmacao"] for item in relations)))


if __name__ == "__main__":
    verify()
