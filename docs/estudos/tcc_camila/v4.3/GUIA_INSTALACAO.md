# Instalação para o segundo operador

Use Python 3.12 de 64 bits, Git, PowerShell no Windows e R. A execução Windows foi preparada com dois ambientes virtuais independentes, rodas Python com versões fixadas e R portátil 4.6.2 com MASS. Shapely 2.1.2 participa da dissolução regional e da contraprova geográfica. Matplotlib usa Agg e DejaVu Sans. Use os manifestos de dependências e confira limites de armazenamento antes de iniciar.

~~~
python -m venv ambiente
python -m pip download --dest wheels -r scripts/estudos/tcc_camila/v43/requirements-windows.txt
ambiente/Scripts/python.exe -m pip install --no-index --find-links wheels -r scripts/estudos/tcc_camila/v43/requirements-windows.txt
~~~

No terceiro comando, use o Python do ambiente. Confirme previamente que as rodas e o interpretador são compatíveis. A auditoria registra as versões e os hashes das rodas efetivamente usadas. No Windows o R portátil recebe pasta de saída com caminho ASCII e localidade UTF-8. Os caminhos da custódia podem conter Unicode. Para os testes, defina OBS_RSCRIPT e use um diretório temporário ASCII. O teste de configuração R requer sha256sum.

Em Linux, use caminho e ambiente próprios e uma localidade UTF-8 compatível. Registre as versões de GEOS, Matplotlib, FreeType e fontes. A constatação de diferenças binárias com o mesmo conteúdo deve constar da comparação. Consulte os recursos da execução Windows antes de dimensionar memória e disco.
