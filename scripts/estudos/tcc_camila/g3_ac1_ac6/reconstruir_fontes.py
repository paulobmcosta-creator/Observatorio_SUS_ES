"""Reconstrução G3 a partir de arquivos oficiais e de um manifesto fixado."""
import argparse
import csv
import ftplib
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
DEFAULT = REPO / 'resultados_publicos/tcc_camila/complementacao_hospitalar_G3/reproducao_rc1/G31_MANIFESTO_FONTES.csv'
HOSTS = {'ftp.datasus.gov.br', 'ftp2.datasus.gov.br'}
AUX_EQUIVALENTE = dict(
    bytes=128279014,
    sha256='41dc14876c30af3fddae1d8d6ba896c0e0a61a3b9d6e70300b97953d663fd6e1',
)
MUNICIPIOS_SHA256 = 'ce4255a011acf3e1ac899bc06c3b3f543f9bd7675974aeb228b655ca7ef4ccbb'
FILES = re.compile(r'(RD[A-Z]{2}[0-9]{4}\.dbc|TabelaUnificada_[0-9]{6}_v[0-9]+\.zip|TAB_CNES\.zip)', re.I)

def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def save(path, rows):
    with path.open('w', encoding='utf8', newline='') as f:
        writer = csv.DictWriter(f, rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def source(row, cache, lookup, download):
    name, size, expected = row['arquivo'], int(row['bytes']), row['sha256']
    url = urlsplit(row['url'])
    if not (FILES.fullmatch(name) and re.fullmatch(r'[0-9a-f]{64}',expected) and
            url.hostname in HOSTS and url.scheme in {'ftp','https'} and
            url.path.rsplit('/',1)[1]==name and url.username is None and url.password is None):
        raise ValueError('Fonte fora do contrato: '+name)
    path = lookup.get(name, cache / name)
    if not path.is_file():
        if not download:
            raise FileNotFoundError(f'{name}: ausente no cache certificado')
        fd, part = tempfile.mkstemp(prefix=name+'.',suffix='.part',dir=cache)
        part=Path(part)
        try:
            with os.fdopen(fd,'wb') as f:
                def block(data):
                    if f.tell()+len(data)>size:
                        raise ValueError(f'{name}: edição maior que a fixada')
                    f.write(data)
                if url.scheme=='ftp':
                    with ftplib.FTP(url.hostname,timeout=90) as ftp:
                        ftp.login()
                        ftp.voidcmd('TYPE I')
                        if ftp.size(url.path)!=size:
                            raise ValueError(f'{name}: tamanho remoto diferente da edição fixada')
                        ftp.retrbinary('RETR '+url.path,block,blocksize=2**20)
                else:
                    with urlopen(row['url'],timeout=90) as remote:
                        transport=urlsplit(remote.geturl())
                        if transport.hostname not in HOSTS or transport.scheme!='https':
                            raise ValueError(f'{name}: redirecionamento fora da fonte oficial')
                        for chunk in iter(lambda:remote.read(2**20),b''):
                            block(chunk)
                if f.tell()!=size:
                    raise ValueError(f'{name}: tamanho da edição remota divergente')
            if digest(part)!=expected:
                observed=digest(part)
                divergence=cache/(name+'.edicao-'+observed+'.divergente')
                if not divergence.exists():part.replace(divergence)
                raise ValueError(f'{name}: edição divergente, SHA-256 {observed}')
            os.replace(part,path)
        finally:
            part.unlink(missing_ok=True)
    if path.stat().st_size!=size or digest(path)!=expected:
        raise ValueError(f'{name}: cache não corresponde ao SHA-256 histórico')
    return path.resolve()

def resolve(row, cache, lookup, download, equivalent):
    name=row['arquivo']
    if row['sistema']!='TAB_CNES' or not equivalent or lookup.get(name,cache/name).is_file():
        return row,source(row,cache,lookup,download)
    alternative=cache/'tab_cnes_equivalente'
    alternative.mkdir(exist_ok=True)
    edited=dict(row,**AUX_EQUIVALENTE)
    path=source(edited,alternative,{},download)
    with zipfile.ZipFile(path) as z:
        if hashlib.sha256(z.read('CNV/BR_municip.cnv')).hexdigest()!=MUNICIPIOS_SHA256:
            raise ValueError('Auxiliar territorial: bytes do membro municipal divergentes')
    provenance=dict(edited,sha256_historico=row['sha256'],membro_sha256=MUNICIPIOS_SHA256)
    return provenance,path

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workspace',type=Path)
    parser.add_argument('--manifesto',type=Path,default=DEFAULT)
    parser.add_argument('--cache',type=Path,required=True)
    parser.add_argument('--mapa-cache',type=Path,help='CSV privado opcional com arquivo,caminho')
    parser.add_argument('--baixar-faltantes',action='store_true')
    parser.add_argument('--tab-cnes-equivalente',action='store_true',help='Usa edição alternativa pinada se o auxiliar histórico falta e o membro municipal coincide')
    parser.add_argument('--workers',type=int,default=3)
    parser.add_argument('--fase',choices=['preparar','piloto','integral','validar','todas'],default='todas')
    parser.add_argument('--ano',type=int,choices=range(2014,2025),help='Lote anual da etapa integral')
    args=parser.parse_args()
    root=args.workspace.resolve()
    if root==REPO or REPO in root.parents:
        parser.error('Use uma pasta de trabalho privada fora do checkout')
    for n in ['AC-QA','produtos','privado','checkpoints']:(root/n).mkdir(parents=True,exist_ok=True)
    qa=root/'AC-QA'
    env=dict(os.environ,G3_WORKDIR=str(root),PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
    def call(script,*params):
        print(script,*params,flush=True)
        subprocess.run([sys.executable,'-B','-u',str(HERE/'metodo'/script),*params],check=True,env=env,cwd=root)
    if args.fase in ('preparar','todas'):
        rows=read(args.manifesto);lookup={}
        if args.mapa_cache:
            for row in read(args.mapa_cache):
                if row['arquivo'] in lookup:raise ValueError('Chave duplicada no mapa-cache')
                lookup[row['arquivo']]=Path(row['caminho'])
        assert len(rows)==3697 and len({r['arquivo'].casefold() for r in rows})==3697
        assert sum(r['sistema']=='RD' for r in rows)==3564 and sum(r['sistema']=='SIGTAP' for r in rows)==132
        args.cache.mkdir(exist_ok=True,parents=True)
        with ThreadPoolExecutor(args.workers) as pool:
            paths=list(pool.map(lambda r:resolve(r,args.cache,lookup,args.baixar_faltantes,args.tab_cnes_equivalente),rows))
        rd=[];sig=[]
        for r,p in paths:
            if r['sistema']=='RD':
                rd.append(dict(**{k:r[k] for k in ('uf','competencia','sha256','registros','ativos','excluidos')},caminho_dbc=str(p),sha256_observado=r['sha256'],registros_dbf=r['registros']))
            elif r['sistema']=='SIGTAP':
                sig.append(dict(competencia=r['competencia'],caminho=str(p),sha256_entrada=r['sha256']))
            else:
                # Staging privado só para o auxiliar de territorialização e seu recibo.
                target=root/'auxiliar'
                target.mkdir(exist_ok=True)
                import shutil
                aux=target/p.name
                if not aux.exists():shutil.copyfile(p,aux)
                if digest(aux)!=r['sha256']:raise ValueError('Auxiliar em staging divergente')
                env['G3_TAB_CNES']=str(aux)
                (target/'proveniencia.json').write_text(json.dumps({p.name:{k:r[k] for k in ('sha256','bytes','url','sha256_historico','membro_sha256') if k in r}}),encoding='utf8')
        save(qa/'inventario_rd.csv',rd)
        save(qa/'inventario_sigtap.csv',sig)
        for script in ['territorio.py','sigtap.py','dominio_sigtap.py']:
            call(script)
        print('Cache oficial verificado: 3.697 fontes.',flush=True)
    if args.fase in ('piloto','todas'):
        call('rd_g3.py','piloto','--workers',str(args.workers))
        call('piloto.py')
    if args.fase in ('integral','todas'):
        selected=['--ano',str(args.ano)] if args.ano else []
        call('rd_g3.py','nacional','--workers',str(args.workers),*selected)
    if args.fase in ('validar','todas'):
        call('consolidar.py')
        call('contraprova_nacional.py')

if __name__=='__main__':
    main()