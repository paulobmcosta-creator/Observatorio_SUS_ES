# Releitura local do SIH/RD certificado

O adaptador v4.3.2 restaura a geração dos cubos usados na v4.2. Ele usa o leitor DBC/DBF e o PDR/ES do repositório. São elegíveis as AIHs principais com diagnóstico circulatório. O arquivo de atendimento no ES conserva as origens observadas. Para as outras UFs, entram os registros de residentes do ES. A competência de processamento e o ano de admissão permanecem em campos distintos.

O inventário privado deve incluir sistema, competência, nome do arquivo, situação, caminho e SHA-256 esperado. A rotina valida os bytes de cada DBC. Para o lote integral, exige as 27 UFs nas 132 competências de 2014–2024. Use destino externo ao checkout e aos arquivos originais. As projeções por partição e os recibos pertencem à custódia local.

No Windows, depois de ativar o ambiente de reprodução, defina PYTHONPATH para o diretório python da raiz do clone. O comando de contraprova abaixo foi executado com o inventário certificado e os arquivos de custódia.

~~~
python scripts/estudos/tcc_camila/v432/reler_rd_certificado.py --inventario /custodia/COBERTURA_FONTES.csv --saida /destino --arquivo RDES2411.dbc --workers 1
~~~

O piloto RDES2411 produziu 2.740 AIHs circulatórias agrupadas e um CSV byte a byte idêntico ao da v4.2. O recibo também coincidiu. Para selecionar o inventário nacional, omita o argumento --arquivo. O leitor usa somente os arquivos certificados já acessíveis.

Os cubos e os recibos são entradas para as tabelas documentadas na [reprodução histórica](GUIA_HISTORICO.md). O piloto e a revisão de documentação pertencem à v4.3.2. A evidência de execução das 3.564 partições pertence à v4.2.
