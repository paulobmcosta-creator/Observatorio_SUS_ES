"""Recortes adicionais de divulgação a partir do workspace reconstruído."""
import argparse
from pathlib import Path
from reconstruir_fontes import digest, read, save

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('reconstrucao',type=Path)
    p.add_argument('derivados',type=Path)
    p.add_argument('saida',type=Path)
    a=p.parse_args()
    a.saida.mkdir(exist_ok=True,parents=True)
    code=read(a.reconstrucao/'produtos/AC_codigos_por_competencia.csv')
    fields=['competencia','codigo','familias','status','aih_uniao']
    assert len(code)==7920 and sum(not r['aih_uniao'] for r in code)==200
    save(a.saida/'AC_uniao_codigo_competencia.csv',[{k:r[k] for k in fields} for r in code])
    series=read(a.derivados/'AC-S02_serie_estadual.csv')
    monthly=[dict(competencia=r['periodo'],estrato=r['estrato'],aih_uniao=r['aih_uniao'])
             for r in series if r['frequencia']=='mensal']
    assert len(monthly)==924
    save(a.saida/'AC-S02_uniao_mensal.csv',monthly)

if __name__=='__main__':
    main()
