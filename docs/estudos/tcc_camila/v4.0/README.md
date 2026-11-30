# Organização dos resultados científicos do TCC da Camila · v4.0

O estudo cobre 2014–2024 e compara as quatro Regiões de Saúde do PDR/ES 2024, com aprofundamento na Região Norte. A estudante e o orientador decidem o destino acadêmico dos produtos.

Os 330 registros do rastreio foram confrontados com os SHA-256 no Git e no kit acadêmico anterior. Os 179 agrupamentos da seleção foram preservados. As tabelas desta edição usam os identificadores da seleção e acrescentam identificadores para insumos, séries e representações. Agrupamentos, registros de arquivos e nós da rede são unidades distintas.

A rede contém 253 relações. A confirmação se refere à evidência do vínculo no escopo declarado. A correspondência na documentação ou no código é uma prova diferente da reexecução. F33 cita T31 no rodapé da edição original. O código lê T29, que incorpora T31, e o confronto dos 132 pontos confirmou essa origem imediata.

- [Produtos e insumos da rede](NOS.csv)
- [Proveniência de figuras e mapas](DERIVACAO_GRAFICOS.csv)
- [Relações com nível de confirmação](RELACOES_PRODUTOS.csv)
- [Famílias e perguntas analíticas](FAMILIAS_ANALITICAS.csv)
- [Auditoria das populações-padrão](PADROES_ETARIOS.csv)
- [Mapa navegável](MAPA_RELACOES.html) para baixar e abrir no navegador

## Eixos

- [Mortalidade cardiovascular](EIXO_01.md)
- [Internações e utilização hospitalar](EIXO_02.md)
- [Produção ambulatorial e alta complexidade](EIXO_03.md)
- [Capacidade instalada e oferta cadastrada](EIXO_04.md)
- [Fluxos e referência territorial](EIXO_05.md)
- [Integração e comparação multidimensional](EIXO_06.md)

## Conexões transversais

| Eixo de origem | Eixo de destino | Vínculos na matriz |
|---|---|---:|
| Capacidade instalada e oferta cadastrada | Produção ambulatorial e alta complexidade | 1 |
| Fluxos e referência territorial | Capacidade instalada e oferta cadastrada | 1 |
| Fluxos e referência territorial | Integração e comparação multidimensional | 1 |
| Integração e comparação multidimensional | Capacidade instalada e oferta cadastrada | 8 |
| Integração e comparação multidimensional | Fluxos e referência territorial | 2 |
| Integração e comparação multidimensional | Internações e utilização hospitalar | 2 |
| Integração e comparação multidimensional | Mortalidade cardiovascular | 2 |
| Integração e comparação multidimensional | Produção ambulatorial e alta complexidade | 5 |
| Internações e utilização hospitalar | Fluxos e referência territorial | 2 |
| Internações e utilização hospitalar | Integração e comparação multidimensional | 3 |
| Mortalidade cardiovascular | Integração e comparação multidimensional | 1 |
| Mortalidade cardiovascular | Internações e utilização hospitalar | 1 |
| Produção ambulatorial e alta complexidade | Integração e comparação multidimensional | 2 |

## Edição de apresentação

A taxa direta da análise principal usa Brasil/Censo 2022. O padrão Brasil/Censo 2010 permite análise de sensibilidade quando a mesma taxa está disponível sob os dois padrões, como em B01 e F01. F02 usa os pesos de 2022 renormalizados para 30–69 anos. T20 e T29 mantêm taxas brutas e medidas sem pesos censitários em suas respectivas colunas. As taxas brutas utilizam a população anual do território ou estrato aplicável. A decisão sobre Prais–Winsten segue adiada.

O [manifesto de transformações](MANIFESTO_TRANSFORMACOES.csv) identifica cada cópia revisada e o confronto dos valores. Os [318 originais](../CATALOGO_RESULTADOS_318.csv) mantêm os bytes homologados.

- [B01_identificacao.csv](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/B01_identificacao.csv)
- [F01_identificacao.png](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/F01_identificacao.png)
- [F01_identificacao.svg](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/F01_identificacao.svg)
- [F02_identificacao.png](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/F02_identificacao.png)
- [F02_identificacao.svg](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/F02_identificacao.svg)
- [F03_identificacao.png](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/F03_identificacao.png)
- [F03_identificacao.svg](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/F03_identificacao.svg)
- [F04_identificacao.png](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/F04_identificacao.png)
- [F04_identificacao.svg](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/F04_identificacao.svg)
- [F07_identificacao.png](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/F07_identificacao.png)
- [F07_identificacao.svg](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/F07_identificacao.svg)
- [F24_identificacao.png](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/F24_identificacao.png)
- [F24_identificacao.svg](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/F24_identificacao.svg)
- [F32_identificacao.svg](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/F32_identificacao.svg)
- [F33_identificacao.svg](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/F33_identificacao.svg)
- [T20_identificacao.csv](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/T20_identificacao.csv)
- [T29_identificacao.csv](../../../../resultados_publicos/tcc_camila/revisao_editorial_v40/T29_identificacao.csv)

## Validação

A suíte local aprovou 148 testes e os controles em R. O validador conferiu os 318 originais, incluindo os 13 detalhados. A reprodução selecionada a partir de agregados regenerou nove SVGs e dois CSVs com SHA-256 coincidentes. Foram confrontados pontos de oito gráficos e chaves de T20 e T29. A execução integral desde as fontes oficiais permanece futura. As pendências documentais de 2024 e da ruptura de I50 permanecem registradas na [metodologia do estudo](../LIMITACOES.md).

Na raiz do checkout, execute python scripts/estudos/tcc_camila/verificar_relacoes_v40.py para verificar o mapa e os manifestos.
