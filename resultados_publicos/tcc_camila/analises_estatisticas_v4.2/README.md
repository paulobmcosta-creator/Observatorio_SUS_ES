# Experimentação estatística v4.2 · publicação v4.3.2

**Situação acadêmica: exploratória.** As análises foram executadas na v4.2 em 30 de novembro de 2026 para avaliar métodos, pressupostos e sensibilidades. A divulgação em v4.3.2 disponibiliza todos os 92 registros de estimativa e seleção e as 58 combinações de método e recorte documentadas. A decisão de incorporação ao TCC cabe à orientação acadêmica.

| Conteúdo | Arquivo |
|---|---|
| Estimativas, intervalos condicionais, valores-p e estado da execução | [Resultados](RESULTADOS_MODELOS.csv) |
| Comparação metodológica e universo de modelos | [Comparativo](COMPARACAO_METODOS.csv), [inventário de modelos](INVENTARIO_MODELOS.csv) |
| Pressupostos avaliados e variações das especificações | [Diagnósticos](DIAGNOSTICOS_MODELOS.csv), [sensibilidades](ANALISES_SENSIBILIDADE.csv), [Holm](MULTIPLICIDADE_KENDALL.csv) |
| Decomposição por idade conhecida | [Componentes por faixa](KITAGAWA_ESTRATOS_v4.3.2.csv), [contraprova por faixa](CONTRAPROVA_KITAGAWA_ESTRATOS.csv) |
| Fluxos anuais por Região de Saúde | [Fluxos descritivos](FLUXOS_DESCRITIVOS.csv) |
| Rastreabilidade e contraprovas | [Insumos canônicos](ENTRADAS_MODELOS.csv), [unidades](INVENTARIO_UNIDADES.csv), [36 contraprovas](CONTRAPROVAS_INDEPENDENTES.csv), [manifesto](MANIFESTO_PUBLICO.csv) |
| Figuras da experimentação | [Contrastes](figuras/contrastes_exploratorios.svg), [componentes de Kitagawa](figuras/kitagawa_idade_conhecida.svg) |

## Unidades e recortes

O SIM usa óbitos circulatórios não fetais de residentes, por ano de ocorrência e causa básica final. O SIH usa AIHs principais com diagnóstico circulatório, por ano de processamento e residência, com cobertura nacional dos destinos. Uma pessoa pode ter várias AIHs. Os territórios usam o PDR/ES 2024. Os estratos usam idades quinquenais até 80+ e populações correspondentes ao ano, à região, ao sexo e à idade conforme o modelo. Os oito agregados homologados e os pesos censitários têm identificação e hash na tabela de insumos canônicos. Consulte o [dicionário](../../../docs/estudos/tcc_camila/v4.2/DICIONARIO_VARIAVEIS_E_UNIDADES.csv), a [viabilidade](../../../docs/estudos/tcc_camila/v4.2/VIABILIDADE_ESTATISTICA.csv) e o [plano de análise](../../../docs/estudos/tcc_camila/v4.2/PLANO_ANALISES_E_HIPOTESES.md).

## Como ler os métodos

- **Contagens.** Poisson usa o log da população como offset, com idade e região. Quasi-Poisson ajusta a variância à dispersão e a binomial negativa usa uma relação quadrática entre média e variância. Os diagnósticos registram dispersão de Pearson, autocorrelação residual e influência de Cook quando aplicáveis. A dependência entre células ao longo do tempo limita a inferência nominal.
- **Taxas padronizadas.** Os contrastes de 2014 e 2024 usam Norte e as demais regiões conhecidas como áreas disjuntas. Os pesos do Brasil/Censo 2022 são a referência principal. Brasil/Censo 2010 é análise de sensibilidade. Fay–Feuer condiciona a incerteza a populações fixas e contagens Poisson independentes por idade. A diferença e a razão usam intervalos marginais de 97,5% com projeção de Bonferroni. Uma comparação Norte versus ES total sobrepõe populações e exigiria tratamento da covariância.
- **Tendências.** As seis séries anuais de ES e Norte têm 11 observações. A regressão linear e Theil–Sen informam inclinação descritiva. Mann–Kendall registra valores-p nominais e ajuste exploratório de Holm. Prais–Winsten usa log natural e estima AR(1), com incerteza condicional ao rho. A segmentação em grade testa um nó exploratório. Os cenários excluem 2020–2021 e omitem anos individualmente conforme o método. O inventário informa instabilidade e ajustes não realizados.
- **Kitagawa.** O cálculo usa óbitos de idade conhecida e populações observadas. Composição etária e taxas específicas somam a diferença bruta no mesmo universo. O ajuste v4.3.2 associa cada valor à sua faixa etária. As contribuições calculadas, os totais e os gráficos foram preservados. Veja a [nota de correção](../../../docs/estudos/tcc_camila/v4.3/controles_v4.3.2/CORRECAO_EXPORTACAO_KITAGAWA.md).
- **Fluxos.** Retenção e evasão usam AIHs de residentes. A atração usa AIHs por atendimento. HHI resume a concentração territorial dos destinos no conjunto de residentes. As 44 linhas região–ano têm caráter descritivo.

As análises conservam os limites do SIM 2024, da comparabilidade de I50, das contagens em estratos pequenos e das séries curtas. A interpretação causal e a escolha dos resultados que integrarão o TCC permanecem fora desta edição.

## Reexecução a partir dos agregados públicos

Use Python 3.12, pandas, NumPy, Matplotlib e R com MASS. Consulte as [versões verificadas](../../../scripts/estudos/tcc_camila/v43/requirements-windows.txt). Execute a partir da raiz do checkout, em destino externo. No Windows com o R portátil testado, use caminho de saída ASCII e localidade Português Brasil UTF-8.

~~~
python scripts/estudos/tcc_camila/v42/preparar_insumos.py --saida /destino/stats
Rscript --vanilla scripts/estudos/tcc_camila/v42/modelos.R /destino/stats --kitagawa-v432
python scripts/estudos/tcc_camila/v42/contraprovar_experimento.py --insumos /destino/stats --saida /destino/contraprovas
python scripts/estudos/tcc_camila/v42/verificar_publicacao_estatistica.py --execucao-r /destino/stats --contraprovas /destino/contraprovas
~~~

A reexecução reconstrói os insumos intermediários a partir das tabelas declaradas. A conferência dos arquivos públicos pode ser feita com o último script sem argumentos. Os ZIPs de auditoria, planilhas completas e arquivos brutos seguem em custódia. Consulte [fontes e condições de reutilização](../../../docs/estudos/tcc_camila/FONTES_E_DIREITOS.md). Esta edição distribui somente tabelas e figuras produzidas pelo projeto a partir de agregados públicos, com atribuição às fontes. Permanecem aplicáveis as condições registradas para dados e materiais de terceiros.
