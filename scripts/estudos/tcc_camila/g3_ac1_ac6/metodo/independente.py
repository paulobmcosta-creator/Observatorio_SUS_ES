"""Contraprova escalar independente: decodificação DBF por offset sem NumPy e reconstrução dos dois universos."""
from comum import *
from functools import lru_cache
import datetime,re,struct
@lru_cache(maxsize=1)
def refs():
    municipalities={r['codigo']:(r['uf'],r['regiao_es']) for r in read(QA/'dominio_municipal.csv')}
    residual={r['codigo']:r['uf'] for r in read(QA/'residuais_oficiais.csv')}
    ages=defaultdict(dict); national={r['competencia']:set(r['codigos'].split()) for r in read(QA/'SIGTAP_dominio_integral.csv.gz')}
    for row in read(PROD/'AC-BASE-01_catalogo_mensal.csv.gz'):
        elig=row['presente']=='1' and '02' in row['modalidade'].split() and '03' in row['registro'].split()
        fam=[]
        if row['codigo'][:6]=='040603':fam.append('AC1')
        for f in FIXOS:
            if row['codigo'] in FIXOS[f]:fam.append(f)
        assert '|'.join(fam)==row['familias']
        ages[row['competencia']][row['codigo']]=tuple(fam) if elig else ()
    return municipalities,residual,ages,national
def check(dbf,month,uf,primary,exc_primary,original_ledger,original_qa):
    mun,residue,series,allcodes=refs();candidates=series[month];eligible={k.encode():v for k,v in candidates.items() if v}
    # This reader walks actual records in header order. The conversion library is shared.
    raw=dbf.read_bytes();n=struct.unpack('<I',raw[4:8])[0];h=int.from_bytes(raw[8:10],'little');w=int.from_bytes(raw[10:12],'little');col={};pos=1
    for k in range(32,h-1,32):
        nm=raw[k:k+11].split(b'\0')[0].decode();length=raw[k+16];col[nm]=(pos,pos+length);pos+=length
    assert pos==w;sl={k:slice(v[0],v[1]) for k,v in col.items()};req='PROC_SOLIC' if 'PROC_SOLIC' in sl else 'PROC_SOL'
    cells=Counter();exc=Counter();qa=Counter();led=Counter();byfam=Counter();bycod=Counter();od=Counter();seen=set()
    for start in range(h,h+n*w,w):
        row=raw[start:start+w];qa['registros']+=1
        if row[0:1]==b'*':qa['excluidos']+=1;continue
        assert row[0:1]==b' ' and row[sl['ANO_CMPT']]+row[sl['MES_CMPT']]==month.encode();qa['ativos']+=1
        if row[sl['IDENT']].strip()!=b'1':continue
        qa['ident1']+=1;c=row[sl['PROC_REA']];res=row[sl['MUNIC_RES']].decode('latin1').strip()
        ur,rr=mun.get(res,(residue.get(res,'INDETERMINADA'),''))
        if not rr:rr='ES_SEM_REGIAO' if ur=='ES' else 'UF_'+ur if ur!='INDETERMINADA' else 'INDETERMINADA'
        scope=ur=='ES' or uf=='ES'
        if scope:qa['ident1_universo_geografico']+=1
        if c not in eligible:
            if not scope:continue
            if row[sl[req]] in eligible:qa['solicitado_elegivel_realizado_nao_elegivel_universo']+=1
            cc=c.decode('latin1').strip()
            if cc=='0406010684':reason='TEMPORARIO_FORA_DA_LISTA'
            elif cc in candidates or cc.startswith('040603'):reason='CANDIDATO_INELEGIVEL'
            elif cc not in allcodes[month]:reason='OUTRO_FORA_TABELA'
            else:continue
            dt=row[sl['DT_INTER']].decode('latin1').strip()
            try:ad=datetime.datetime.strptime(dt,'%Y%m%d').strftime('%Y%m') if len(dt)==8 else ''
            except ValueError:ad=''
            hist='SIM' if ad in allcodes and cc in allcodes[ad] else 'NAO' if ad in allcodes else 'SEM_EDICAO_ADMISSAO'
            exc[cc,reason,ad or 'IGNORADO',hist,'UNIAO_ES']+=1;continue
        qa['selecionados_brasil']+=1
        cc=c.decode();cn,at,num,adm,dt=(row[sl[k]].decode('latin1').strip() for k in ['CNES','MUNIC_MOV','N_AIH','DT_INTER','DT_SAIDA'])
        led[num,cc,cn,res,at,adm,dt,int(scope)]+=1
        if not scope:continue
        qa['aih_uniao']+=1
        if len(num)==13 and num.isdigit() and int(num)>0:
            if num in seen:qa['numero_repetido_intra_uniao']+=1
            seen.add(num)
        else:qa['numero_invalido']+=1
        dst=mun[at][1] if uf=='ES' and at in mun and mun[at][0]=='ES' else 'ES_SEM_REGIAO' if uf=='ES' else 'UF_'+uf
        dd=row[sl['DIAG_PRINC']].decode('latin1').strip();valid=re.fullmatch('[A-Z][0-9][0-9]([A-Z0-9])?',dd)
        status='CID_INDETERMINADO' if not valid else 'I00-I99' if dd[0]=='I' else 'OUTRO_CID'
        qa['cid_fora_ou_ignorado']+=int(status!='I00-I99');qa['solicitado_distinto_uniao']+=int(row[sl[req]]!=c)
        try:year=str(datetime.datetime.strptime(adm,'%Y%m%d').year) if len(adm)==8 else 'IGNORADO'
        except ValueError:year='IGNORADO'
        cells[cc,cn,res,at,ur,rr,dst,year,status]+=1;bycod[cc]+=1
        for fam in eligible[c]:
            byfam[fam]+=1;od[fam,rr,dst]+=1
    assert cells==primary and exc==exc_primary and led==Counter(tuple(r.values()) for r in original_ledger),(month,uf,'células/exclusões/vínculos')
    fields='registros ativos excluidos ident1 selecionados_brasil ident1_universo_geografico solicitado_elegivel_realizado_nao_elegivel_universo aih_uniao numero_repetido_intra_uniao numero_invalido cid_fora_ou_ignorado solicitado_distinto_uniao'.split()
    for key in fields:assert qa[key]==original_qa[key],(month,uf,key,qa[key],original_qa[key])
    return dict(leitor='escalar struct e bytes; seleção independente pelos atributos SIGTAP; descompressor compartilhado',controles={k:qa[k] for k in fields},por_familia=dict(byfam),por_codigo=dict(bycod),margens_od={'|'.join(k):v for k,v in od.items()},celulas_identicas=len(cells),exclusoes_identicas=sum(exc.values()),vinculos_nacionais_comparados=sum(led.values()))
