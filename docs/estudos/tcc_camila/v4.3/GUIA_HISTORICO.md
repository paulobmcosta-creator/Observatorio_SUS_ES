# Reprodução histórica 2014–2024

1. Faça checkout da branch do estudo e confira o catálogo, o commit e o manifesto da edição.
2. Prepare a configuração por papel a partir do exemplo. Aponte os papéis para diretórios certificados da custódia. Para restauração a partir do ZIP de auditoria v4.2, as entradas CP02/RD_recibos devem ser mapeadas em CP02/RD no diretório restaurado. Valide o manifesto antes de usar os arquivos.
3. Execute o orquestrador em dois diretórios novos. Use o Rscript da instalação dedicada.

~~~
python scripts/estudos/tcc_camila/v43/reproduzir_estudo.py --modo historico --config papeis.local.json --saida /destino/exec-A --rscript /caminho/Rscript
python scripts/estudos/tcc_camila/v43/reproduzir_estudo.py --modo historico --config papeis.local.json --saida /destino/exec-B --rscript /caminho/Rscript
~~~

A execução por etapas usa --etapas tabular,visual,complementos,aberto,estatistica. O subpercurso sobreposicoes verifica o recibo do pertencimento antes de recalcular as interseções. Saídas parciais com arquivos já criados devem ser preservadas e as repetições iniciadas em um diretório de saída dedicado. A matriz de auditoria aceita diretórios acadêmicos separados dos demais blocos.

As projeções restritas do RD de atendimento no ES e dos movimentos PA históricos podem ser regeneradas com scripts/estudos/tcc_camila/v34/projetar.py. Configure o catálogo clínico, os inventários de RD e PA e as raízes dos DBCs. Use os três recortes RD, PA e 2025, com destino operacional isolado. Confira tamanho, SHA-256 e as saídas de cada recibo. A releitura nacional do RD consta da auditoria v4.2. O adaptador v4.3.2 está documentado no [guia de releitura RD certificada](RELEITURA_RD_CERTIFICADA.md). Diferencie os 132 arquivos RD/ES usado na integração de prestadores e o universo nacional de 3.564 partições utilizado nos fluxos de residentes.

Para a auditoria, execute auditar_acervo.py com --escopo, --custodia, --raiz, --exec-a, --exec-b, --aca-a, --aca-b e --saida. Os argumentos de execução apontam para as pastas que contêm as saídas. A planilha e o CSV final unem caminho, fonte, gerador, nível e evidência.

O segundo operador deverá conferir o manifesto, preparar sua própria instalação, registrar logs e recibos e justificar diferenças de versão, ambiente e cobertura. O ensaio por outro operador é uma atividade distinta das duas execuções locais automatizadas.
