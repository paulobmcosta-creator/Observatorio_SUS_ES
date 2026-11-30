# Fluxos e referência territorial

[Visão dos seis eixos](README.md) · [Tabela de relações](RELACOES_PRODUTOS.csv)

| Relação | Origem | Vínculo | Destino | Evidência | Leitura |
|---|---|---|---|---|---|
| R0013 | BASE-F09 | DERIVADO_DE | BASE-T02 | CONFIRMADA | Cada universo inclui as AIHs comuns aos dois critérios. |
| R0014 | BASE-F10 | DERIVADO_DE | BASE-T02 | CONFIRMADA | Evasão usa as AIHs dos residentes. Atração usa as AIHs atendidas no estado. |
| R0031 | BASE-F25 | DERIVADO_DE | INS-F25 | CONFIRMADA | fluxos_mensais.csv; matriz 4×4, AIH acumulada; diagonal = própria região. |
| R0032 | BASE-M04 | DERIVADO_DE | INS-M04 | CONFIRMADA | fluxos_mensais.csv + malha UFs; residentes fora do ES e não residentes atendidos no ES. |
| R0040 | BASE-T29 | DERIVADO_DE | BASE-T31 | CONFIRMADA | Regionalização PDR/ES. Oferta e produção no comparador estrito. Linha residual preservada no SIM e SIH. |
| R0048 | BASE-F33 | DERIVADO_DE | BASE-T29 | CONFIRMADA | Leitura do dataframe w = T29; T31 alimenta a integração e é citada no rodapé. Três contagens de fluxo, quatro regiões. |
| R0051 | BASE-F33 | DIVERGENTE_DE | BASE-T31 | CONTRADITÓRIA | Inventário/rodapé cita T31; visuais.py usa T29 como entrada imediata. T31 entra a montante em T29. |
| R0059 | BASE-F25 | DEPENDENCIA_METODOLOGICA | MET-PDR | CONFIRMADA | Recorte ou comparação pelas quatro regiões de saúde e atribuição geográfica documentada. |
| R0114 | BASE-F33-PNG | REPRESENTACAO_DE | BASE-F33-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0115 | BASE-F33-SVG | DERIVADO_DE | BASE-F33-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0118 | BASE-F10-PNG | REPRESENTACAO_DE | BASE-F10-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0119 | BASE-F10-SVG | DERIVADO_DE | BASE-F10-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0162 | BASE-F25-PNG | REPRESENTACAO_DE | BASE-F25-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0163 | BASE-F25-SVG | DERIVADO_DE | BASE-F25-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0170 | BASE-M04-PNG | REPRESENTACAO_DE | BASE-M04-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0171 | BASE-M04-SVG | DERIVADO_DE | BASE-M04-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0183 | V34-SIA-OD_regional | AGREGA | V34-SIA-OD_municipal | CONFIRMADA | Agregado complementar já homologado: OD regional. Não é projeção 1:1 de todas as dimensões municipais; a série original detalhada também está incluída integralmente nesta candidata. |
| R0195 | PUB-SIH-FLUXO-T28 | AGREGA | BASE-T28 | CONFIRMADA | Somatório dos anos 2014–2024 para a matriz regional agregada; AIH não corresponde a pessoa distinta e o total não mede fila nem referência formal. Não expõe municípios de origem/destino. |
| R0204 | BASE-F09 | COMPLEMENTA | BASE-F10 | CONFIRMADA | AIHs por residência e atendimento são margens diferentes; proporções de evasão e atração usam cada margem correspondente. |
| R0205 | BASE-F25 | COMPLEMENTA | BASE-M04 | CONFIRMADA | Fluxos entre as quatro regiões dentro do ES e deslocamentos interestaduais utilizam fronteiras diferentes. |
| R0206 | BASE-T28 | COMPLEMENTA | BASE-T31 | CONFIRMADA | Matriz municipal de origem e destino mantém percurso e multidimensionalidade; T31 organiza margens anuais. |
| R0216 | V34-SIA-OD_municipal | DESAGREGA | V34-SIA-OD_regional | PROVÁVEL | Códigos municipais preservam destinos; regiões dão leitura sintética do subconjunto com residência identificável. |
| R0219 | BASE-T28 | TRANSVERSAL_A | BASE-T23 | CONFIRMADA | Fluxo hospitalar por origem/destino pode ser lido ao lado do estoque da região prestadora; não estabelece causalidade. |
| R0239 | V34-SIA-OD_regional | AGREGA | V34-SIA-OD_municipal | CONFIRMADA | Agrupa produção identificável por janela, competência, classe, instrumento e regiões OD, preservando somas apresentadas e aprovadas. |
| R0253 | V34-GRAF-representatividade_residencia | DERIVADO_DE | V34-SIA-residencia_por_instrumento_ano | CONFIRMADA | Janela original, classe A; grupo ano/situação dividido pela soma das quantidades do ano. |
