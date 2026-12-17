# Data Discovery e OLAP

A camada Gold permite análise de indicadores por diferentes eixos e níveis de agregação.

| Operação | Implementação | Resultado de exemplo |
|---|---|---|
| KPI global | SQL agregação | [01](../examples/run/olap/query_01.csv) |
| Drill-down | ano, trimestre, mês | [02](../examples/run/olap/query_02.csv) |
| Slice | trimestre 1 | [03](../examples/run/olap/query_03.csv) |
| Dice | campus × curso | [04](../examples/run/olap/query_04.csv) |
| Roll-up SQLite | agregações UNION ALL | [05](../examples/run/olap/query_05.csv) |
| Ranking | DENSE_RANK por campus | [06](../examples/run/olap/query_06.csv) |
| Saldo | agregação por mês | [07](../examples/run/olap/query_07.csv) |
| Spark rollup nativo | campus → curso | [Spark](../examples/run/olap/spark_rollup.csv) |
| Spark cube nativo | campus × mês | [Spark](../examples/run/olap/spark_cube.csv) |

Os resultados Spark usam grouping_id: 0 é detalhe; 1/2 indicam subtotais de acordo com a dimensão agrupada; 3 é total global. As células vazias dos subtotais não são chaves de dimensão ausentes. O dashboard materializa cubo de mês, campus, curso e canal, com medidas aditivas e taxas derivadas após filtros.

É possível abrir diretamente o SQLite com DB Browser, DBeaver ou Python. Execute as consultas em [analytics.sql](../sql/analytics.sql).
