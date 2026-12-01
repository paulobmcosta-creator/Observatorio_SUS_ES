# Dicionário dos produtos hospitalares G3-A

**População e calendário.** SIH/SUS, arquivos mensais RD de janeiro de 2014 a dezembro de 2024 nas 27 UFs. A observação é um registro ativo de AIH principal, `IDENT=1`, com `PROC_REA` elegível no SIGTAP da competência de processamento. O diagnóstico principal é um controle. A data de admissão é um eixo de comparação. A série se refere aos registros processados até o último movimento da janela.

| Produto | Chave e unidade | Leitura |
|---|---|---|
| AC-BASE-01 catálogo mensal, compatibilidades e status clínico | Competência e código como texto | Vigência, nome, finalidade, complexidade, modalidade, instrumento e proveniência. O arquivo de status clínico atualiza a leitura dos rótulos. A tabela de compatibilidades inclui o temporário excluído como controle. |
| AC-BASE-02 | Ano de processamento, família, Região de Saúde e complexidade | AIHs localizadas. A projeção pública de AC-BASE-02 inclui todos os atendimentos no ES. A perspectiva de residentes fora do ES está em AC-BASE-03. |
| AC-BASE-03 | Ano de processamento, família, região de origem e destino | AIHs da união de residentes e atendidas no ES. As duas perspectivas compartilham as internações de residentes atendidos no ES. |
| AC por código e competência | Uma linha por código e ano | Contagem da união por código e ano. Células sem competência elegível no ano ficam vazias. A vigência mensal é verificável no catálogo. |
| AC-T01 | Ano de processamento e família | Residentes do ES em todo o país, atendidas no ES de qualquer origem, interseção, união, evasão, atração e origem ignorada. |
| AC-T02 e AC-T03 | Ano, família e Região de Saúde | Produção localizada por atendimento e utilização por residência, respectivamente. Incluem o residual `ES_SEM_REGIAO`. |
| AC-T04 | Ano, família e quatro regiões | Retenção, evasão e atração. Os numeradores distinguem outra região do ES e outra UF. Os denominadores totais e os de origem ou destino comparável aparecem em colunas próprias. |
| AC-T05 | Ano, família e destino fora da Região Norte | Destinos regionais, agregado Outra UF e destino do ES sem região conhecida. Inclui o denominador de todas as AIHs de residentes do Norte e o das saídas com destino conhecido. |
| AC-OD regional anual | Ano, família, região de origem e região de destino ou outra UF | Contagens para reconstruir fluxos e denominadores. |
| AC contraste Norte e demais | Ano, família e território | Norte versus Central, Metropolitana e Sul somadas. A seleção usa apenas as regiões identificadas na perspectiva correspondente. |
| AC sensibilidade de complexidade | Ano, família e perspectiva | Compara a série clínica principal e sua parcela de complexidade administrativa alta (3). |
| AC-S01–07 | Código e competência no catálogo, ano e regiões nos produtos assistenciais | Contrasta listas integrais, estratos e sensibilidades AC5/AC6. Consulte o índice de derivados. |
| AC-F01 a F03 | CSV subjacente, PNG e SVG | Evolução das duas perspectivas, distribuição regional e destinos dos residentes do Norte. Cada figura indica período e base de cálculo. |

## Famílias

| Família | Regra operacional | Alcance |
|---|---|---|
| AC1 | Forma 04.06.03 vigente, com modalidade hospitalar 02 e instrumento AIH principal 03 | Cardiologia intervencionista no RD. |
| AC2 | Seis códigos de angioplastia coronariana e em enxerto | Subconjunto de AC1. |
| AC3 | Quatro códigos de revascularização miocárdica | Com ou sem circulação extracorpórea. |
| AC4 | Sete procedimentos selecionados de implante de marcapasso permanente | AC4-A homologada em 01/12/2026. O código 0406010617 teve contribuição zero na união ES. A relação com a implantação ao longo da vida da pessoa fica fora deste estimando. 0406010684 é temporário e fica fora da lista. |
| AC5 | Dezenove procedimentos selecionados de cirurgia arterial aberta | Rótulo descritivo por lista. A finalidade de 0406020302 diverge do título até junho de 2016 e posteriormente abrange trauma. |
| AC6 | Quatorze procedimentos vasculares endovasculares selecionados | Rótulo descritivo por lista. Seis códigos admitem procedimentos em artérias ou veias. |

`UNIAO_SEM_DUPLICACAO` conta a linha selecionada uma vez, mesmo quando seu código pertence a AC1 e AC2. `AC1_SEM_AC2` permite decompor AC1. A união remove a sobreposição entre famílias. A auditoria de números repetidos de autorização tem finalidade diferente e aparece em AC-QA.

## Fluxos e denominadores

A retenção regional divide as AIHs dos residentes atendidos na própria região pelas AIHs dos residentes. A evasão usa o mesmo universo e conta os residentes atendidos em outra região do ES ou fora do estado. A atração divide os atendimentos recebidos de outra região ou UF pelas AIHs atendidas na região. As colunas de comparabilidade retiram do denominador apenas os registros cuja origem ou destino é insuficiente para aquele contraste. Um denominador nulo produz percentual vazio. A unidade de contagem limita inferências sobre pacientes únicos, procedimentos adicionais, acesso populacional, regulação e causalidade.

A origem municipal exige chave válida da tabela nacional. As chaves oficiais de município ignorado podem preservar a UF. O destino usa a UF do DBC como referência e exige compatibilidade municipal para atribuir a região. Em território capixaba, a regionalização é a do PDR/ES 2024 fixada retrospectivamente. O código de Boa Esperança do Norte, instalado em 2025, fica além da série. [IBGE, ficha de Boa Esperança do Norte](https://www.ibge.gov.br/cidades-e-estados/mt/boa-esperanca-do-norte.html).

As contagens são adequadas à descrição da produção hospitalar registrada por procedimento principal e dos deslocamentos observados. Investigar atos adicionais demandaria o componente SP e uma nova regra de contagem. O mandato não requer taxas populacionais, estratificação etária ou inferência sobre beneficiários individuais.
Atualização de 01/12/2026. AC4-A, AC5-A e AC6-A sucedem a leitura clínica histórica. As mudanças de granularidade pública estão em [revisão de divulgação](DIVULGACAO.md).
