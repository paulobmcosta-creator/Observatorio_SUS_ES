"""Parâmetros locais da entrega G3-A e funções de integridade."""
import csv, gzip, hashlib, io, json, os, sys, zipfile
from collections import Counter, defaultdict
from pathlib import Path
ROOT=Path(os.environ['G3_WORKDIR']).resolve()
CP=Path(__file__).resolve().parent/'checkpoint01'
QA=ROOT/'AC-QA'
REP=Path(__file__).resolve().parent
PROD=ROOT/'produtos'
PRIV=ROOT/'privado'
ET=ROOT/'etapas'
BASE=Path(os.getenv('G3_CUSTODIA',str(ROOT))).resolve()
DOWN=ROOT/'anexos'
RDINV=BASE/'mandato-v3.1-sih/entrega-final/arquivos.csv'
V43=BASE/'mandato-v4.3/CP02/MANIFESTO_FONTES_HISTORICAS_PRIVADO.csv'
SIGINV=BASE/'mandato-v3.4/ENTREGA_TCC_CAMILA_2014_2024_v3.4/08_REPRODUTIBILIDADE/proveniencia_sigtap/entradas.csv'
PDR=CP/'insumos/pdr_es_2024_derivado.csv'
MUNZIP=Path(os.getenv('G3_TAB_CNES',str(BASE/'TAB_CNES.zip'))).resolve()
sys.path.insert(0,str(CP))
from gerar_catalogo import MESES, FIXOS, FAMILIAS, memberships
UFMAP=dict(zip('11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53'.split(),'RO AC AM RR PA AP TO MA PI CE RN PB PE AL SE BA MG ES RJ SP PR SC RS MS MT GO DF'.split()))
UFS=sorted(UFMAP.values())
def sha(p):
    with Path(p).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):
    op=gzip.open if str(p).endswith('.gz') else open
    with op(p,'rt',encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def save(p,rows,cols=None):
    p=Path(p); p.parent.mkdir(exist_ok=True,parents=True); rows=iter(rows); first=next(rows,None)
    fields=list(cols or first.keys()); tmp=p.with_name(p.name+'.part')
    import contextlib
    with contextlib.ExitStack() as stack:
        bf=stack.enter_context(tmp.open('wb'))
        if p.suffix=='.gz': bf=stack.enter_context(gzip.GzipFile(filename='',fileobj=bf,mode='wb',mtime=0))
        f=stack.enter_context(io.TextIOWrapper(bf,encoding='utf-8',newline=''))
        w=csv.DictWriter(f,fields,lineterminator='\n');w.writeheader()
        if first is not None:w.writerow(first)
        w.writerows(rows)
    os.replace(tmp,p)
def js(p,v):
    p=Path(p);t=p.with_suffix(p.suffix+'.part');t.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8');os.replace(t,p)
def obj(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def iso_now():
    from datetime import datetime
    return datetime.now().astimezone().isoformat(timespec='seconds')
def package(name,paths):
    """Pacote local somente com itens explícitos, manifesto de conteúdo e hash externo."""
    dest=ROOT/'checkpoints'/name
    if dest.exists():raise FileExistsError(dest)
    manifest=[]; buf=io.StringIO(newline='');w=csv.writer(buf,lineterminator='\n');w.writerow(['arquivo','bytes','sha256'])
    temp=dest.with_suffix('.zip.part')
    with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for f in sorted(set(paths)):
            path=f.relative_to(ROOT).as_posix()
            assert path.split('/')[0] not in {'privado','etapas'} and f.is_file(),path
            w.writerow([path,f.stat().st_size,sha(f)]);z.write(f,path)
        z.writestr('MANIFESTO_SHA256.csv',buf.getvalue())
    with zipfile.ZipFile(temp) as z:
        assert z.testzip() is None
        rows=list(csv.DictReader(io.StringIO(z.read('MANIFESTO_SHA256.csv').decode())))
        assert len(rows)+1==len(z.namelist())
        for r in rows:
            with z.open(r['arquivo']) as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==r['sha256']
    os.replace(temp,dest);digest=sha(dest);dest.with_suffix('.zip.sha256').write_text(f'{digest}  {dest.name}\n',encoding='ascii');print(dest.name,digest,flush=True)
    return dest
