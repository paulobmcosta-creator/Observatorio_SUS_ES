"""Confrontar conteúdo tabular, raster, vetorial e geográfico da edição histórica."""

from collections import Counter
import csv
from decimal import Decimal
import gzip
import json
import math
from pathlib import Path
import re
from xml.etree import ElementTree as ET

import duckdb
import numpy as np
from PIL import Image
import pyarrow.parquet as parquet
from shapely.geometry import shape

from reproduzir_estudo import sha

NUMERIC = re.compile(r"[+-]?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?\Z")
EXACT_CODES = {"competencia","mes","producao","movimento","cnes","codigo","cid","tp_leito",
               "codleito","municipio","municipio_res","municipio_at","regiao","chave","sexo",
               "sexo_sim","padrao","padrao_anterior","padrao_atual","instrumento","cbo"}


def rows(path):
    """Ler CSV em UTF-8 com tratamento explícito da compactação."""
    method = gzip.open if path.suffix == ".gz" else open
    with method(path, "rt", newline="", encoding="utf-8-sig") as stream:
        for row in csv.reader(stream):
            yield tuple(row)


def numeric_token(t, column):
    """Normalizar representação decimal de medições, preservando códigos literais."""
    c = column.casefold()
    if any(c == k or c.startswith(k+"_") for k in EXACT_CODES) or not NUMERIC.fullmatch(t):
        return t
    d = Decimal(t)
    if d == d.to_integral():
        return str(int(d))
    return format(d, ".12g")


def compare_tabular(ref, new):
    """Verificar esquema nominal e a multiplicidade de todas as linhas."""
    a, b = rows(ref), rows(new)
    left_header,right_header = next(a),next(b)
    if set(left_header)!=set(right_header) or len(set(left_header))!=len(left_header):
        return False, f"colunas diferentes ({left_header}; {right_header})"
    permutation = [right_header.index(c) for c in left_header]
    count=Counter(a)
    left=count.total()
    for r in b:
        count[tuple(r[i] for i in permutation)]-=1
    different=sum(abs(n) for n in count.values())
    if not different:
        return True, f"{left} linhas com mesmos valores literais e multiplicidades"
    ncount=Counter()
    for row, amount in count.items():
        if amount:
            key=tuple(numeric_token(t,c) for t,c in zip(row,left_header))
            ncount[key]+=amount
    remaining=sum(abs(n) for n in ncount.values())
    if remaining and remaining <= 4000:
        def same(a, b):
            for x,y,c in zip(a,b,left_header):
                if x==y:
                    continue
                if c.casefold() in EXACT_CODES or not NUMERIC.fullmatch(x) or not NUMERIC.fullmatch(y):
                    return False
                dx,dy=Decimal(x),Decimal(y)
                if dx==dx.to_integral() and dy==dy.to_integral():
                    return False
                if not math.isclose(float(dx),float(dy),rel_tol=1e-11,abs_tol=1e-9):
                    return False
            return True
        positives=[r for r,n in ncount.items() for _ in range(n) if n>0]
        negatives=[r for r,n in ncount.items() for _ in range(-n) if n<0]
        pairs=0
        for x in positives:
            for j,y in enumerate(negatives):
                if same(x,y):
                    negatives.pop(j)
                    pairs+=1
                    break
        remaining-=2*pairs
    return not remaining, f"{left} linhas; {different} em diferença literal; {remaining} após conferência de precisão decimal"


def compare_parquet(ref, new):
    """Confrontar esquema Arrow, duplicidades, ausências e valores por EXCEPT ALL."""
    a,b = parquet.ParquetFile(ref),parquet.ParquetFile(new)
    if not a.schema_arrow.equals(b.schema_arrow, check_metadata=True):
        return False,"esquema ou metadados Arrow diferentes"
    with duckdb.connect() as con:
        con.execute("SET threads=2; SET memory_limit='1GB'")
        con.from_parquet(str(ref)).create_view("original")
        con.from_parquet(str(new)).create_view("regenerado")
        d=con.execute("""SELECT
            (SELECT count(*) FROM (FROM original EXCEPT ALL FROM regenerado))+
            (SELECT count(*) FROM (FROM regenerado EXCEPT ALL FROM original))""").fetchone()[0]
    return d==0, f"esquema e metadados Arrow; {a.metadata.num_rows} linhas; diferença multiconjunto {d}"


def compare_png(ref, new):
    """Comparar dimensões e pixels de imagens decodificadas em RGB."""
    with Image.open(ref) as a, Image.open(new) as b:
        if a.size != b.size:
            return False, f"resoluções {a.size} e {b.size}"
        x,y = [np.asarray(im.convert("RGB"),dtype=np.int16) for im in (a,b)]
    diff = x-y
    fraction = float(np.any(diff != 0,axis=2).mean())
    rms=float(np.sqrt(np.mean((diff.astype(np.float32))**2)))
    return fraction==0,f"dimensões {x.shape[1]}×{x.shape[0]}; fração de pixels diferentes {fraction:.7f}; RMS {rms:.5f}"


def svg_tree(path):
    """Normalizar apenas a data do metadado e os identificadores internos do SVG."""
    root=ET.parse(path).getroot()
    mapping={node.attrib["id"]:f"elemento-{i}" for i,node in enumerate(root.iter()) if "id" in node.attrib}
    pat=re.compile(r"#([a-zA-Z0-9_.:-]+)")
    parsed=[]
    for n in root.iter():
        tag=n.tag.rsplit("}",1)[-1]
        if tag=="date":
            continue
        attrs={}
        for k,v in n.attrib.items():
            if k=="id":
                v=mapping[v]
            if k.endswith("}href") or "url(#" in v:
                v=pat.sub(lambda m:"#"+mapping.get(m[1],m[1]),v)
            attrs[k]=v
        parsed.append((tag,sorted(attrs.items()),(n.text or "").strip()))
    return parsed


def compare_geo(ref, new):
    """Verificar domínio, CRS, atributos, validade e igualdade topológica."""
    a,b = [json.loads(p.read_text(encoding="utf-8-sig")) for p in (ref,new)]
    def features(d):
        rows_by_key={}
        for f in d["features"]:
            key=f["properties"]["regiao"]
            assert key not in rows_by_key
            rows_by_key[key]=(f["properties"],shape(f["geometry"]))
        return rows_by_key
    left,right=features(a),features(b)
    if a.get("crs")!=b.get("crs") or left.keys()!=right.keys():
        return False,"CRS ou domínios geográficos diferentes"
    for key,(p,g) in left.items():
        q,h=right[key]
        if p!=q or not h.is_valid or not g.equals(h):
            return False,f"atributo ou geometria divergente em {key}"
    return True,f"{len(left)} regiões; CRS, atributos e geometrias válidas e topologicamente iguais"


def compare(ref, new):
    """Retornar a classe de comparação e evidência independente da integridade do original."""
    identical=sha(ref)==sha(new)
    if identical:
        return "BIT A BIT","SHA-256 idêntico após geração executada"
    suffix=ref.suffix
    comparators={".csv":compare_tabular,".gz":compare_tabular,".parquet":compare_parquet,
                 ".png":compare_png,".geojson":compare_geo}
    if suffix == ".svg":
        a,b = svg_tree(ref),svg_tree(new)
        if a==b:
            return "EQUIVALENTE","árvore SVG igual após normalizar apenas data e identificadores internos"
        ta=[x[2] for x in a if x[0]=="text"]
        tb=[x[2] for x in b if x[0]=="text"]
        return "DIVERGENTE",f"geometria ou atributos SVG diferentes; textos em ordem iguais={ta==tb}; nós {len(a)}/{len(b)}"
    equivalent, detail = comparators[suffix](ref,new)
    return ("EQUIVALENTE" if equivalent else "DIVERGENTE"),detail
