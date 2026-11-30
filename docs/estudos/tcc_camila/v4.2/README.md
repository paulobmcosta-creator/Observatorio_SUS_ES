# TCC da Camila — consolidação v4.2

Esta edição documenta a reconstrução de indicadores desde os originais oficiais, o confronto com a referência homologada e a revisão da rede de resultados. As estimativas adicionais integram a experimentação estatística e dependem de deliberação acadêmica.

## Resultados e vínculos

- [Catálogo da edição homologada](../INDICE_318.md). Os 318 arquivos continuam disponíveis nos caminhos da edição de referência.
- [Relações científicas](RELACOES_PRODUTOS.csv). Cada linha identifica produtos, vínculo, fonte, método, verificação e escopo da evidência. A matriz contém 289 relações, das quais 287 foram confirmadas e duas classificadas como prováveis.
- [Revisão dos 37 agrupamentos](REVISAO_37.csv) e [três vínculos verificados](RELACOES_PENDENTES_REVISADAS.csv). Os confrontos verificaram a série de fluxos a partir de T29, os totais de produção municipal agregados em região e a passagem de uma matriz ambulatorial municipal para a regional.
- [Subfamílias de I02](I02_SUBFAMILIAS.csv). Os quatro recortes organizam 46 produtos sobre integração CNES–SIA/PA–SIH, com denominadores cadastrais, interseções de serviço e produção, simultaneidade, persistência temporal e distribuição territorial.

## Confronto desde as fontes oficiais

A releitura cobriu as 11 edições anuais do SIM, 3.564 arquivos RD em 132 competências e todas as competências custodiadas de CNES, SIA/PA e SIGTAP utilizadas no estudo. Os confrontos de taxas, internações, fluxos e oferta não apontaram diferença quantitativa nos comparativos aceitos. No conjunto assistencial integrado, 12 CSVs tiveram conteúdo idêntico e 11 conservaram as mesmas linhas em ordem diferente. A tabela T29 foi conferida nas 77 combinações território–ano. A reprodução dos produtos acadêmicos distinguiu reconstrução tabular, regeneração selecionada de figuras e preservação dos originais.

## Métodos e reprodução selecionada

- [Plano de análises](PLANO_ANALISES_E_HIPOTESES.md), [matriz de viabilidade](VIABILIDADE_ESTATISTICA.csv) e [dicionário](DICIONARIO_VARIAVEIS_E_UNIDADES.csv).
- As análises usam contagens de óbitos ou AIHs, denominadores territorialmente compatíveis e pesos censitários brasileiros. Censo 2022 é o padrão principal. Censo 2010 é a sensibilidade. A faixa terminal é 80+. As comparações distinguem as quatro Regiões de Saúde do PDR/ES 2024 e os comparadores com ou sem o resíduo estadual de residência.
- A produção do SIA/PA é situada no prestador, com unidades apresentadas e aprovadas. Os estoques do CNES representam capacidade cadastrada. A análise de fluxos preserva residência, local de atendimento e denominador próprio.
- O experimento pode ser reproduzido a partir das tabelas públicas homologadas com Python 3.12, pandas, R e MASS. A reconstrução desde os originais exige arquivos oficiais custodiados e os leitores correspondentes. Consulte a [documentação metodológica e de reprodução do estudo](../README.md).

Execute no diretório raiz e use um destino de trabalho fora do checkout. O ambiente R deve usar UTF-8. No Windows, um caminho ASCII para o diretório de saída evita a conversão de argumentos de algumas versões de Rscript. Na execução Windows desta edição, LC_ALL foi definido como Portuguese_Brazil.utf8.

~~~
python scripts/estudos/tcc_camila/v42/preparar_insumos.py --saida /caminho/experimento-v42
Rscript --vanilla scripts/estudos/tcc_camila/v42/modelos.R /caminho/experimento-v42 --kitagawa-v432
~~~

A execução produz a matriz de viabilidade, entradas estratificadas, estimativas experimentais e diagnósticos. Os intervalos e testes permanecem condicionais aos pressupostos documentados. As tendências anuais usam 11 observações. A regressão segmentada em grade é exploratória. Joinpoint confirmatório e inferência causal foram classificados fora do escopo demonstrado.
Consulte [resultados, diagnósticos e contraprovas](../../../../resultados_publicos/tcc_camila/analises_estatisticas_v4.2/README.md). O parâmetro documentado aplica a correção por faixa de Kitagawa ao exportar o detalhamento.
