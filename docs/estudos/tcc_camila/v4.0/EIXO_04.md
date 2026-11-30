# Capacidade instalada e oferta cadastrada

[Visão dos seis eixos](README.md) · [Tabela de relações](RELACOES_PRODUTOS.csv)

| Relação | Origem | Vínculo | Destino | Evidência | Leitura |
|---|---|---|---|---|---|
| R0003 | BASE-T10 | DERIVADO_DE | BASE-T05 | CONFIRMADA | Óbitos por ocorrência, AIHs por processamento, oferta por cadastro e PA por competência de produção. ES sem Norte disponível no SIM e SIH. |
| R0015 | BASE-F11 | DERIVADO_DE | BASE-T05 | CONFIRMADA | SR 116 com classificação histórica válida. Média dos estoques mensais de CNES distintos. |
| R0016 | BASE-F12 | DERIVADO_DE | BASE-T05 | CONFIRMADA | Média mensal dos estoques cadastrados. Consulte o número de competências válidas. |
| R0017 | BASE-F13 | DERIVADO_DE | BASE-T05 | CONFIRMADA | Média mensal dos estoques cadastrados. Consulte o número de competências válidas. |
| R0018 | BASE-F14 | DERIVADO_DE | BASE-T05 | CONFIRMADA | Média mensal dos estoques cadastrados. Consulte o número de competências válidas. |
| R0019 | BASE-F15 | DERIVADO_DE | BASE-T05 | CONFIRMADA | Média mensal dos estoques cadastrados. Consulte o número de competências válidas. |
| R0020 | BASE-F16 | DERIVADO_DE | BASE-T05 | CONFIRMADA | Média mensal dos estoques cadastrados. Consulte o número de competências válidas. |
| R0021 | BASE-F17 | DERIVADO_DE | BASE-T05 | CONFIRMADA | Média mensal dos estoques cadastrados. Consulte o número de competências válidas. A expressão equipes ativas indica vigência cadastral ao fim da competência. |
| R0027 | BASE-F23 | DERIVADO_DE | INS-F23 | CONFIRMADA | participacao_producao.csv.gz + catálogo classe A; CNES distintos com quantidade positiva por região/ano. |
| R0035 | BASE-T20 | DERIVADO_DE | BASE-T23 | CONFIRMADA | SIM e SIH residuais. CNES e PA em estabelecimentos localizados. |
| R0037 | BASE-T29 | DERIVADO_DE | BASE-T23 | CONFIRMADA | Regionalização PDR/ES. Oferta e produção no comparador estrito. Linha residual preservada no SIM e SIH. |
| R0044 | BASE-F29 | DERIVADO_DE | BASE-T23 | CONFIRMADA | Leitos, equipamentos e vínculos são unidades distintas. O cadastro descreve o estoque declarado. |
| R0049 | BASE-F34 | DERIVADO_DE | BASE-T23 | CONFIRMADA | Média dos 12 estoques mensais. As unidades do numerador estão indicadas nos painéis. |
| R0050 | BASE-M02 | DERIVADO_DE | BASE-T23 | CONFIRMADA | Leitos LT_32_QT_SUS; média mensal de 2024 por 100 mil; quatro geometrias regionais dissolvidas da malha IBGE e T08. |
| R0057 | BASE-M02 | DEPENDENCIA_METODOLOGICA | MET-PDR | CONFIRMADA | Recorte ou comparação pelas quatro regiões de saúde e atribuição geográfica documentada. |
| R0085 | GITHUB-FIG-V01 | DERIVADO_DE | GITHUB-DADOS-particoes_es | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0086 | GITHUB-FIG-V02 | DERIVADO_DE | GITHUB-DADOS-particoes_es | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0087 | GITHUB-FIG-V03 | DERIVADO_DE | GITHUB-DADOS-particoes_es | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0088 | GITHUB-FIG-serie_sr116 | DERIVADO_DE | GITHUB-DADOS-sr116_temporal_es | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0095 | GITHUB-DADOS-resumo_intersecoes | DERIVADO_DE | GITHUB-DADOS-particoes_es | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0106 | BASE-F29-PNG | REPRESENTACAO_DE | BASE-F29-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0107 | BASE-F29-SVG | DERIVADO_DE | BASE-F29-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0116 | BASE-F34-PNG | REPRESENTACAO_DE | BASE-F34-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0117 | BASE-F34-SVG | DERIVADO_DE | BASE-F34-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0120 | BASE-F11-PNG | REPRESENTACAO_DE | BASE-F11-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0121 | BASE-F11-SVG | DERIVADO_DE | BASE-F11-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0122 | BASE-F12-PNG | REPRESENTACAO_DE | BASE-F12-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0123 | BASE-F12-SVG | DERIVADO_DE | BASE-F12-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0124 | BASE-F13-PNG | REPRESENTACAO_DE | BASE-F13-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0125 | BASE-F13-SVG | DERIVADO_DE | BASE-F13-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0126 | BASE-F14-PNG | REPRESENTACAO_DE | BASE-F14-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0127 | BASE-F14-SVG | DERIVADO_DE | BASE-F14-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0128 | BASE-F15-PNG | REPRESENTACAO_DE | BASE-F15-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0129 | BASE-F15-SVG | DERIVADO_DE | BASE-F15-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0130 | BASE-F16-PNG | REPRESENTACAO_DE | BASE-F16-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0131 | BASE-F16-SVG | DERIVADO_DE | BASE-F16-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0132 | BASE-F17-PNG | REPRESENTACAO_DE | BASE-F17-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0133 | BASE-F17-SVG | DERIVADO_DE | BASE-F17-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0144 | BASE-F23-PNG | REPRESENTACAO_DE | BASE-F23-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0145 | BASE-F23-SVG | DERIVADO_DE | BASE-F23-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0166 | BASE-M02-PNG | REPRESENTACAO_DE | BASE-M02-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0167 | BASE-M02-SVG | DERIVADO_DE | BASE-M02-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0209 | BASE-F29 | COMPLEMENTA | BASE-F34 | CONFIRMADA | Média e estoque de dezembro no ES versus densidade regional média por população anual. |
| R0210 | BASE-T13 | REDUNDANTE_COM | BASE-T14 | PROVÁVEL | Ambas descrevem leitos de dezembro, mas comparar dimensões e fonte antes de tratar como repetição substantiva. |
| R0218 | BASE-T23 | TRANSVERSAL_A | BASE-T22 | CONFIRMADA | Capacidade cadastrada e produção localizada respondem a oferta e utilização observada, sem medida de funcionamento diário. |
| R0219 | BASE-T28 | TRANSVERSAL_A | BASE-T23 | CONFIRMADA | Fluxo hospitalar por origem/destino pode ser lido ao lado do estoque da região prestadora; não estabelece causalidade. |
