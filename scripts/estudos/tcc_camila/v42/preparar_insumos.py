"""Preparar entradas públicas do experimento estatístico v4.2."""

import argparse
import csv
import hashlib
import shutil
from pathlib import Path

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--saida",type=Path,required=True)
args=parser.parse_args()
V=Path(__file__).resolve().parents[4]
O=args.saida.resolve()
if O.is_relative_to(V):
    parser.error("use destino fora do checkout")
O.mkdir(parents=True,exist_ok=True)
S=O
P=V/"resultados_publicos/tcc_camila/arquivos_homologados"

def file(name):
    paths=list(P.rglob(name))
    if len(paths)!=1:
        raise ValueError(f"Produto de referência ambíguo ou ausente: {name}")
    return paths[0]

def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()

def tab(name,rows):
    with (O/Path(name).name).open("w",encoding="utf8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

def tx(name,text):
    (O/Path(name).name).write_text(text,encoding="utf8",newline="\n")

import pandas as pd
import numpy as np
for name in ('B01.csv','B02.csv','T24.csv.gz','T25.csv.gz','T28.csv.gz','T29.csv','T30.csv.gz','T31.csv'):
    p=file(name)
    print(name,p.relative_to(V).as_posix(),sha(p))
S.mkdir(exist_ok=True)
reg=['Central','Metropolitana','Norte','Sul']
def csvf(n,**a):return pd.read_csv(file(n),**a)
sim=csvf('B02.csv',dtype={'sexo_sim':str})
sih=csvf('T30.csv.gz')
t29=csvf('T29.csv');flow=csvf('T31.csv')
manifest_rows=[]
def read_base(n):
    f=file(n);manifest_rows.append(dict(fonte=f.relative_to(V).as_posix(),sha256=sha(f),tamanho=f.stat().st_size))
    return f
def csvout(n,d):
    d.to_csv(S/n,index=False,lineterminator='\n')
def normalize(data,sex,n,system):
    a=data.query("grupo=='G0'").rename(columns={sex:'sexo',n:'eventos'})
    a['sistema']=system
    return a[['sistema','ano','territorio','sexo','idade_inicio','eventos','habitantes']]
ds=pd.concat([normalize(sim,'sexo_sim','obitos','SIM'),normalize(sih,'sexo','aih','SIH')],ignore_index=True)
assert not ds.duplicated(['sistema','ano','territorio','sexo','idade_inicio']).any()
csvout('INSUMO_ESTRATOS.csv',ds)
b01=csvf('B01.csv',dtype={'sexo_sim':str})
explicit=csvf('T25.csv.gz',dtype={'sexo_sim':str})
assert {2010,2022}==set(b01.censo)==set(explicit.censo)
s1=t29.loc[t29.territorio.isin(['ES','Norte']),['ano','territorio','sim_direta_2022','sim_prematura_direta_2022','sih_direta_2022']]
series=s1.melt(id_vars=['ano','territorio'],var_name='indicador',value_name='valor')
csvout('INSUMO_SERIES.csv',series)
csvout('INSUMO_FLUXOS.csv',flow)
od=csvf('T28.csv.gz',dtype={'municipio_res':str,'municipio_at':str})
tab('analises_estatisticas_v4.2/ENTRADAS_MODELOS.csv',[dict(fonte=read_base(n).relative_to(V).as_posix(),sha256=sha(file(n)),tamanho=file(n).stat().st_size) for n in ('B01.csv','B02.csv','T24.csv.gz','T25.csv.gz','T28.csv.gz','T29.csv','T30.csv.gz','T31.csv')]+[dict(fonte='config/estudos/pesos_brasil_censos.csv',sha256=sha(V/'config/estudos/pesos_brasil_censos.csv'),tamanho=(V/'config/estudos/pesos_brasil_censos.csv').stat().st_size)])
csvout('INSUMO_DESTINOS.csv',od.groupby(['ano','regiao_res','uf_atendimento','regiao_at'],dropna=False,as_index=False).aih.sum())
shutil.copyfile(V/'config/estudos/pesos_brasil_censos.csv',S/'INSUMO_PESOS.csv')
dict_rows=[
 ('SIM','B02','óbito não fetal de residente; CID final I00–I99','habitantes de mesmo território/sexo/idade','ocorrência anual','quinquênios até 80+','Censo Brasil 2022; 2010 para sensibilidade'),
 ('SIH','T30','AIH principal de residente; diagnóstico principal I00–I99','habitantes do mesmo estrato','processamento anual','quinquênios até 80+','Censo Brasil 2022; 2010 para sensibilidade'),
 ('FLUXO','T28/T31','AIH principal; origem e atendimento','AIHs de residentes para evasão; atendimento para atração','processamento anual','todas','nenhuma'),
 ('PA','T22','quantidade aprovada no prestador; procedimentos elegíveis','população do território só para densidade','produção anual/janela homologada','não aplicável','nenhuma'),
 ('CNES','T23','estoques cadastrados e médias','população do território só para densidade','competência cadastral','não aplicável','nenhuma'),
 ('SIM-I50','B03','declarações por causa original/final/menção','definição do conceito e cobertura','ano de ocorrência','todas','confronto documental; nenhuma nova regressão'),
]
tab('analises_estatisticas_v4.2/DICIONARIO_VARIAVEIS_E_UNIDADES.csv',[dict(zip('sistema produto numerador denominador relogio idade padronizacao'.split(),r)) for r in dict_rows])
inventory=[]
def audit(name,frame,value,exp,territory,sex,gate):
    c=pd.to_numeric(frame[value],errors='coerce')
    p=pd.to_numeric(frame[exp],errors='coerce') if exp else pd.Series([],dtype=float)
    return dict(indicador=name,unidade=gate,n=len(frame),anos=frame.ano.nunique(),territorio=territory,sexo=sex,ausentes=int(c.isna().sum()),zeros=int(c.eq(0).sum()),menor_5=int(c.lt(5).sum()),minimo=c.min(),maximo=c.max(),exposicao_ausente=int(p.isna().sum()),exposicao_nao_positiva=int(p.le(0).sum()))
for syst in ('SIM','SIH'):
    y=ds.query("sistema==@syst and territorio in @reg and idade_inicio>=0 and sexo=='T'")
    inventory.append(audit(syst+'_G0',y,'eventos','habitantes','quatro regiões disjuntas','T','estrato região–ano–idade'))
    if syst=='SIM':
        yy=ds.query("sistema==@syst and territorio in @reg and idade_inicio>=0 and sexo in ['1','2']")
        inventory.append(audit('SIM_G0_sexo',yy,'eventos','habitantes','quatro regiões disjuntas','1/2','estrato região–ano–idade–sexo'))
for (territ,ind),x in series.groupby(['territorio','indicador']):
    inventory.append(audit(ind,x,'valor',None,territ,'T','uma série anual por território'))
inventory.append(audit('fluxos',flow[flow.territorio.isin(reg)],'aih_residentes',None,'quatro regiões','T','séries regionais, dependência conjunta'))
tab('analises_estatisticas_v4.2/INVENTARIO_UNIDADES.csv',inventory)
plan=[]
def add(id,system,method,level,question,reason,n,category='comparação'):
    plan.append(dict(id_analise=id,indicador=system,metodo=method,viabilidade=level,pergunta=question,justificativa=reason,n=n,papel_planejado=category))
for system in ('SIM','SIH'):
    n=next(r['n'] for r in inventory if r['indicador']==system+'_G0')
    for m in ('Poisson','Quasi-Poisson','Binomial negativa'):
        add(system+'-'+m,system+' G0',m,'VIÁVEL COM RESSALVAS','Descrever coeficiente anual comum ajustado por idade e região','Offset positivo; quatro regiões disjuntas; células dependentes, inferência nominal condicional. Quasi/NB somente se Pearson GLM >1,2 e ajuste estável.',n)
for idx in ('SIM-DSR','SIH-DSR'):
    add(idx,idx.split('-')[0]+' G0','Direta e IC Fay–Feuer; diferença e razão','VIÁVEL COM RESSALVAS','Norte versus demais regiões conhecidas em 2014 e 2024','Padrões 2022/2010 e taxas de 17 estratos; intervalos condicionais Poisson; IC conjunto conservador por Bonferroni para contrastes disjuntos.',34,'principal candidato')
add('SIM-KIT','SIM G0','Kitagawa','VIÁVEL','Separar composição etária de taxas específicas em ES e Norte 2014/2024 e Norte/demais 2024','Análise determinística com idade conhecida; explicitar diferença para a bruta que inclui idade ignorada.',34,'complementar')
add('SIH-FL','SIH fluxos','Retenção, evasão, atração, HHI, dependência de destino','VIÁVEL','Explicitar circulação regional e interestadual','Denominadores descritivos distintos; sem inferência sobre pessoas.',44,'principal candidato')
add('SIH-BIN','SIH fluxos','Binomial / beta-binomial','INVIÁVEL','Precisão individual dos fluxos','Episódios repetidos sem identificação de pessoa; quatro séries dependentes e somente 11 anos. Não usar IC binomial individual.',44)
for m in ('Linear','Theil–Sen','Mann–Kendall','Prais–Winsten','Segmentada exploratória'):
    add('TEMPO-'+m,'SIM/SIH G0; SIM prematura',m,'EXPLORATÓRIO','Comparar tendência anual em seis séries previamente especificadas','11 anos consecutivos por série; pandemia como sensibilidade; inclinações, diagnósticos e estabilidade. Segmentada com 0–1 nó, mínimo quatro pontos por lado, penalização da busca, sem equivalência ao NCI.',11)
add('TEMPO-NCI','SIM/SIH','Joinpoint NCI confirmatório','INVIÁVEL','Estimar quebras com IC confirmatório','11 pontos, seleção de localização e baixa robustez frente a anos influentes. A análise segmentada exploratória avalia apenas estabilidade.',11)
for system,note in [('SIA/PA','Procedimentos repetidos e mudança de movimento; morador não é população sob risco para quantidade do prestador.'),('CNES','Média e estoque administrativo; não há evento individual sob risco.'),('SIM/I50','Mudança de classificação em 2022–24 impede modelo secular homogêneo.')]:
    add(system+'-taxa',system,'Regras de tendência e GLM como análise principal','INVIÁVEL','Explicar mudança ao longo do período',note,11)
tab('analises_estatisticas_v4.2/VIABILIDADE_ESTATISTICA.csv',plan)
tx('analises_estatisticas_v4.2/PLANO_ANALISES_E_HIPOTESES.md',f"""# Plano fixado antes dos ajustes

São {len(plan)} linhas de decisão, incluindo os métodos excluídos. As seis séries temporais são ES e Norte para SIM G0 total, SIM G0 prematura e SIH G0 direto Censo 2022. As taxas contrastam Norte e as três demais regiões conhecidas em conjunto. A decomposição usa a composição observada, não os pesos padrão. As contagens principais usam quatro regiões mutuamente disjuntas. O SIM por sexo é uma verificação adicional se os denominadores estiverem completos.

As famílias são contagens (SIM e SIH), taxas territoriais (SIM e SIH por ano/padrão) e tendência (seis séries). O objetivo é estimar e diagnosticar, sem seleção por significância. O p de Kendall, quando rastreável sob independência, será nominal e acompanhado de Holm para as seis séries selecionadas. Os IC dos demais estimadores declaram o modelo de variância e são exploratórios. Exclusão conjunta de 2020–2021 e omissão de um ano serão sensibilidades, sem interpretação de intervenção causal. Não serão usados ARIMA, SARIMA ou séries interrompidas.

Dados de partida: agregados homologados e seus SHA-256 em ENTRADAS_MODELOS.csv. A reconstrução desde originais tem recibo próprio; o resultado estatístico segue identificado como exploração não homologada.

Referências: [Fay e Feuer, 1997](https://wonder.cdc.gov/controller/pdf/FayFeuerConfidenceIntervals.pdf) e [Programa Joinpoint do NCI](https://surveillance.cancer.gov/joinpoint/).
""")
print(len(plan),len(ds), inventory[:3])
