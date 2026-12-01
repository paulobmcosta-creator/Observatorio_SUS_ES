"""Projeções públicas da G3.1 a partir dos agregados certificados em custódia."""
import argparse
import csv
import gzip
import io
import shutil
from collections import Counter
from pathlib import Path

ES = {'Norte', 'Central', 'Metropolitana', 'Sul', 'ES_SEM_REGIAO'}
METRICAS = ('residentes_es', 'atendidas_es', 'residentes_atendidos_es',
            'evasao_interestadual', 'atracao_interestadual', 'origem_uf_ignorada', 'aih_uniao')
ROTULOS = {
    'AC4': 'AIHs principais com procedimentos selecionados de implante de marcapasso permanente',
    'AC5': 'Procedimentos selecionados de cirurgia arterial aberta',
    'AC6': 'Procedimentos vasculares endovasculares selecionados',
}

def read(path):
    op = gzip.open if path.suffix == '.gz' else open
    with op(path, 'rt', encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def write(path, fields, rows):
    raw = io.StringIO(newline='')
    writer = csv.DictWriter(raw, fields, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    data = raw.getvalue().encode()
    path.write_bytes(gzip.compress(data, mtime=0) if path.suffix == '.gz' else data)

def aggregate(path, fields, count):
    write(path, [*fields, 'aih'],
          (dict(zip([*fields, 'aih'], (*key, n))) for key, n in sorted(count.items())))

def region(value):
    return 'Outra UF' if value.startswith('UF_') else value

def publicar(original, derived, dest):
    for sub in ('controles', 'derivados'):
        (dest / sub).mkdir(parents=True, exist_ok=True)
    prod = original / 'produtos'
    qa = original / 'AC-QA'
    for path in sorted(prod.glob('*.csv*')):
        n = path.name
        if (n.startswith(('AC-T01', 'AC-T02', 'AC-T03', 'AC-T04', 'AC-F'))
                or n in ['AC_contraste_Norte_demais.csv', 'AC_sensibilidade_complexidade.csv']):
            shutil.copyfile(path, dest / n)
    for file in ('AC-BASE-01_catalogo_mensal.csv.gz', 'AC-BASE-01_compatibilidades.csv.gz'):
        rows = read(prod / file)
        # Títulos e classificações factuais, com hash e edição. A narrativa integral fica na fonte.
        fields = [k for k in rows[0] if k != 'finalidade']
        write(dest / file, fields, ({k: r[k] for k in fields} for r in rows))
    rows = read(prod / 'AC-BASE-01_status_clinico.csv.gz')
    for r in rows:
        if r['codigo'] == '0406010617':
            r['situacao_clinica'] = 'AC4_A_HOMOLOGADA'
            r['nota'] = 'Código preservado em AC4 por decisão de 01/12/2026. A AIH se refere ao episódio, sem identificar primeiro implante na vida.'
        elif r['familias'] == 'AC4':
            r['situacao_clinica'] = 'AC4_A_HOMOLOGADA'
            r['nota'] = 'Lista de sete códigos homologada.'
    write(dest / 'AC-BASE-01_status_clinico.csv.gz', rows[0], rows)
    rows = read(prod / 'STATUS_POR_FAMILIA.csv')
    for r in rows:
        f = r['familia']
        r['rotulo'] = ROTULOS.get(f, r['rotulo'])
        if f == 'AC4':
            r['situacao'] = 'AC4-A homologada. Lista integral de sete códigos. 0406010617 teve zero AIHs na união ES.'
        if f in ('AC5', 'AC6'):
            r['situacao'] = f + '-A homologada. Rótulo descritivo por lista. Estratos e sensibilidades documentados separadamente.'
    write(dest / 'STATUS_POR_FAMILIA.csv', rows[0], rows)

    local = Counter()
    for r in read(prod / 'AC-BASE-02_localizacao_mensal.csv.gz'):
        if r['uf_atendimento'] == 'ES':
            local[r['competencia'][:4], r['familia'], r['regiao_at'], r['complexidade']] += int(r['aih'])
    aggregate(dest / 'AC-BASE-02_localizacao_regional_anual.csv',
              ['ano_processamento', 'familia', 'regiao_at', 'complexidade'], local)

    od = Counter()
    for r in read(prod / 'AC_OD_regional_anual.csv'):
        od[r['ano_processamento'], r['familia'], region(r['regiao_res']), region(r['regiao_at'])] += int(r['aih'])
    aggregate(dest / 'AC-BASE-03_OD_regional_anual.csv',
              ['ano_processamento', 'familia', 'regiao_res', 'regiao_at'], od)
    old = read(prod / 'AC-T05_destinos_externos_Norte.csv')
    rows = [r for r in old if r['tipo'] != 'INTERESTADUAL']
    for y, f in sorted({(r['ano_processamento'], r['familia']) for r in old}):
        external = [r for r in old if (r['ano_processamento'], r['familia'], r['tipo']) == (y, f, 'INTERESTADUAL')]
        n = sum(int(r['aih']) for r in external)
        r = external[0].copy()
        r.update(destino='Outra UF', aih=n)
        for name, den in [('participacao_residentes_pct', 'den_residentes_norte'),
                          ('participacao_saidas_conhecidas_pct', 'den_saidas_conhecidas')]:
            r[name] = round(100*n/int(r[den]), 6) if int(r[den]) else ''
        rows.append(r)
    write(dest / 'AC-T05_destinos_externos_Norte.csv', old[0],
          sorted(rows, key=lambda r:(r['ano_processamento'],r['familia'],r['destino'])))

    code_stats = Counter()
    annual = {}
    for r in read(prod / 'AC_codigos_por_competencia.csv'):
        k = (r['competencia'][:4], r['codigo'])
        annual[k] = r['familias']
        if r['status'] == 'VIGENTE_ELEGIVEL':
            code_stats[k] += int(r['aih_uniao'])
    write(dest / 'AC_producao_por_codigo_ano.csv',
          ['ano_processamento', 'codigo', 'familias', 'aih_uniao'],
          (dict(ano_processamento=y, codigo=c, familias=f,
                aih_uniao=code_stats.get((y,c), '')) for (y,c),f in sorted(annual.items())))

    for n in ('RD_cobertura_recibos.csv','SIGTAP_contraprova.csv','piloto_validado.json',
              'RD_contraprova_SQL.csv','validacao_final.csv','SIGTAP_balanco.json',
              'SIGTAP_divergencias.csv','RD_duplicidades.json'):
        if n == 'RD_cobertura_recibos.csv':
            fields = 'competencia uf dbc sha256_historico sha256_lido controle registros ident1'.split()
            write(dest/'controles'/n, fields, ({k:r[k] for k in fields} for r in read(qa/n)))
        else:
            shutil.copyfile(qa/n, dest/'controles'/n)
    out = dest / 'derivados'
    for path in sorted(derived.glob('AC-S0*.csv')):
        rows = read(path)
        if path.name.startswith('AC-S01'):
            fields = [k for k in rows[0] if k!='finalidade']
            write(out/path.name,fields,({k:r[k] for k in fields} for r in rows))
        elif path.name.startswith(('AC-S02','AC-S03','AC-S04')):
            write(out/path.name, rows[0], (r for r in rows if r['frequencia']!='mensal'))
        elif path.name.startswith('AC-S05'):
            count = Counter()
            for r in rows:
                if r['frequencia']=='anual':
                    count[r['periodo'],r['estrato'],region(r['regiao_res']),region(r['regiao_at'])]+=int(r['aih'])
            aggregate(out/path.name,['ano_processamento','estrato','regiao_res','regiao_at'], count)
        elif path.name.startswith('AC-S07'):
            count = Counter()
            for r in rows:
                count[r['estrato'],region(r['regiao_res']),region(r['regiao_at'])]+=int(r['aih'])
            aggregate(out/'AC-S07_OD_estratos_acumulada.csv',['estrato','regiao_res','regiao_at'],count)
        else:
            shutil.copyfile(path,out/path.name)
    shutil.copyfile(derived/'AC-QA_validacao_derivados.csv', out/'AC-QA_validacao_derivados.csv')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('g3_extraido',type=Path)
    p.add_argument('derivados',type=Path)
    p.add_argument('saida',type=Path)
    args=p.parse_args()
    publicar(args.g3_extraido,args.derivados,args.saida)
