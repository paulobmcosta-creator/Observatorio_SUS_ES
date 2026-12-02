# Reconstrução G3.1 e proposta científica v4.4.0-rc.1

A referência candidata reúne a reconstrução nacional de janeiro de 2014 a dezembro de 2024. Os originais identificados no [manifesto de fontes](G31_MANIFESTO_FONTES.csv) são as 3.564 partições RD, as 132 edições SIGTAP e o auxiliar de territorialização. Cada registro de manifesto fixa nome, tamanho, SHA-256 e URL oficial. A metodologia preserva as listas AC1–AC6, a precedência das homologações AC4-A a AC6-A e a série principal de G3.

## Produtos adicionais

- [União estadual por procedimento e competência](AC_uniao_codigo_competencia.csv), com 60 códigos e 132 meses. A coluna `aih_uniao` fica vazia fora da vigência. Zero denota ausência observada em competência integralmente coberta para código elegível. As famílias preservam a sobreposição AC1/AC2.
- [Derivados AC5/AC6 mensais](AC-S02_uniao_mensal.csv), com a união estadual de cada estrato. As perspectivas anuais e acumuladas continuam nos [derivados](../derivados/README.md). Os recortes complementares compartilham registros com as listas principais.
- [Comparação científica](G31_REGRESSAO_CIENTIFICA.csv), [contraprovas](G31_CONTRAPROVAS.csv), [figuras](G31_FIGURAS_REGRESSAO.csv), [manifesto de saídas](SHA256.csv) e [revisão de divulgação](DIVULGACAO_RC1.md).

A descrição da unidade e dos fluxos está no [dicionário](../DICIONARIO_AC.md). O pipeline usa a competência de processamento, AIH principal e procedimento realizado. As quatro Regiões de Saúde seguem o PDR/ES 2024 retrospectivo. As séries anteriores de SIH por diagnóstico conservam seu estimando. A dimensão SP corresponde a um universo distinto.

[Instruções de reconstrução](../../../../scripts/estudos/tcc_camila/g3_ac1_ac6/RECONSTRUCAO_RC1.md) · [Homologações de G3.1](../../../../docs/estudos/tcc_camila/G31_DELIBERACOES_C.md) · [Distribuição oficial RD](https://dadosabertos.saude.gov.br/dataset/sih_producao_hospitalar) · [Distribuição oficial SIGTAP](https://wiki.datasus.gov.br/sigtap/index.php/Download).