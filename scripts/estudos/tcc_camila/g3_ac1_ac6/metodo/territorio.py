from comum import *
import re
prov=obj(MUNZIP.parent/'proveniencia.json')[MUNZIP.name]
assert sha(MUNZIP)==prov['sha256']
with zipfile.ZipFile(MUNZIP) as z: raw=z.read('CNV/BR_municip.cnv')
municipal={};residual={}
for line in raw.decode('latin1').splitlines()[1:]:
    m=re.match(r"^\s*\d+\s+(\d{6})\s+(.+?)\s{2,}(.+)$",line)
    if m and m[1][:2] in UFMAP:
        assert m[1] not in municipal
        municipal[m[1]]=m[2].strip()
    else:
        i=re.search(r'MUNIC[IÍ]PIO IGNORADO - ([A-Z]{2})\s+([\d,]+)',line,re.I)
        if i:
            for code in i[2].split(','):residual[code]=i[1] if residual.get(code,i[1])==i[1] else 'INDETERMINADA'
assert municipal.pop('510183') and len(municipal)==5570
pdr={r['municipio_cnes']:r['regiao'] for r in read(PDR)}
assert len(municipal)>5500 and set(pdr)=={k for k in municipal if k[:2]=='32'} and Counter(pdr.values())==dict(Norte=14,Central=15,Metropolitana=23,Sul=26)
save(QA/'dominio_municipal.csv',({'codigo':k,'nome':v,'uf':UFMAP[k[:2]],'regiao_es':pdr.get(k,'')} for k,v in sorted(municipal.items())))
save(QA/'residuais_oficiais.csv',({'codigo':k,'uf':v} for k,v in sorted(residual.items())))
js(QA/'territorio.json',dict(fonte=prov,fonte_vigencia_510183='https://www.ibge.gov.br/cidades-e-estados/mt/boa-esperanca-do-norte.html',inicio_vigencia_510183='2025-01-01',cnv='CNV/BR_municip.cnv',hash_cnv=hashlib.sha256(raw).hexdigest(),municipios=len(municipal),es=len(pdr),residuais_explicitos=residual,regra='Chave municipal exata. Códigos expressos como município ignorado da UF preservam a UF conhecida. Outros códigos fora do domínio têm origem ignorada; destino mantém UF do arquivo e região residual na divergência. A faixa de conversão genérica do DF não concede validade municipal.'))
