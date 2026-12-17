# Relatório de qualidade — execução real

Pipeline executado com Python 3.12.16, Java 21, PySpark 4.1.0 e configuração local[2].

| Métrica | Resultado |
|---|---:|
| Linhas de entrada Bronze | 4.809 |
| Duplicatas exatas removidas | 3 |
| Linhas distintas | 4.806 |
| Registros rejeitados (quarentena) | 6 |
| Inscrições válidas no DW | 4.800 |
| Células do cubo de dashboard | 864 |
| Consultas SQL executadas | 7 |
| ROLLUP e CUBE nativos do Spark | 2/2 |
| Testes automatizados | 22/22 |
| Integridade SQLite e referencial | OK |

Reconciliação de volume: 4.809 = 3 + 6 + 4.800. A base é gerada sinteticamente e os erros são injetados de propósito. As taxas observadas não representam uma instituição ou um benchmark externo.

## KPIs da execução

| Indicador | Valor simulado |
|---|---:|
| Matrículas | 2.989 |
| Ativos | 2.645 |
| Evadidos | 344 |
| Conversão | 62,27% |
| Evasão | 11,51% |
| Faturado | R$ 6.890.700,00 |
| Recebido | R$ 5.253.120,00 |
| Saldo a receber | R$ 1.637.580,00 |

Evidências: [quality.json](../examples/run/quality.json), [test-results.txt](../examples/test-results.txt), [quarentena](../examples/run/rejected.csv), [resumo executivo](../examples/run/olap/query_01.csv). A saída Parquet contém arquivos produzidos pelo Spark. A exportação cobre o modelo dimensional e a visão integrada.

Os 22 testes verificam determinismo do gerador, calendário, reconciliação, integridade, estados, valores, rejeições, grão, dimensões, saídas SQL e Spark, formato Parquet, consistência de exportações e cubo, e presença do certificado redigido. A sintaxe JavaScript também foi validada. Docker e GitHub Actions foram configurados, mas não executados. Power BI/Tableau: guias e fórmulas, sem execução nas ferramentas proprietárias. Tempo observado registrado em quality.json, não uma medição comparativa de escalabilidade.

## Interface
Cinco verificações automatizadas do JavaScript em DOM simulado passaram ([resultado](../examples/dashboard-test-results.txt)): renderização dos totais, oito cartões, doze meses, filtro de campus e restauração dos filtros. A captura em navegador real não foi possível porque Chromium disponível no PATH não tinha binário funcional e o download falhou. O [relatório visual](assets/relatorio-executivo.png) foi renderizado a partir das saídas CSV reais com Matplotlib; não é screenshot do dashboard.
