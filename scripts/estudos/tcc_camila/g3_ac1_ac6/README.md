# Reprodução da complementação hospitalar

Ambiente da contraprova de derivados: Python 3.12, pandas 2.2.3 e NumPy 1.26.4. Para figuras, Matplotlib 3.10.7. O pipeline primário histórico usou pyreaddbc 2.0.4 e a contraprova nacional DuckDB 1.4.2. As versões constam da configuração [reprodução Camila](../../../../config/estudos/requirements-reproducao-camila.txt).

Em diretório de trabalho autorizado e fora do checkout, execute:

```text
python gerar_derivados.py ZIP_G3_CERTIFICADO PASTA_NOVA_DERIVADOS
python transformar_para_publicacao.py G3_EXTRAIDO PASTA_NOVA_DERIVADOS PASTA_NOVA_PUBLICACAO
python figuras.py PASTA_NOVA_PUBLICACAO
```

O primeiro comando reexecuta 42 controles e os oito CSVs dos derivados. G3_EXTRAIDO é a extração previamente validada do mesmo ZIP atestado no [encerramento](../../../../docs/estudos/tcc_camila/G3_ENCERRAMENTO.md). O ZIP não acompanha a publicação. A transformação descrita na [nota de divulgação](../../../../resultados_publicos/tcc_camila/complementacao_hospitalar_G3/DIVULGACAO.md) gera a projeção pública. Códigos de procedimento e competência são identificadores textuais. O manifesto se refere aos bytes publicados. Ao reproduzir em outra plataforma, use igualdade lógica para CSVs e compare os dados subjacentes de PNG e SVG.

## Rotinas primárias e leitura do acervo

Em `metodo`, os scripts históricos de seleção, validação SIGTAP, contraprova independente e consolidação são acompanhados de suas dependências do Checkpoint 01. `comum.py` e `rd_g3.py` tiveram adaptação de caminhos e da identificação da execução. O código de agregação, os critérios territoriais e o estimando vêm da G3. Os diffs registram as mudanças. A matriz privada de governança não entra nos cálculos.

Defina G3_WORKDIR para uma pasta segregada com subpastas AC-QA, produtos e privado. Leve os inventários certificados e os domínios territoriais autorizados para AC-QA, e o catálogo mensal integral para produtos. Os inventários privados originais usam as colunas `uf,competencia,caminho_dbc,sha256,sha256_observado,registros_dbf,ativos,excluidos` para RD e `competencia,caminho,sha256_entrada` para SIGTAP. Os caminhos são os que o operador resolveu na própria custódia. Para reconstruir o domínio municipal a partir do auxiliar oficial, G3_TAB_CNES aponta para o ZIP acompanhado de proveniencia.json verificável. Os demais domínios nacionais e o catálogo são regeneráveis pelas rotinas SIGTAP.

```text
python metodo/sigtap.py
python metodo/dominio_sigtap.py
python metodo/rd_g3.py piloto --workers 3
python metodo/piloto.py
python metodo/rd_g3.py nacional --workers 4
python metodo/consolidar.py
python metodo/contraprova_nacional.py
```

Esses comandos documentam o caminho desde fontes custodiadas. Na G3.1, a execução empírica com microdados pertence às evidências históricas de G3. A G3.1 reexecutou os derivados oficiais e a projeção pública em área segregada. As rotinas escrevem índices privados de autorização em G3_WORKDIR. Os dados públicos bastam para reconferir os agregados e gerar as figuras. A reprodução dos 42 controles depende da custódia autorizada.