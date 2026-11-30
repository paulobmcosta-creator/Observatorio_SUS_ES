# Mortalidade cardiovascular

[Visão dos seis eixos](README.md) · [Tabela de relações](RELACOES_PRODUTOS.csv)

| Relação | Origem | Vínculo | Destino | Evidência | Leitura |
|---|---|---|---|---|---|
| R0001 | BASE-T10 | DERIVADO_DE | BASE-B01 | CONFIRMADA | Óbitos por ocorrência, AIHs por processamento, oferta por cadastro e PA por competência de produção. ES sem Norte disponível no SIM e SIH. |
| R0005 | BASE-F01 | DERIVADO_DE | BASE-B01 | CONFIRMADA | Todas as idades. Padronização direta com faixa final 80+. |
| R0006 | BASE-F02 | DERIVADO_DE | BASE-B01 | CONFIRMADA | Padrão Brasil 2022, pesos renormalizados entre 30 e 69 anos. |
| R0007 | BASE-F03 | DERIVADO_DE | BASE-B01 | CONFIRMADA | Padrão Brasil 2022. |
| R0008 | BASE-F04 | DERIVADO_DE | BASE-B01 | CONFIRMADA | Padrão Brasil 2022. |
| R0009 | BASE-F05 | DERIVADO_DE | BASE-B02 | CONFIRMADA | Taxas específicas. Última faixa aberta. |
| R0010 | BASE-F06 | DERIVADO_DE | BASE-B03 | CONFIRMADA | Os três critérios podem identificar o mesmo óbito. A menção é a união dos campos de menções. |
| R0028 | BASE-F24 | DERIVADO_DE | BASE-B01 | CONFIRMADA | Padrão Brasil 2022. Os cinco grupos cobrem parte do capítulo IX. |
| R0029 | BASE-M01 | DERIVADO_DE | BASE-T08 | CONFIRMADA | Somar óbitos e pessoas-ano 2014–2024 e dividir ×100 mil. T09 é controle de residência faltante, não entrada gráfica. |
| R0039 | BASE-T29 | DERIVADO_DE | BASE-T25 | CONFIRMADA | Regionalização PDR/ES. Oferta e produção no comparador estrito. Linha residual preservada no SIM e SIH. |
| R0052 | BASE-F02 | DEPENDENCIA_METODOLOGICA | MET-PDR | CONFIRMADA | Recorte ou comparação pelas quatro regiões de saúde e atribuição geográfica documentada. |
| R0056 | BASE-M01 | DEPENDENCIA_METODOLOGICA | MET-PDR | CONFIRMADA | Recorte ou comparação pelas quatro regiões de saúde e atribuição geográfica documentada. |
| R0060 | BASE-B01 | DEPENDENCIA_METODOLOGICA | MET-PESOS | CONFIRMADA | Padronização direta em pelo menos uma série ou coluna; ver classificação por produto em PADROES_ETARIOS. |
| R0062 | BASE-F01 | DEPENDENCIA_METODOLOGICA | MET-PESOS | CONFIRMADA | Padronização direta em pelo menos uma série ou coluna; ver classificação por produto em PADROES_ETARIOS. |
| R0063 | BASE-F02 | DEPENDENCIA_METODOLOGICA | MET-PESOS | CONFIRMADA | Padronização direta em pelo menos uma série ou coluna; ver classificação por produto em PADROES_ETARIOS. |
| R0064 | BASE-F03 | DEPENDENCIA_METODOLOGICA | MET-PESOS | CONFIRMADA | Padronização direta em pelo menos uma série ou coluna; ver classificação por produto em PADROES_ETARIOS. |
| R0065 | BASE-F04 | DEPENDENCIA_METODOLOGICA | MET-PESOS | CONFIRMADA | Padronização direta em pelo menos uma série ou coluna; ver classificação por produto em PADROES_ETARIOS. |
| R0067 | BASE-F24 | DEPENDENCIA_METODOLOGICA | MET-PESOS | CONFIRMADA | Padronização direta em pelo menos uma série ou coluna; ver classificação por produto em PADROES_ETARIOS. |
| R0071 | BASE-T25 | DEPENDENCIA_METODOLOGICA | MET-PESOS | CONFIRMADA | Padronização direta em pelo menos uma série ou coluna; ver classificação por produto em PADROES_ETARIOS. |
| R0089 | GITHUB-FIG-mortalidade | DERIVADO_DE | GITHUB-DADOS-t29_selecao | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0092 | GITHUB-FIG-i50 | DERIVADO_DE | GITHUB-DADOS-i50_es | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0096 | BASE-F02-PNG | REPRESENTACAO_DE | BASE-F02-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0097 | BASE-F02-SVG | DERIVADO_DE | BASE-F02-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0146 | BASE-F01-PNG | REPRESENTACAO_DE | BASE-F01-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0147 | BASE-F01-SVG | DERIVADO_DE | BASE-F01-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0148 | BASE-F06-PNG | REPRESENTACAO_DE | BASE-F06-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0149 | BASE-F06-SVG | DERIVADO_DE | BASE-F06-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0152 | BASE-F24-PNG | REPRESENTACAO_DE | BASE-F24-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0153 | BASE-F24-SVG | DERIVADO_DE | BASE-F24-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0154 | BASE-F03-PNG | REPRESENTACAO_DE | BASE-F03-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0155 | BASE-F03-SVG | DERIVADO_DE | BASE-F03-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0156 | BASE-F04-PNG | REPRESENTACAO_DE | BASE-F04-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0157 | BASE-F04-SVG | DERIVADO_DE | BASE-F04-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0158 | BASE-F05-PNG | REPRESENTACAO_DE | BASE-F05-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0159 | BASE-F05-SVG | DERIVADO_DE | BASE-F05-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0164 | BASE-M01-PNG | REPRESENTACAO_DE | BASE-M01-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0165 | BASE-M01-SVG | DERIVADO_DE | BASE-M01-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0191 | PUB-SIM-I50-2024 | AGREGA | V34-SIM-pares_sexo_idade | CONFIRMADA | Somatório de linhas da matriz de pares por ano no respectivo universo selecionado; a base de pares pode não abranger todos os óbitos. Evita publicar sexo, idade, mês, região e destino individual de causa. Não atribuir mecanismo à mudança. |
| R0192 | PUB-SIM-I50-2024 | AGREGA | V34-SIM-pares_territorial | CONFIRMADA | Somatório de linhas da matriz de pares por ano no respectivo universo selecionado; a base de pares pode não abranger todos os óbitos. Evita publicar sexo, idade, mês, região e destino individual de causa. Não atribuir mecanismo à mudança. |
| R0193 | PUB-SIM-T26-IDADE | AGREGA | BASE-T26 | CONFIRMADA | Apenas G0, por ano e idade ampla agregada ao estado (sem região/município). Projeções de região e idade não compartilham chaves suficientes para expor célula região×idade de baixa contagem. |
| R0194 | PUB-SIM-T26-REGIAO | AGREGA | BASE-T26 | CONFIRMADA | Apenas G0, por região e ano, todas as idades (estrato total). Sem município, idade individual nem causas específicas. |
| R0198 | BASE-F01 | REDUNDANTE_COM | GITHUB-FIG-mortalidade | CONFIRMADA | Sobreposição da série ES G0 bruta e Brasil 2022. F01 acrescenta a sensibilidade Brasil 2010. |
| R0199 | BASE-F03 | COMPLEMENTA | BASE-F04 | CONFIRMADA | Comparação por sexo em todas as idades e na mortalidade prematura; pesos prematuros renormalizados. |
| R0200 | BASE-F02 | COMPLEMENTA | BASE-F04 | CONFIRMADA | Mortalidade prematura por região (total) e por sexo (ES) oferece estratificações diferentes. |
| R0201 | BASE-B03 | COMPLEMENTA | BASE-T27 | CONFIRMADA | Três formas de registro de I50 recebem análise de conceitos e janelas; comparar apenas as definições coincidentes. |
| R0202 | BASE-F06 | REDUNDANTE_COM | GITHUB-FIG-i50 | CONFIRMADA | As duas figuras repetem causa original e final; F06 mantém curva adicional de menção. |
| R0217 | BASE-T25 | TRANSVERSAL_A | BASE-T24 | CONFIRMADA | Mortalidade e utilização territorial em período comum têm unidades, relógios e mecanismos de registro próprios. |
| R0222 | BASE-F01-2010 | SENSIBILIDADE_DE | BASE-F01-2022 | CONFIRMADA | Mesma taxa específica etária com pesos censitários alternativos. |
| R0223 | BASE-B01-2010 | SENSIBILIDADE_DE | BASE-B01-2022 | CONFIRMADA | Mesma taxa específica etária com pesos censitários alternativos. |
| R0240 | V34-SIM-balanco_anual | REDUNDANTE_COM | BASE-B03 | CONFIRMADA | O gerador confronta o mesmo subconjunto ES e as nove medidas anuais na base B03. B03 também preserva territórios além do ES. |
| R0241 | V34-SIM-balanco_mensal | DESAGREGA | V34-SIM-balanco_anual | CONFIRMADA | Mesmo universo de residentes e critérios de entrada, saída e retenção, com chaves estratificadas em paralelo. |
| R0242 | V34-SIM-balanco_regional | DESAGREGA | V34-SIM-balanco_anual | CONFIRMADA | Mesmo universo de residentes e critérios de entrada, saída e retenção, com chaves estratificadas em paralelo. |
| R0243 | V34-SIM-balanco_demografico | DESAGREGA | V34-SIM-balanco_anual | CONFIRMADA | Mesmo universo de residentes e critérios de entrada, saída e retenção, com chaves estratificadas em paralelo. |
| R0244 | V34-SIM-pares_mensal | DESAGREGA | V34-SIM-pares_anual | CONFIRMADA | Mesmo conjunto de pares original/final, restringido à presença de I50 em qualquer das duas causas, com recortes independentes. |
| R0245 | V34-SIM-pares_territorial | DESAGREGA | V34-SIM-pares_anual | CONFIRMADA | Mesmo conjunto de pares original/final, restringido à presença de I50 em qualquer das duas causas, com recortes independentes. |
| R0246 | V34-SIM-pares_sexo_idade | DESAGREGA | V34-SIM-pares_anual | CONFIRMADA | Mesmo conjunto de pares original/final, restringido à presença de I50 em qualquer das duas causas, com recortes independentes. |
| R0247 | V34-SIM-destinos | AGREGA | V34-SIM-pares_anual | CONFIRMADA | Seleciona I50 como causa original, agrega por ano e código final e divide pelos originais do ano. |
| R0248 | V34-SIM-I50_original_final | DERIVADO_DE | V34-SIM-balanco_mensal | CONFIRMADA | O painel mensal seleciona 2022–2024 e as contagens de causa original/final. |
| R0249 | V34-SIM-I50_original_final | DERIVADO_DE | V34-SIM-balanco_anual | CONFIRMADA | O painel anual desenha as duas margens de causa a partir de balanco_anual. |
