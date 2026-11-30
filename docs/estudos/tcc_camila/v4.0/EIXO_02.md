# Internações e utilização hospitalar

[Visão dos seis eixos](README.md) · [Tabela de relações](RELACOES_PRODUTOS.csv)

| Relação | Origem | Vínculo | Destino | Evidência | Leitura |
|---|---|---|---|---|---|
| R0002 | BASE-T10 | DERIVADO_DE | BASE-B04 | CONFIRMADA | Óbitos por ocorrência, AIHs por processamento, oferta por cadastro e PA por competência de produção. ES sem Norte disponível no SIM e SIH. |
| R0011 | BASE-F07 | DERIVADO_DE | BASE-B04 | CONFIRMADA | Residência, todas as idades, Brasil/Censo 2022. Ano de processamento. |
| R0012 | BASE-F08 | DERIVADO_DE | BASE-B05 | CONFIRMADA | Ano de processamento 2024. Faixa terminal aberta. |
| R0013 | BASE-F09 | DERIVADO_DE | BASE-T02 | CONFIRMADA | Cada universo inclui as AIHs comuns aos dois critérios. |
| R0038 | BASE-T29 | DERIVADO_DE | BASE-T24 | CONFIRMADA | Regionalização PDR/ES. Oferta e produção no comparador estrito. Linha residual preservada no SIM e SIH. |
| R0045 | BASE-F30 | DERIVADO_DE | BASE-T30 | CONFIRMADA | Grupos quinquenais em anos. O ponto 80 representa 80 anos ou mais. Ano de processamento. |
| R0046 | BASE-F31 | DERIVADO_DE | BASE-T24 | CONFIRMADA | AIHs principais em todas as UFs de atendimento. G0 inclui os grupos específicos. |
| R0047 | BASE-F32 | DERIVADO_DE | BASE-T29 | CONFIRMADA | Censo 2022 para mortalidade. Cada painel conserva sua unidade, tempo e critério territorial. |
| R0053 | BASE-F07 | DEPENDENCIA_METODOLOGICA | MET-PDR | CONFIRMADA | Recorte ou comparação pelas quatro regiões de saúde e atribuição geográfica documentada. |
| R0054 | BASE-F31 | DEPENDENCIA_METODOLOGICA | MET-PDR | CONFIRMADA | Recorte ou comparação pelas quatro regiões de saúde e atribuição geográfica documentada. |
| R0055 | BASE-F32 | DEPENDENCIA_METODOLOGICA | MET-PDR | CONFIRMADA | Recorte ou comparação pelas quatro regiões de saúde e atribuição geográfica documentada. |
| R0061 | BASE-B04 | DEPENDENCIA_METODOLOGICA | MET-PESOS | CONFIRMADA | Padronização direta em pelo menos uma série ou coluna; ver classificação por produto em PADROES_ETARIOS. |
| R0066 | BASE-F07 | DEPENDENCIA_METODOLOGICA | MET-PESOS | CONFIRMADA | Padronização direta em pelo menos uma série ou coluna; ver classificação por produto em PADROES_ETARIOS. |
| R0070 | BASE-T24 | DEPENDENCIA_METODOLOGICA | MET-PESOS | CONFIRMADA | Padronização direta em pelo menos uma série ou coluna; ver classificação por produto em PADROES_ETARIOS. |
| R0073 | BASE-F32 | DEPENDENCIA_METODOLOGICA | MET-PESOS | CONFIRMADA | Padronização direta em pelo menos uma série ou coluna; ver classificação por produto em PADROES_ETARIOS. |
| R0098 | BASE-F07-PNG | REPRESENTACAO_DE | BASE-F07-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0099 | BASE-F07-SVG | DERIVADO_DE | BASE-F07-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0108 | BASE-F30-PNG | REPRESENTACAO_DE | BASE-F30-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0109 | BASE-F30-SVG | DERIVADO_DE | BASE-F30-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0110 | BASE-F31-PNG | REPRESENTACAO_DE | BASE-F31-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0111 | BASE-F31-SVG | DERIVADO_DE | BASE-F31-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0112 | BASE-F32-PNG | REPRESENTACAO_DE | BASE-F32-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0113 | BASE-F32-SVG | DERIVADO_DE | BASE-F32-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0150 | BASE-F09-PNG | REPRESENTACAO_DE | BASE-F09-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0151 | BASE-F09-SVG | DERIVADO_DE | BASE-F09-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0160 | BASE-F08-PNG | REPRESENTACAO_DE | BASE-F08-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0161 | BASE-F08-SVG | DERIVADO_DE | BASE-F08-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0185 | PUB-SIH-REGIAO | AGREGA | V34-INTEGRACAO-B_cadastro_hospitalar | CONFIRMADA | Série regional anual; os estabelecimentos são distintos no ano, enquanto a contagem de linhas mantém natureza mensal. Totais de produção somente dentro desta tabela, sem soma entre versões A/B/C; cadastro não mede funcionamento. |
| R0190 | PUB-SIH-GRUPOS | AGREGA | V34-INTEGRACAO-SIH_diagnostico_admissao_residencia | CONFIRMADA | Agrupamento por ano de processamento e grupo amplo, sem CNES, CID de 4 dígitos, data de admissão ou município de residência. AIHs e não pacientes. |
| R0203 | BASE-B09 | COMPLEMENTA | BASE-T03 | CONFIRMADA | Distribuição por UF de atendimento e taxas/evasão por município de residência têm perguntas e denominadores diferentes. |
| R0204 | BASE-F09 | COMPLEMENTA | BASE-F10 | CONFIRMADA | AIHs por residência e atendimento são margens diferentes; proporções de evasão e atração usam cada margem correspondente. |
| R0212 | BASE-F32 | COMPLEMENTA | BASE-F07 | CONFIRMADA | F32 integra quatro dimensões com comparador estrito; F07 mostra AIHs padronizadas e o restante residual do ES. |
| R0217 | BASE-T25 | TRANSVERSAL_A | BASE-T24 | CONFIRMADA | Mortalidade e utilização territorial em período comum têm unidades, relógios e mecanismos de registro próprios. |
| R0224 | BASE-T24-2010 | SENSIBILIDADE_DE | BASE-T24-2022 | CONFIRMADA | Mesma taxa específica etária com pesos censitários alternativos. |
