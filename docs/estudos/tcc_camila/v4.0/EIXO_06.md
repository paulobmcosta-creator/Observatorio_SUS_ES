# Integração e comparação multidimensional

[Visão dos seis eixos](README.md) · [Tabela de relações](RELACOES_PRODUTOS.csv)

| Relação | Origem | Vínculo | Destino | Evidência | Leitura |
|---|---|---|---|---|---|
| R0001 | BASE-T10 | DERIVADO_DE | BASE-B01 | CONFIRMADA | Óbitos por ocorrência, AIHs por processamento, oferta por cadastro e PA por competência de produção. ES sem Norte disponível no SIM e SIH. |
| R0002 | BASE-T10 | DERIVADO_DE | BASE-B04 | CONFIRMADA | Óbitos por ocorrência, AIHs por processamento, oferta por cadastro e PA por competência de produção. ES sem Norte disponível no SIM e SIH. |
| R0003 | BASE-T10 | DERIVADO_DE | BASE-T05 | CONFIRMADA | Óbitos por ocorrência, AIHs por processamento, oferta por cadastro e PA por competência de produção. ES sem Norte disponível no SIM e SIH. |
| R0004 | BASE-T10 | DERIVADO_DE | BASE-T07 | CONFIRMADA | Óbitos por ocorrência, AIHs por processamento, oferta por cadastro e PA por competência de produção. ES sem Norte disponível no SIM e SIH. |
| R0033 | BASE-T20 | DERIVADO_DE | BASE-T10 | CONFIRMADA | SIM e SIH residuais. CNES e PA em estabelecimentos localizados. |
| R0034 | BASE-T20 | DERIVADO_DE | BASE-T22 | CONFIRMADA | SIM e SIH residuais. CNES e PA em estabelecimentos localizados. |
| R0035 | BASE-T20 | DERIVADO_DE | BASE-T23 | CONFIRMADA | SIM e SIH residuais. CNES e PA em estabelecimentos localizados. |
| R0036 | BASE-T29 | DERIVADO_DE | BASE-T22 | CONFIRMADA | Regionalização PDR/ES. Oferta e produção no comparador estrito. Linha residual preservada no SIM e SIH. |
| R0037 | BASE-T29 | DERIVADO_DE | BASE-T23 | CONFIRMADA | Regionalização PDR/ES. Oferta e produção no comparador estrito. Linha residual preservada no SIM e SIH. |
| R0038 | BASE-T29 | DERIVADO_DE | BASE-T24 | CONFIRMADA | Regionalização PDR/ES. Oferta e produção no comparador estrito. Linha residual preservada no SIM e SIH. |
| R0039 | BASE-T29 | DERIVADO_DE | BASE-T25 | CONFIRMADA | Regionalização PDR/ES. Oferta e produção no comparador estrito. Linha residual preservada no SIM e SIH. |
| R0040 | BASE-T29 | DERIVADO_DE | BASE-T31 | CONFIRMADA | Regionalização PDR/ES. Oferta e produção no comparador estrito. Linha residual preservada no SIM e SIH. |
| R0047 | BASE-F32 | DERIVADO_DE | BASE-T29 | CONFIRMADA | Censo 2022 para mortalidade. Cada painel conserva sua unidade, tempo e critério territorial. |
| R0048 | BASE-F33 | DERIVADO_DE | BASE-T29 | CONFIRMADA | Leitura do dataframe w = T29; T31 alimenta a integração e é citada no rodapé. Três contagens de fluxo, quatro regiões. |
| R0068 | BASE-T10 | DEPENDENCIA_METODOLOGICA | MET-PESOS | CONFIRMADA | Padronização direta em pelo menos uma série ou coluna; ver classificação por produto em PADROES_ETARIOS. |
| R0069 | BASE-T20 | DEPENDENCIA_METODOLOGICA | MET-PESOS | CONFIRMADA | Padronização direta em pelo menos uma série ou coluna; ver classificação por produto em PADROES_ETARIOS. |
| R0072 | BASE-T29 | DEPENDENCIA_METODOLOGICA | MET-PESOS | CONFIRMADA | Padronização direta em pelo menos uma série ou coluna; ver classificação por produto em PADROES_ETARIOS. |
| R0074 | V341-V01 | DERIVADO_DE | V341-V01-PONTOS | CONFIRMADA | Tabela da figura e SHA-256 explícitos no índice v3.4.1. |
| R0075 | V341-V02 | DERIVADO_DE | V341-V02-PONTOS | CONFIRMADA | Tabela da figura e SHA-256 explícitos no índice v3.4.1. |
| R0076 | V341-V03 | DERIVADO_DE | V341-V03-PONTOS | CONFIRMADA | Tabela da figura e SHA-256 explícitos no índice v3.4.1. |
| R0077 | V341-E01 | DERIVADO_DE | V341-E01-PONTOS | CONFIRMADA | Tabela da figura e SHA-256 explícitos no índice v3.4.1. |
| R0078 | V341-T01 | DERIVADO_DE | V341-T01-PONTOS | CONFIRMADA | Tabela da figura e SHA-256 explícitos no índice v3.4.1. |
| R0079 | V341-T02 | DERIVADO_DE | V341-T02-PONTOS | CONFIRMADA | Tabela da figura e SHA-256 explícitos no índice v3.4.1. |
| R0080 | V341-U01 | DERIVADO_DE | V341-U01-PONTOS | CONFIRMADA | Tabela da figura e SHA-256 explícitos no índice v3.4.1. |
| R0081 | V341-U02 | DERIVADO_DE | V341-U02-PONTOS | CONFIRMADA | Tabela da figura e SHA-256 explícitos no índice v3.4.1. |
| R0082 | V341-U03 | DERIVADO_DE | V341-U03-PONTOS | CONFIRMADA | Tabela da figura e SHA-256 explícitos no índice v3.4.1. |
| R0084 | V341-T03 | DERIVADO_DE | V341-T03-PONTOS | CONFIRMADA | Tabela da figura e SHA-256 explícitos no índice v3.4.1. |
| R0085 | GITHUB-FIG-V01 | DERIVADO_DE | GITHUB-DADOS-particoes_es | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0086 | GITHUB-FIG-V02 | DERIVADO_DE | GITHUB-DADOS-particoes_es | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0087 | GITHUB-FIG-V03 | DERIVADO_DE | GITHUB-DADOS-particoes_es | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0088 | GITHUB-FIG-serie_sr116 | DERIVADO_DE | GITHUB-DADOS-sr116_temporal_es | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0089 | GITHUB-FIG-mortalidade | DERIVADO_DE | GITHUB-DADOS-t29_selecao | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0090 | GITHUB-FIG-fluxos_sih | DERIVADO_DE | GITHUB-DADOS-t29_selecao | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0091 | GITHUB-FIG-cadastro | DERIVADO_DE | GITHUB-DADOS-t29_selecao | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0093 | GITHUB-FIG-janelas_pa | DERIVADO_DE | GITHUB-DADOS-pa_janelas_es | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0094 | GITHUB-DADOS-t29_reproduzida | DERIVADO_DE | GITHUB-DADOS-t29_selecao | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0095 | GITHUB-DADOS-resumo_intersecoes | DERIVADO_DE | GITHUB-DADOS-particoes_es | CONFIRMADA | Geração declarada em produtos.py a partir da projeção selecionada. A comparação de hashes é registrada no checkpoint de reprodução. |
| R0172 | V341-E01-PNG | REPRESENTACAO_DE | V341-E01-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0173 | V341-T01-PNG | REPRESENTACAO_DE | V341-T01-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0174 | V341-T02-PNG | REPRESENTACAO_DE | V341-T02-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0175 | V341-V01-PNG | REPRESENTACAO_DE | V341-V01-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0176 | V341-V02-PNG | REPRESENTACAO_DE | V341-V02-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0177 | V341-V03-PNG | REPRESENTACAO_DE | V341-V03-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0178 | V341-T03-PNG | REPRESENTACAO_DE | V341-T03-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0179 | V341-U01-PNG | REPRESENTACAO_DE | V341-U01-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0180 | V341-U02-PNG | REPRESENTACAO_DE | V341-U02-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0181 | V341-U03-PNG | REPRESENTACAO_DE | V341-U03-SVG | CONFIRMADA | Mesma figura em dois formatos. O recibo confirma os hashes, ou o gerador exporta o mesmo objeto em SVG e PNG. |
| R0184 | PUB-SIA-REGIAO | AGREGA | V34-INTEGRACAO-A_cadastro_ambulatorio | CONFIRMADA | Série regional anual; os estabelecimentos são distintos no ano, enquanto a contagem de linhas mantém natureza mensal. Totais de produção somente dentro desta tabela, sem soma entre versões A/B/C; cadastro não mede funcionamento. |
| R0185 | PUB-SIH-REGIAO | AGREGA | V34-INTEGRACAO-B_cadastro_hospitalar | CONFIRMADA | Série regional anual; os estabelecimentos são distintos no ano, enquanto a contagem de linhas mantém natureza mensal. Totais de produção somente dentro desta tabela, sem soma entre versões A/B/C; cadastro não mede funcionamento. |
| R0186 | PUB-INTEGRACAO-REGIAO | AGREGA | V34-INTEGRACAO-C_cadastro_producao_integrada | CONFIRMADA | Série regional anual; os estabelecimentos são distintos no ano, enquanto a contagem de linhas mantém natureza mensal. Totais de produção somente dentro desta tabela, sem soma entre versões A/B/C; cadastro não mede funcionamento. |
| R0187 | PUB-SIA-PA-PERFIL | AGREGA | V34-INTEGRACAO-PA_detalhe_janela_original | CONFIRMADA | Contagem de linhas do arquivo de janela original; NÃO equivale a produção ambulatorial aprovada, pois movimentos podem reapresentar registros. Utilizar as séries SIA homologadas para o indicador. |
| R0190 | PUB-SIH-GRUPOS | AGREGA | V34-INTEGRACAO-SIH_diagnostico_admissao_residencia | CONFIRMADA | Agrupamento por ano de processamento e grupo amplo, sem CNES, CID de 4 dígitos, data de admissão ou município de residência. AIHs e não pacientes. |
| R0196 | V341-DADOS-intersecoes_anuais | AGREGA | V341-DADOS-pertencimento_anual | CONFIRMADA | Tabela homologada das interseções derivadas da matriz de estabelecimentos |
| R0197 | V341-DADOS-intersecoes_mensais | AGREGA | V341-DADOS-pertencimento_mensal | CONFIRMADA | Tabela homologada das interseções derivadas da matriz de estabelecimentos |
| R0211 | BASE-T20 | COMPLEMENTA | BASE-T29 | CONFIRMADA | T20 contraprova e amplia T10; T29 integra grupos, modalidade, fluxos e comparadores. Sobreposição parcial de taxas e estoques. |
| R0213 | V341-T01 | REDUNDANTE_COM | GITHUB-FIG-serie_sr116 | CONFIRMADA | Sobreposição ES entre coexistência anual e no mesmo mês; verificar escopo territorial adicional em T01. |
| R0214 | V341-V01 | COMPLEMENTA | V341-V02 | CONFIRMADA | A e B mudam o conjunto cadastral entre recurso composto e SR116, mantendo PA específico e AIH. |
| R0215 | V341-V02 | COMPLEMENTA | V341-V03 | CONFIRMADA | SR116 e produção cardiovascular versus universo de eletrocardiografia e ECG. |
| R0220 | V34-INTEGRACAO-C_cadastro_producao_integrada | INTEGRA | V34-INTEGRACAO-A_cadastro_ambulatorio | CONFIRMADA | Integra cadastro, PA e SIH; o painel A caracteriza o recorte ambulatorial do vínculo. |
| R0221 | V34-INTEGRACAO-C_cadastro_producao_integrada | INTEGRA | V34-INTEGRACAO-B_cadastro_hospitalar | CONFIRMADA | O painel B caracteriza o recorte hospitalar e o integrado permite cruzar cadastro e produção nos dois sistemas. |
| R0225 | V34-INTEGRACAO-D_evolucao | AGREGA | V34-INTEGRACAO-C_cadastro_producao_integrada | CONFIRMADA | Comparação de CNES entre competências consecutivas, junção externa e entrada/saída. |
| R0226 | V34-INTEGRACAO-E_territorios_anuais | AGREGA | V34-INTEGRACAO-C_cadastro_producao_integrada | CONFIRMADA | Presença em algum mês por CNES e território; participação em relação ao universo do ano. |
| R0227 | V34-INTEGRACAO-seis_medidas_anuais | AGREGA | V34-INTEGRACAO-C_cadastro_producao_integrada | CONFIRMADA | Contagens por ano e território; separa coexistência anual de coexistência em uma mesma competência. |
| R0228 | V34-INTEGRACAO-confronto_territorial | AGREGA | V34-INTEGRACAO-C_cadastro_producao_integrada | CONFIRMADA | Agrega por mês, município e região. Quantifica chaves e conflitos territoriais. |
| R0229 | V341-DADOS-cardinalidades_anuais | DERIVADO_DE | V341-DADOS-pertencimento_anual | CONFIRMADA | A rotina usa flags certificadas CNES por competência ou ano; os denominadores e regras de domínio constam do gerador. |
| R0230 | V341-DADOS-cardinalidades_mensais | DERIVADO_DE | V341-DADOS-pertencimento_mensal | CONFIRMADA | A rotina usa flags certificadas CNES por competência ou ano; os denominadores e regras de domínio constam do gerador. |
| R0231 | V341-DADOS-unioes_anuais | DERIVADO_DE | V341-DADOS-pertencimento_anual | CONFIRMADA | A rotina usa flags certificadas CNES por competência ou ano; os denominadores e regras de domínio constam do gerador. |
| R0232 | V341-DADOS-razoes_bidirecionais | DERIVADO_DE | V341-DADOS-pertencimento_mensal | CONFIRMADA | A rotina usa flags certificadas CNES por competência ou ano; os denominadores e regras de domínio constam do gerador. |
| R0233 | V341-DADOS-transicoes_de_perfil | DERIVADO_DE | V341-DADOS-pertencimento_anual | CONFIRMADA | A rotina usa flags certificadas CNES por competência ou ano; os denominadores e regras de domínio constam do gerador. |
| R0234 | V341-DADOS-entradas_saidas_dos_conjuntos | DERIVADO_DE | V341-DADOS-pertencimento_anual | CONFIRMADA | A rotina usa flags certificadas CNES por competência ou ano; os denominadores e regras de domínio constam do gerador. |
| R0235 | V341-DADOS-duracao_no_ano | DERIVADO_DE | V341-DADOS-pertencimento_mensal | CONFIRMADA | A rotina usa flags certificadas CNES por competência ou ano; os denominadores e regras de domínio constam do gerador. |
| R0236 | V341-DADOS-intersecoes_anuais | DERIVADO_DE | V341-DADOS-pertencimento_anual | CONFIRMADA | A rotina usa flags certificadas CNES por competência ou ano; os denominadores e regras de domínio constam do gerador. |
| R0237 | V341-DADOS-intersecoes_mensais | DERIVADO_DE | V341-DADOS-pertencimento_mensal | CONFIRMADA | A rotina usa flags certificadas CNES por competência ou ano; os denominadores e regras de domínio constam do gerador. |
| R0238 | V341-DADOS-intersecoes_anuais | DERIVADO_DE | V341-DADOS-pertencimento_mensal | CONFIRMADA | A presença conjunta em algum mês usa a matriz mensal como segundo insumo. |
| R0250 | V34-GRAF-acrescimos_2024 | DERIVADO_DE | V34-SIA-serie_2024_por_competencia | CONFIRMADA | Quantidade adicional aprovada de produção em 2024 reportada em movimentos de 2025 por mês e classe. |
| R0251 | V34-GRAF-ambos_por_regiao | DERIVADO_DE | V34-INTEGRACAO-seis_medidas_anuais | CONFIRMADA | Filtro nivel Região; compara ambos_no_ano por região. |
| R0252 | V34-GRAF-cadastro_producao | DERIVADO_DE | V34-INTEGRACAO-seis_medidas_anuais | CONFIRMADA | Filtro nivel ES; painéis cadastro/vínculo/recurso e PA/SIH/ambos no ano. |
| R0253 | V34-GRAF-representatividade_residencia | DERIVADO_DE | V34-SIA-residencia_por_instrumento_ano | CONFIRMADA | Janela original, classe A; grupo ano/situação dividido pela soma das quantidades do ano. |
