# Tableau — roteiro de Data Discovery

1. Abra Tableau Desktop/Public e conecte-se ao CSV [vw_application_detail.csv](../../examples/run/exports/vw_application_detail.csv). A visão contém uma linha por inscrição e dimensões desnormalizadas para exploração direta. A alternativa é conectar os cinco CSV dimensionais e configurar relacionamentos 1:N.
2. Confirme os tipos: application_id como string, application_date como data, centavos e flags como inteiros, campus/course/channel como dimensões.
3. Crie os campos de [calculated-fields.txt](calculated-fields.txt) individualmente; não cole o arquivo todo como fórmula. Defina formato de porcentagem e moeda BRL.
4. Crie planilhas de indicadores, funnel (inscrições, matrículas, ativos), evolução mensal (coorte de inscrição), conversão por curso, canais e campus.
5. Crie dashboard com filtros de campus, curso, canal e mês, usando aplicação dos filtros a todas as planilhas da mesma fonte.
6. Reconcilie sem filtros com [query_01.csv](../../examples/run/olap/query_01.csv). Explore slice/dice e drill-down por ano/trimestre/mês.

**Validação:** roteiro e fórmulas fornecidos; nenhum arquivo TWB/TWBX foi fabricado e a execução no Tableau não foi realizada. O painel HTML é o artefato executável independente.

Referência: [Tableau Help — conectar a arquivos de texto](https://help.tableau.com/current/pro/desktop/pt-br/examples_text.htm).
