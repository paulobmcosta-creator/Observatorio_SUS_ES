# Produção ambulatorial e alta complexidade

[Visão dos seis eixos](README.md) · [Tabela de relações](RELACOES_PRODUTOS.csv)

| Relação | Origem | Vínculo | Destino | Evidência | Leitura |
|---|---|---|---|---|---|
| R0004 | BASE-T10 | DERIVADO_DE | BASE-T07 | CONFIRMADA | Óbitos por ocorrência, AIHs por processamento, oferta por cadastro e PA por competência de produção. ES sem Norte disponível no SIM e SIH. |
| R0022 | BASE-F18 | DERIVADO_DE | BASE-T07 | CONFIRMADA | Produção em PA_CMP observada nos movimentos até dez/2024. Os meses finais podem receber lançamentos posteriores. |
| R0023 | BASE-F19 | DERIVADO_DE | BASE-T07 | CONFIRMADA | Produção em PA_CMP observada nos movimentos até dez/2024. Os meses finais podem receber lançamentos posteriores. |
| R0024 | BASE-F20 | DERIVADO_DE | BASE-T07 | CONFIRMADA | Produção em PA_CMP observada nos movimentos até dez/2024. Os meses finais podem receber lançamentos posteriores. |
| R0025 | BASE-F21 | DERIVADO_DE | BASE-T07 | CONFIRMADA | Produção em PA_CMP observada nos movimentos até dez/2024. Os meses finais podem receber lançamentos posteriores. |
| R0026 | BASE-F22 | DERIVADO_DE | BASE-T06 | CONFIRMADA | Produção em PA_CMP observada nos movimentos até dez/2024. Os meses finais podem receber lançamentos posteriores. |
| R0030 | BASE-M03 | DEPENDENCIA_METODOLOGICA | BASE-T12 | CONFIRMADA | Exporta T12 da mesma seleção PA municipal que alimenta o mapa, mais malha IBGE; T07 é controle estadual. |
| R0034 | BASE-T20 | DERIVADO_DE | BASE-T22 | CONFIRMADA | SIM e SIH residuais. CNES e PA em estabelecimentos localizados. |
| R0036 | BASE-T29 | DERIVADO_DE | BASE-T22 | CONFIRMADA | Regionalização PDR/ES. Oferta e produção no comparador estrito. Linha residual preservada no SIM e SIH. |
| R0041 | BASE-F26 | DERIVADO_DE | BASE-T22 | CONFIRMADA | Local do prestador. O total inclui os três componentes. Cada painel tem escala própria. |
| R0042 | BASE-F27 | DERIVADO_DE | BASE-T21 | CONFIRMADA | Somente anos com 12 competências válidas. Cada código tem sua escala. |
| R0043 | BASE-F28 | DERIVADO_DE | BASE-T22 | CONFIRMADA | Numerador pelo município do prestador. Denominador de residentes em cada região. |
| R0058 | BASE-M03 | DEPENDENCIA_METODOLOGICA | MET-PDR | CONFIRMADA | Recorte ou comparação pelas quatro regiões de saúde e atribuição geográfica documentada. |
| R0083 | V341-U04 | DERIVADO_DE | V341-U04-PONTOS | CONFIRMADA | Tabela da figura e SHA-256 explícitos no índice v3.4.1. |
| R0093 | GITHUB-FIG-janelas_pa | DERIVADO_DE | GITHUB-DADOS-pa_janelas_es | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0100 | BASE-F26-PNG | REPRESENTACAO_DE | BASE-F26-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0101 | BASE-F26-SVG | DERIVADO_DE | BASE-F26-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0102 | BASE-F27-PNG | REPRESENTACAO_DE | BASE-F27-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0103 | BASE-F27-SVG | DERIVADO_DE | BASE-F27-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0104 | BASE-F28-PNG | REPRESENTACAO_DE | BASE-F28-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0105 | BASE-F28-SVG | DERIVADO_DE | BASE-F28-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0134 | BASE-F18-PNG | REPRESENTACAO_DE | BASE-F18-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0135 | BASE-F18-SVG | DERIVADO_DE | BASE-F18-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0136 | BASE-F19-PNG | REPRESENTACAO_DE | BASE-F19-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0137 | BASE-F19-SVG | DERIVADO_DE | BASE-F19-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0138 | BASE-F20-PNG | REPRESENTACAO_DE | BASE-F20-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0139 | BASE-F20-SVG | DERIVADO_DE | BASE-F20-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0140 | BASE-F21-PNG | REPRESENTACAO_DE | BASE-F21-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0141 | BASE-F21-SVG | DERIVADO_DE | BASE-F21-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0142 | BASE-F22-PNG | REPRESENTACAO_DE | BASE-F22-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0143 | BASE-F22-SVG | DERIVADO_DE | BASE-F22-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0168 | BASE-M03-PNG | REPRESENTACAO_DE | BASE-M03-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0169 | BASE-M03-SVG | DERIVADO_DE | BASE-M03-PONTOS | CONFIRMADA | A família de scripts exporta a tabela da figura e usa os mesmos pontos no gráfico. |
| R0182 | V341-U04-PNG | REPRESENTACAO_DE | V341-U04-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0184 | PUB-SIA-REGIAO | AGREGA | V34-INTEGRACAO-A_cadastro_ambulatorio | CONFIRMADA | Série regional anual; os estabelecimentos são distintos no ano, enquanto a contagem de linhas mantém natureza mensal. Totais de produção somente dentro desta tabela, sem soma entre versões A/B/C; cadastro não mede funcionamento. |
| R0187 | PUB-SIA-PA-PERFIL | AGREGA | V34-INTEGRACAO-PA_detalhe_janela_original | CONFIRMADA | Contagem de linhas do arquivo de janela original; NÃO equivale a produção ambulatorial aprovada, pois movimentos podem reapresentar registros. Utilizar as séries SIA homologadas para o indicador. |
| R0188 | PUB-SIA-RECONCILIACAO | AGREGA | V34-SIA-reconciliacao_2024_detalhada | CONFIRMADA | Soma descritiva dos incrementos em todo o Espírito Santo, sem região, clínica, código nem CNES; não representa estimativa de pessoas. |
| R0189 | PUB-SIA-RECONCILIACAO | AGREGA | V34-SIA-reconciliacao_2024_detalhada | CONFIRMADA | Agrupa o universo de linhas por região sem CNES, código ou clínica; os pequenos incrementos por região/clínica não são divulgados nesta tabela. |
| R0207 | BASE-F26 | DESAGREGA | BASE-F27 | CONFIRMADA | F27 detalha códigos clínicos selecionados; F26 mostra modalidades e soma específica. A cobertura por código pode impedir a igualdade de somas. |
| R0208 | BASE-F18 | COMPLEMENTA | BASE-F20 | CONFIRMADA | Exames específicos e Doppler vascular contextual pertencem a recortes clínicos distintos. |
| R0218 | BASE-T23 | TRANSVERSAL_A | BASE-T22 | CONFIRMADA | Capacidade cadastrada e produção localizada respondem a oferta e utilização observada, sem medida de funcionamento diário. |
| R0250 | V34-GRAF-acrescimos_2024 | DERIVADO_DE | V34-SIA-serie_2024_por_competencia | CONFIRMADA | Quantidade adicional aprovada de produção em 2024 reportada em movimentos de 2025 por mês e classe. |
