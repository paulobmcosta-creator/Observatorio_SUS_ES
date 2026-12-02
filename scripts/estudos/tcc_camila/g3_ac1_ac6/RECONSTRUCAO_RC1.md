# Reconstrução da candidata desde fontes oficiais

Execute o pipeline a partir de um checkout limpo, com Python 3.12 e as [dependências fixadas](../../../../config/estudos/requirements-reproducao-camila.txt). O teste integral usou Windows, 4 CPUs lógicas, cerca de 8 GB de memória, NumPy 1.26.4, pyreaddbc 2.0.4, pandas 2.2.3 e DuckDB 1.4.2. Reserve cerca de 11 GB para originais e espaço adicional para dados de trabalho, descompressão, resultados e temporários. O manifesto de fontes tem os 3.697 objetos e o volume exato por arquivo.

Na pasta deste script, use um workspace privado, fora do checkout. O cache pode conter os arquivos com os nomes do manifesto em um único diretório. Para usar uma custódia hierárquica, o CSV opcional `--mapa-cache` tem colunas `arquivo,caminho`. O mapa permanece local. A opção `--baixar-faltantes` consulta o FTP oficial para os arquivos ausentes. Os arquivos de edição divergente ficam segregados e o pipeline informa a divergência antes de processá-los. Navegação e processamento por cache requerem apenas as fontes oficiais verificadas e os scripts versionados.

O FTP passou a oferecer uma edição diferente de TAB_CNES.zip. Quando o auxiliar histórico estiver ausente, use --tab-cnes-equivalente para aceitar somente a edição alternativa pinada. O pipeline exige os bytes exatos de CNV/BR_municip.cnv e registra os hashes das duas edições. No cache manual, coloque a edição alternativa em tab_cnes_equivalente/TAB_CNES.zip. O teste verificou identidade dos dois domínios territoriais produzidos. Para os RD e SIGTAP, divergência de edição exige avaliação por arquivo.

```text
python reconstruir_fontes.py WORKSPACE_PRIVADO --cache CACHE_OFICIAL --fase preparar
python reconstruir_fontes.py WORKSPACE_PRIVADO --cache CACHE_OFICIAL --fase piloto --workers 3
python reconstruir_fontes.py WORKSPACE_PRIVADO --cache CACHE_OFICIAL --fase integral --workers 4
python reconstruir_fontes.py WORKSPACE_PRIVADO --cache CACHE_OFICIAL --fase validar
python gerar_derivados.py WORKSPACE_PRIVADO SAIDA_PRIVADA_DERIVADOS
python produtos_rc1.py WORKSPACE_PRIVADO SAIDA_PRIVADA_DERIVADOS SAIDA_PUBLICA_COMPARACAO
```

`--ano 2014` restringe a execução nacional a um lote anual. A repetição do comando integral verifica e reutiliza recibos e hashes. Sempre execute validar com as 3.564 partições completas da mesma identidade de código, catálogo e PDR. O piloto de 81 partições usa o mesmo descompressor com dois leitores. O SQL nacional reconstrói as margens a partir da projeção privada. Os 42 controles dos derivados reagrupam as saídas reconstruídas. O modo de entrada ZIP do G3 continua disponível para contraprova da edição histórica.

Os dados finos intermediários são restritos, inclusive após a reprodução. As figuras do G3.1 podem ser recriadas a partir das tabelas públicas com `python figuras.py DIRETORIO_DE_PRODUTOS`. Os CSVs desta candidata usam UTF-8 e LF. Use códigos e competências como texto e compare contagens integralmente. Para percentuais de saídas derivadas, adote erro absoluto máximo de 1e-12 ponto percentual em outra biblioteca antes de verificar as séries. O controle não substitui a validação de denominadores, zeros e ausentes.

[Manifestos e contraprovas](../../../../resultados_publicos/tcc_camila/complementacao_hospitalar_G3/reproducao_rc1/README.md).