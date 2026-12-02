"""Confronta finalidade, rótulo operacional e períodos; preserva lista principal e separa códigos ambíguos."""
from comum import *
import itertools,re,unicodedata
VEN={'0406040052','0406040060','0406040079','0406040109','0406040117','0406040125'}
FLAG={'AC4':{'0406010617'},'AC5':{'0406020302'},'AC6':VEN}
def normal(s):return ' '.join(''.join(c for c in unicodedata.normalize('NFD',s.casefold()) if not unicodedata.combining(c)).split())
def audit():
    cat=read(PROD/'AC-BASE-01_catalogo_mensal.csv.gz');cases=[];dur=defaultdict(list)
    for r in cat:
        if r['presente']!='1':continue
        c=r['codigo'];ds=normal(r['finalidade']);m=r['competencia'];label='';imp=''
        if c=='0406010617':
            assert 'reversao' in ds and 'eletrodo' in ds
            label='AC4_IMPLANTE_COM_CONVERSAO';imp='A lista mantém o código. A interpretação clínica permanece aberta por decisão expressa.'
        elif c=='0406020302':
            if 'linfonodos' in ds:label='AC5_DISCORDANCIA_TITULO_FINALIDADE'
            elif 'traumatic' in ds:label='AC5_FINALIDADE_ABRANGE_TRAUMA'
            else:raise ValueError((m,ds))
            imp='O código permanece na lista. Atribuição exclusivamente não traumática não demonstrada.'
        elif 'AC6' in r['familias'] and 'veia' in ds:
            label='AC6_DESCRICAO_ADMITE_VIA_VENOSA';imp='O código permanece na lista. O território arterial individual não é identificável pelo código isolado.'
        elif c=='0406030014' and 'ambulatorial' in ds:
            label='AC1_AC2_AMBULATORIAL_TAMBEM_PREVISTO';imp='Contagem RD de AIHs principais. A ampliação de modalidade não autoriza somar PA.'
        elif c=='0406030162':
            label='AC1_TAVI_DOMINIO_DINAMICO';imp='Incluído em AC1 na vigência. Eventual análise temática adicional precisa explicitar a sobreposição.'
        elif c=='0406030154' or c=='0406020124':
            label='COMPLEXIDADE_'+r['complexidade'];imp='Preservar a família e representar separadamente a classificação administrativa.'
        if label:
            dur[c,label,imp].append(m)
            cases.append(dict(competencia=m,codigo=c,familias=r['familias'],titulo=r['descricao'],finalidade=r['finalidade'],classificacao_documental=label,impacto=imp,arquivo=r['fonte'],sha256=r['sha256_original']))
    assert {r['codigo'] for r in cases if r['classificacao_documental'].startswith('AC6_')}==VEN
    save(QA/'SIGTAP_semantica_por_competencia.csv.gz',cases)
    out=[]
    for (c,label,imp),months in sorted(dur.items()):
        for _,g in itertools.groupby(enumerate(sorted(months)),lambda i:MESES.index(i[1])-i[0]):
            seq=[m for _,m in g];out.append(dict(codigo=c,decisao=label,inicio=seq[0],fim=seq[-1],competencias=len(seq),consequencia=imp))
    save(QA/'SIGTAP_periodos_e_ressalvas.csv',out)
def effects():
    data=read(PROD/'AC_codigos_por_competencia.csv');monthly=read(QA/'RD_margens_mensais.csv')
    mm={(r['competencia'],r['familia']):r for r in monthly};out=[]
    for f,codes in FLAG.items():
        for m in MESES:
            item={'competencia':m,'familia':f,'codigos_separados':' '.join(sorted(codes))}
            for key in ['residentes_es','atendidas_es','aih_uniao','evasao_interestadual','atracao_interestadual']:
                ref=int(mm[m,f][key]); flagged=sum(int(r[key]) for r in data if r['competencia']==m and r['codigo'] in codes and r['status']=='VIGENTE_ELEGIVEL');assert 0<=flagged<=ref
                item[key+'_lista']=ref;item[key+'_codigos_sinalizados']=flagged;item[key+'_demais_codigos']=ref-flagged
            out.append(item)
    save(PROD/'AC_contribuicao_codigos_com_ressalva.csv',out)
if __name__=='__main__':
    if sys.argv[1]=='catalogo':audit()
    elif sys.argv[1]=='efeitos':effects()
    else:raise ValueError('catalogo ou efeitos')
