# Dicionário de dados e indicadores

| Coluna | Tipo semântico | Regra |
|---|---|---|
| application_id | texto | Identificador fictício único |
| application_date | data ISO | Coorte de inscrição em 2023 |
| date_key | inteiro | YYYYMMDD |
| campus_id | inteiro | Chave de campus sintético |
| course_id | inteiro | Chave de curso |
| channel_id | inteiro | Origem de captação |
| status | categoria | ACTIVE, DROPPED, NOT_ENROLLED |
| enrolled | flag | 1 para ACTIVE ou DROPPED |
| active | flag | 1 para ACTIVE |
| dropped | flag | 1 para DROPPED |
| billed_cents | inteiro | Valor faturado hipotético |
| paid_cents | inteiro | Valor recebido hipotético |
| outstanding_cents | inteiro | Faturado menos recebido |

Dimensões: date (ano, trimestre, mês), campus (3), course (6, incluindo grau), channel (4).

| KPI | Fórmula | Denominador e interpretação |
|---|---|---|
| Inscrições | COUNT(*) | Uma linha por inscrição |
| Matrículas | SUM(enrolled) | Inclui evadidos |
| Ativos | SUM(active) | Status final fictício |
| Evadidos | SUM(dropped) | Status final fictício |
| Conversão | Matrículas / inscrições | Sem inscrições: indefinido |
| Evasão | Evadidos / matrículas | Sem matrículas: indefinido |
| Retenção | Ativos / matrículas | Complementar à evasão no cenário |
| Faturado | SUM(billed_cents)/100 | Valor em reais associado à coorte |
| Recebido | SUM(paid_cents)/100 | Valor em reais associado à coorte |
| Saldo | Faturado - recebido | Saldo simulado, não prova de atraso |
| Saldo % | Saldo / faturado | Sem faturamento: indefinido |

**O saldo não equivale necessariamente à inadimplência:** não há data de vencimento ou pagamento. Não use esses dados para decisões reais ou avaliação institucional. Percentuais devem ser calculados por soma das bases, não pela média de percentuais.
