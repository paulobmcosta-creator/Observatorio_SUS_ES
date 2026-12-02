"""Projeção incremental privada dos RD certificados. Preserva cada partição e registra seleção e antirrepetição."""
from comum import *
import argparse, datetime, re, shutil, struct, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from pyreaddbc.readdbc import _dbc2dbf
from processar_rd import read_dbf
FIELDS='CNES MUNIC_MOV MUNIC_RES DIAG_PRINC DT_INTER DT_SAIDA IDENT ANO_CMPT MES_CMPT PROC_REA N_AIH'.split()
CELL='codigo cnes municipio_res municipio_at uf_res regiao_res regiao_at ano_admissao cid'.split()
EXC='codigo motivo mes_admissao vigente_na_admissao escopo'.split()
LED='numero codigo cnes res at admissao alta uniao'.split()
PILOT={'201401','202004','202412'}
REGS={'Norte','Central','Metropolitana','Sul'}
def init():
    global rule,all_codes,municipal,residue,known_es,identity
    rule=defaultdict(dict)
    for r in read(PROD/'AC-BASE-01_catalogo_mensal.csv.gz'):rule[r['competencia']][r['codigo']]=r
    all_codes={r['competencia']:set(r['codigos'].split()) for r in read(QA/'SIGTAP_dominio_integral.csv.gz')}
    municipal={r['codigo']:(r['uf'],r['regiao_es']) for r in read(QA/'dominio_municipal.csv')}
    residue={r['codigo']:r['uf'] for r in read(QA/'residuais_oficiais.csv')}
    known_es=np.array([k.encode() for k in set(municipal)|set(residue) if origin(k)[0]=='ES'],dtype='S6')
    identity=obj(QA/'identidade.json')
def origin(k):
    if k in municipal:
        u,r=municipal[k];return u,r or 'UF_'+u
    u=residue.get(k,'INDETERMINADA')
    return u,'ES_SEM_REGIAO' if u=='ES' else 'INDETERMINADA' if u=='INDETERMINADA' else 'UF_'+u
def destination(k,u):
    if k in municipal and municipal[k][0]==u:return municipal[k][1] if u=='ES' else 'UF_'+u
    return 'ES_SEM_REGIAO' if u=='ES' else 'UF_'+u
def date_valid(s):
    try:
        if len(s)==8 and s.isdigit():datetime.date(int(s[:4]),int(s[4:6]),int(s[6:]));return s
    except ValueError:pass
    return ''
def category(s):
    return 'I00-I99' if re.fullmatch(r'I[0-9]{2}[0-9A-Z]?',s) else 'OUTRO_CID' if re.fullmatch(r'[A-Z]\d{2}[0-9A-Z]?',s) else 'CID_INDETERMINADO'
def schema(path):
    b=Path(path).open('rb')
    with b:
        head=b.read(32);n,h,w=struct.unpack_from('<IHH',head,4);s={}
        while True:
            k=b.read(1)
            if k==b'\r':break
            assert k and b.tell()<h
            raw=k+b.read(31);name=raw[:11].split(b'\0')[0].decode();assert name not in s;s[name]=(chr(raw[11]),raw[16])
        assert Path(path).stat().st_size in (h+n*w,h+n*w+1) and sum(v[1] for v in s.values())+1==w
    return n,h,w,s
def lines(fields,c):
    return (dict(zip([*fields,'aih'],[*k,v])) for k,v in sorted(c.items()))
def scan(dbf,month,uf,stage):
    n,h,width,sch=schema(dbf);sol=next(k for k in ('PROC_SOLIC','PROC_SOL') if k in sch)
    assert all(sch[k][0]=='C' for k in [*FIELDS,sol]); assert all(sch[k][1]==v for k,v in {'IDENT':1,'MUNIC_RES':6,'MUNIC_MOV':6,'PROC_REA':10,'ANO_CMPT':4,'MES_CMPT':2}.items())
    eligible={c for c,r in rule[month].items() if r['elegivel_aih_principal']=='1'};v_eligible=np.array(sorted(x.encode() for x in eligible),'S10')
    acc=Counter();ex=Counter();qa=Counter();ledger=[];invalid=Counter();seen=set()
    for a in read_dbf(dbf,[*FIELDS,sol],block=30000):
        active=a['estado']==b' ';dead=a['estado']==b'*';assert (active|dead).all()
        assert ((~active)|((a['ANO_CMPT']==month[:4].encode())&(a['MES_CMPT']==month[4:].encode()))).all()
        main=active & (a['IDENT']==b'1');proc=a['PROC_REA']; sel=main & np.isin(proc,v_eligible)
        qa.update({'registros':len(a),'ativos':int(active.sum()),'excluidos':int(dead.sum()),'ident1':int(main.sum()),'selecionados_brasil':int(sel.sum())})
        # Numeric range first narrows the byte strings, then the official municipality domain decides.
        eslike=(a['MUNIC_RES']>=b'320000')&(a['MUNIC_RES']<b'330000')
        scope=main.copy() if uf=='ES' else np.zeros(len(a),dtype=bool)
        if uf!='ES' and eslike.any():scope[eslike]=main[eslike]&np.isin(a['MUNIC_RES'][eslike],known_es)
        qa['ident1_universo_geografico']+=int(scope.sum())
        qa['ident1_prefixo32_invalido_fora_es']+=int((main&eslike&~scope).sum())
        qa['realizado_em_br_solicitado_distinto']+=int((sel&(a[sol]!=proc)).sum())
        qa['solicitado_elegivel_realizado_nao_elegivel_universo']+=int(np.isin(a[sol][scope&~sel],v_eligible).sum())
        # Outside-catalogue controls retain admission month and both eligibility windows.
        x=a[scope&~sel]
        if len(x):
            values=np.unique(x['PROC_REA']); unknown={v for v in values if v.decode('latin1').strip() not in all_codes[month] or v.decode('latin1').strip() in rule[month] or v==b'0406010684' or v.startswith(b'040603')}
            for b in x[np.isin(x['PROC_REA'],list(unknown))] if unknown else []:
                c=b['PROC_REA'].decode('latin1').strip(); adm=date_valid(b['DT_INTER'].decode().strip())[:6]
                reason='TEMPORARIO_FORA_DA_LISTA' if c=='0406010684' else 'CANDIDATO_INELEGIVEL' if c in rule[month] or c.startswith('040603') else 'OUTRO_FORA_TABELA'
                historic='SIM' if adm in all_codes and c in all_codes[adm] else 'NAO' if adm in all_codes else 'SEM_EDICAO_ADMISSAO'
                ex[c,reason,adm or 'IGNORADO',historic,'UNIAO_ES']+=1
        for b in a[sel]:
            c=b['PROC_REA'].decode();res=b['MUNIC_RES'].decode('latin1').strip();at=b['MUNIC_MOV'].decode('latin1').strip()
            ur,rr=origin(res);un=int(uf=='ES' or ur=='ES')
            num=b['N_AIH'].decode('latin1').strip(); cn=b['CNES'].decode('latin1').strip(); ad=b['DT_INTER'].decode('latin1').strip();dt=b['DT_SAIDA'].decode('latin1').strip()
            ledger.append(dict(zip(LED,[num,c,cn,res,at,ad,dt,un])))
            if not un:continue
            ra=destination(at,uf); cid=category(b['DIAG_PRINC'].decode('latin1').strip()); year=date_valid(ad)[:4] or 'IGNORADO'
            acc[c,cn,res,at,ur,rr,ra,year,cid]+=1;qa['aih_uniao']+=1
            validnum=len(num)==13 and num.isdigit() and int(num)>0
            qa['numero_invalido']+=int(not validnum);qa['numero_repetido_intra_uniao']+=int(validnum and num in seen)
            if validnum:seen.add(num)
            qa['solicitado_distinto_uniao']+=int(b[sol]!=b['PROC_REA']);qa['cid_fora_ou_ignorado']+=int(cid!='I00-I99')
            qa['admissao_ano_distinto']+=int(year!='IGNORADO' and year!=month[:4]);qa['data_admissao_invalida']+=int(year=='IGNORADO')
            qa['cnes_invalido']+=int(not re.fullmatch(r'\d{7}',cn) or cn=='0000000')
            qa['municipio_at_invalido']+=int(at not in municipal);qa['municipio_at_uf_arquivo_diverge']+=int(at in municipal and municipal[at][0]!=uf);qa['municipio_res_invalido']+=int(res not in municipal)
            if at not in municipal or municipal[at][0]!=uf:invalid['atendimento',at,uf]+=1
            if res not in municipal:invalid['residencia',res,ur]+=1
    assert qa['registros']==n==qa['ativos']+qa['excluidos'] and len(ledger)==qa['selecionados_brasil'] and sum(acc.values())==qa['aih_uniao']
    save(stage/'celulas.csv.gz',lines(CELL,acc),[*CELL,'aih']);save(stage/'exclusoes.csv.gz',lines(EXC,ex),[*EXC,'aih'])
    save(stage/'municipios_ressalvas.csv.gz',lines(['tipo','codigo_informado','uf'],invalid),['tipo','codigo_informado','uf','aih'])
    save(stage/'vinculos_privados.csv.gz',ledger,LED)
    return qa,dict(campos=sch,comprimento=width,cabecalho=h,solicitado=sol),acc,ex,ledger
def worker(task):
    r,mode=task;m=r['competencia'];u=r['uf'];path=Path(r['caminho_dbc']);dest=PRIV/'particoes'/m/u;rec=dest/'recibo.json'
    if rec.exists():
        j=obj(rec);assert j['identidade']==identity and j['origem']==r['sha256'] and all(sha(dest/k)==v for k,v in j['saidas'].items())
        if mode=='piloto':assert j['contraprova_piloto']
        return m,u,False
    assert path.name.upper()=='RD'+u+m[2:]+'.DBC' and sha(path)==r['sha256']==r['sha256_observado']
    dest.parent.mkdir(parents=True,exist_ok=True);stage=Path(tempfile.mkdtemp(prefix=u+'-',dir=dest.parent))
    tmproot=PRIV/'temporarios';tmproot.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=tmproot) as td:
        td=Path(td);shutil.copyfile(path,td/'orig.dbc');pwd=Path.cwd()
        try:os.chdir(td);_dbc2dbf('orig.dbc','convertido.dbf')
        finally:os.chdir(pwd)
        dbf=td/'convertido.dbf';qa,layout,ac,exc,ledger=scan(dbf,m,u,stage)
        assert (qa['registros'],qa['ativos'],qa['excluidos'])==tuple(int(r[k]) for k in ['registros_dbf','ativos','excluidos'])
        proof=None
        if mode=='piloto':
            import independente
            proof=independente.check(dbf,m,u,ac,exc,ledger,qa)
    sign=hashlib.sha256(json.dumps(layout,sort_keys=True).encode()).hexdigest()
    receipt=dict(uf=u,competencia=m,origem=r['sha256'],identidade=identity,layout_sha256=sign,layout=layout,controles=qa,contraprova_piloto=proof,saidas={f.name:sha(f) for f in stage.iterdir()},fim=iso_now())
    js(stage/'recibo.json',receipt);os.replace(stage,dest);return m,u,True
def run():
    parser=argparse.ArgumentParser();parser.add_argument('modo',choices=['piloto','nacional']);parser.add_argument('--workers',type=int,default=3);parser.add_argument('--ano',choices=[str(y) for y in range(2014,2025)]);args=parser.parse_args()
    ids={k.name:sha(k) for k in [PROD/'AC-BASE-01_catalogo_mensal.csv.gz',QA/'SIGTAP_dominio_integral.csv.gz',QA/'dominio_municipal.csv',QA/'residuais_oficiais.csv',PDR,REP/'rd_g3.py',REP/'comum.py',CP/'processar_rd.py',REP/'independente.py']}
    if (QA/'identidade.json').exists():assert obj(QA/'identidade.json')==ids,'Conjunto de insumos mudou; use nova área'
    else:js(QA/'identidade.json',ids)
    if args.modo=='nacional':assert obj(QA/'piloto_validado.json')['particoes']==81
    inventory=read(QA/'inventario_rd.csv'); rows=[r for r in inventory if args.modo=='nacional' or r['competencia'] in PILOT]
    rows=[r for r in rows if not args.ano or r['competencia'].startswith(args.ano)]
    rows.sort(key=lambda r:(r['competencia'],r['uf']));counts=Counter();new=0
    with ProcessPoolExecutor(args.workers,initializer=init) as pool:
        for m,u,did in pool.map(worker,[(r,args.modo) for r in rows],chunksize=1):
            counts[m]+=1;new+=int(did)
            if counts[m]==27:print(iso_now(),m,'27/27',flush=True)
    print('PARTIÇÕES',len(rows),'NOVAS',new,'REUSADAS',len(rows)-new,flush=True)
if __name__=='__main__':run()
