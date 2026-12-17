-- 01. Resumo executivo (taxas calculadas a partir de numeradores, nunca médias de percentuais)
SELECT COUNT(*) as applications, SUM(enrolled) as enrollments, SUM(dropped) as dropouts,
 SUM(active) as active_students, ROUND(100.0*SUM(enrolled)/NULLIF(COUNT(*),0),2) as conversion_pct,
 ROUND(100.0*SUM(dropped)/NULLIF(SUM(enrolled),0),2) as dropout_pct,
 SUM(billed_cents)/100.0 as billed_brl, SUM(paid_cents)/100.0 as received_brl,
 SUM(outstanding_cents)/100.0 as outstanding_brl FROM vw_application_detail;
-- 02. Drill-down temporal
SELECT year, quarter, month, COUNT(*) applications, SUM(enrolled) enrollments
FROM vw_application_detail GROUP BY year, quarter, month ORDER BY year, quarter, month;
-- 03. Slice: captação por canal no primeiro trimestre
SELECT channel, COUNT(*) applications, SUM(enrolled) enrollments,
 ROUND(100.0*SUM(enrolled)/NULLIF(COUNT(*),0),2) conversion_pct
FROM vw_application_detail WHERE quarter=1 GROUP BY channel ORDER BY conversion_pct DESC;
-- 04. Dice: campus e curso
SELECT campus, course, COUNT(*) applications, SUM(enrolled) enrollments, SUM(dropped) dropouts
FROM vw_application_detail GROUP BY campus, course ORDER BY campus, enrollments DESC;
-- 05. Roll-up em SQL portátil (SQLite não suporta ROLLUP)
SELECT 'MONTH' level, year, month, COUNT(*) applications, SUM(enrolled) enrollments
FROM vw_application_detail GROUP BY year, month
UNION ALL SELECT 'YEAR', year, NULL, COUNT(*), SUM(enrolled)
FROM vw_application_detail GROUP BY year ORDER BY year, level, month;
-- 06. Ranking DENSE_RANK dos cursos por matrículas
WITH agg AS (SELECT campus, course, SUM(enrolled) enrollments
 FROM vw_application_detail GROUP BY campus,course)
SELECT *, DENSE_RANK() OVER (PARTITION BY campus ORDER BY enrollments DESC) AS campus_rank
FROM agg ORDER BY campus,campus_rank,course;
-- 07. Saldo simulado por coorte: não se trata de fluxo de caixa por mês de pagamento
SELECT month, SUM(billed_cents)/100.0 billed_brl, SUM(outstanding_cents)/100.0 outstanding_brl,
 ROUND(100.0*SUM(outstanding_cents)/NULLIF(SUM(billed_cents),0),2) outstanding_pct
FROM vw_application_detail GROUP BY month ORDER BY month;
