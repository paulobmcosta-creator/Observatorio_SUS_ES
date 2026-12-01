from comum import *
from validar_sigtap_originais import records
import gzip
out=[]
for r in read(QA/'inventario_sigtap.csv'):
    month=r['competencia']
    with zipfile.ZipFile(r['caminho']) as z: codes=sorted(c for c, in records(z,'tb_procedimento',['CO_PROCEDIMENTO'],month))
    out.append(dict(competencia=month,codigos=' '.join(codes),n=len(codes),sha256_entrada=r['sha256_entrada']))
save(QA/'SIGTAP_dominio_integral.csv.gz',out)
