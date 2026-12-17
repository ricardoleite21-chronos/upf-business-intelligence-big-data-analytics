# Power BI Desktop — roteiro de reprodução

Materiais de implementação, não um arquivo PBIX previamente executado. Use os cinco CSV de [examples/run/exports](../../examples/run/exports) (ou gere novos com o pipeline).

1. Em **Obter dados > Texto/CSV**, importe fact_application e dim_date, dim_campus, dim_course, dim_channel. Use UTF-8 e delimitador vírgula. Mantenha identificadores e centavos como inteiros, application_id como texto e date_iso como data.
2. No modelo, relacione `dim_date[date_key]`, `dim_campus[campus_id]`, `dim_course[course_id]`, `dim_channel[channel_id]` às respectivas chaves de fact_application (1:N, filtro unidirecional dimensão → fato). Marque dim_date como tabela de data usando date_iso; não crie relacionamento alternativo com application_date.
3. Crie individualmente as medidas em [measures.dax](measures.dax). Formate porcentagens como percentual e valores monetários como BRL. Não some taxas.
4. No painel executivo, configure segmentadores por campus, curso, canal e mês; cartões de inscrições, matrículas, conversão, evasão, ativos, faturado, recebido e saldo.
5. Crie visual de barras por curso, colunas de matrículas por mês e matriz campus/curso com medidas; drill-down ano → trimestre → mês. Faturamento está associado à coorte, não à data de pagamento.
6. Sem filtros, compare com [resultado SQL de referência](../../examples/run/olap/query_01.csv). Ao publicar, limite-se a dados sintéticos.

**Validação:** as expressões e o modelo foram documentados; Power BI Desktop e arquivo PBIX não foram executados/criados neste ambiente. O dashboard HTML independente demonstra os indicadores efetivamente calculados.

Referência: [Microsoft Learn — esquema em estrela](https://learn.microsoft.com/pt-br/power-bi/guidance/star-schema).
