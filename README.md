<div align="center">

# Education Intelligence — Big Data & Analytics Platform

**Business Intelligence, Data Discovery, OLAP e PySpark aplicados a indicadores educacionais**

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Apache Spark](https://img.shields.io/badge/Apache_Spark-4.1.0-E25A1C?style=flat-square&logo=apachespark&logoColor=white)](https://spark.apache.org/)
[![SQLite](https://img.shields.io/badge/SQLite-Data_Warehouse-003B57?style=flat-square&logo=sqlite&logoColor=white)](sql/schema.sql)
[![Power BI](https://img.shields.io/badge/Power_BI-Guia_e_DAX-F2C811?style=flat-square&logo=powerbi&logoColor=black)](bi/powerbi/)
[![Tableau](https://img.shields.io/badge/Tableau-Guia_e_Cálculos-E97627?style=flat-square&logo=tableau&logoColor=white)](bi/tableau/)
[![OLAP](https://img.shields.io/badge/OLAP-Rollup_%26_Cube-008477?style=flat-square)](docs/04-olap.md)
[![Quality](https://img.shields.io/badge/Testes_locais-22%2F22-2EA44F?style=flat-square)](docs/05-qualidade.md)
[![UPF](https://img.shields.io/badge/UPF-Extensão_40h-2454CF?style=flat-square)](docs/01-certificacao.md)
[![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](LICENSE)

**Ricardo Oliveira Junqueira Leite**

</div>

## Visão geral

Projeto independente de portfólio que aplica conceitos do curso de extensão **Business Intelligence, Big Data e Analytics — Ciência de Dados**, realizado na **Universidade de Passo Fundo (UPF)**. A solução organiza dados fictícios de captação educacional para apoiar a descoberta de padrões, análise multidimensional, qualidade e comunicação de indicadores gerenciais.

O pipeline executa processamento PySpark real em ambiente local, materialização em Parquet, modelagem dimensional e consultas SQL. Um painel interativo HTML offline permite explorar os resultados; conjuntos CSV e guias de reprodução estendem a análise a Power BI e Tableau. Sem dados reais de instituições, pessoas ou empregadores.

![Relatório executivo renderizado a partir do resultado real da execução sintética](docs/assets/relatorio-executivo.png)

O relatório acima foi gerado a partir dos CSV de saída; não é uma captura do Power BI ou Tableau.

## Formação

| Campo | Detalhes |
|---|---|
| Instituição | Universidade de Passo Fundo (UPF) |
| Curso | Business Intelligence, Big Data e Analytics — Ciência de Dados |
| Tipo | **Extensão universitária** |
| Conclusão | 29/09/2023 |
| Carga horária | **40 horas** |
| Discente | Ricardo Oliveira Junqueira Leite |

[Certificado com CPF ocultado](docs/assets/certificado-upf-redigido.png) · [Matriz de competências e fontes](docs/01-certificacao.md)

Os eixos estudados informados pelo titular — Data Discovery, OLAP, visualização, Python e Spark — orientaram este projeto posterior. A matriz da especialização homônima de 360 horas foi consultada apenas como referência; não é a extensão de 40 horas realizada pelo autor. A ementa exata da extensão de 2023 não foi localizada. Não se trata de projeto oficial da UPF.

## Arquitetura

```mermaid
flowchart LR
    A[Gerador fictício] --> B[Bronze CSV]
    B --> C[PySpark ETL]
    C --> D[Quarentena]
    C --> E[Silver Parquet]
    E --> F[Gold SQLite / Star Schema]
    C --> G[Spark ROLLUP e CUBE]
    F --> H[SQL OLAP e exportações CSV]
    H --> I[Power BI / Tableau]
    F --> J[Dashboard HTML]
    C --> K[Relatório de qualidade]
```

[Arquitetura e modelo dimensional](docs/02-arquitetura.md) · [Dicionário de dados e KPIs](docs/03-dicionario.md) · [Data Discovery e OLAP](docs/04-olap.md)

## Indicadores e Data Discovery

- Inscrições, matrículas, conversão, retenção e evasão por coorte de inscrição.
- Faturamento, recebimentos e saldo a receber simulados.
- Análise por curso, campus, canal, mês e trimestre.
- Drill-down, slice, dice, roll-up, cube e ranking.
- Relatório de qualidade: duplicatas, conflito de identificadores, chaves inválidas, tipos, valores e integridade.

O saldo a receber não deve ser interpretado como inadimplência: não há datas reais de pagamentos ou vencimentos. A granularidade é uma linha por inscrição, com status final simulado. Todas as taxas são calculadas sobre as bases agregadas.

## Como executar

### Explorar o resultado sem instalar dependências

Abra [examples/run/dashboard/index.html](examples/run/dashboard/index.html) no navegador **após clonar ou extrair o repositório**. O painel usa um arquivo JS local com dados agregados: não depende de servidor, login ou API externa. GitHub exibe o código HTML; para usar o painel interativo, baixe/clône os arquivos.

Os resultados completos de uma execução Spark estão em [examples/run/](examples/run/), incluindo o banco SQLite, os CSV, Parquet, qualidade e saída OLAP.

### Reexecutar o pipeline

Requisitos: Python 3.12 e Java 21 (JAVA_HOME configurado se necessário). O primeiro pip install baixa o PySpark, um pacote grande.

```bash
python -m venv .venv
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m education_bi --output output
```

Parâmetros opcionais: `--count 4800`, `--seed 2023`, `--output output`. O comando regrava as saídas do diretório selecionado; use uma pasta dedicada. Consulte `python -m education_bi --help`.

Abra `output/dashboard/index.html`; o pipeline produz Bronze CSV, Silver Parquet, SQLite Gold, exportações e relatório JSON. Se for necessário usar um servidor HTTP local:

```bash
python -m http.server 8000 --bind 127.0.0.1 --directory output/dashboard
```

Acesse http://127.0.0.1:8000.

### Power BI / Tableau

| Ferramenta | Material fornecido |
|---|---|
| Power BI Desktop | [Guia de modelo estrela](bi/powerbi/README.md), [medidas DAX](bi/powerbi/measures.dax), CSV dimensionais |
| Tableau | [Guia Data Discovery](bi/tableau/README.md), [campos calculados](bi/tableau/calculated-fields.txt), CSV de visão integrada |

Os guias indicam como reconstruir os painéis nas respectivas ferramentas, não são arquivos PBIX/TWBX executados.

### SQL

Abra `output/education.sqlite` com um cliente SQLite e execute [analytics.sql](sql/analytics.sql). São sete consultas reproduzíveis. Os resultados do ROLLUP e CUBE nativos também estão no diretório `output/olap`.

### Docker (opcional)

```bash
docker build -t education-intelligence .
docker run --rm --name education-bi -v education-bi-output:/app/output education-intelligence
```

O Dockerfile foi configurado para execução local do Spark; build e run não foram verificados neste ambiente.

## Evidências da execução e qualidade

| Indicador | Resultado |
|---|---:|
| Registros gerados | 4.809 |
| Duplicatas exatas | 3 |
| Registros distintos rejeitados | 6 |
| Inscrições válidas materializadas | **4.800** |
| Consultas SQLite | **7/7** |
| Agregações Spark nativas | **2/2** |
| Testes Python | **22/22** |
| Verificações JavaScript (DOM simulado) | **5/5** |

Reconciliação: 4.809 = 4.800 + 6 + 3.

| Métrica | Valor sintético |
|---|---:|
| Matrículas | 2.989 |
| Conversão | 62,27% |
| Evasão | 11,51% |
| Alunos ativos | 2.645 |
| Faturado | R$ 6.890.700,00 |
| Recebido | R$ 5.253.120,00 |

[Relatório de qualidade](docs/05-qualidade.md) · [JSON](examples/run/quality.json) · [Testes](examples/test-results.txt) · [Testes JS](examples/dashboard-test-results.txt) · [KPIs](examples/run/olap/query_01.csv)

Reexecutar testes com saídas geradas:

```bash
# Linux/macOS
BI_OUTPUT=output python -m unittest discover -s tests -v
BI_OUTPUT=output node tests/dashboard.test.cjs
# Windows PowerShell:
# $env:BI_OUTPUT="output"; python -m unittest discover -s tests -v
# node tests/dashboard.test.cjs
```

Sem BI_OUTPUT, os testes usam a execução de exemplo incluída. O pipeline de GitHub Actions recria os resultados e executa os testes.

## Estrutura do repositório

```text
.
├── .github/workflows/       # Validação contínua configurada
├── education_bi/           # Geração, transformação PySpark, warehouse, CLI
├── sql/                    # DDL e consultas OLAP
├── bi/
│   ├── powerbi/            # DAX e guia de reprodução
│   └── tableau/            # Campos calculados e guia
├── dashboard/              # Aplicação HTML/CSS/JS
├── docs/                   # Certificação, arquitetura, qualidade e referências
│   └── assets/              # Certificado redigido e relatório visual
├── examples/run/           # Evidência de execução real em dados sintéticos
├── scripts/                # Renderização do relatório
├── tests/                  # Validações Python e JavaScript
├── Dockerfile
├── requirements.txt
├── requirements-preview.txt
└── LICENSE
```

## Escopo, limitações e próximos passos

O laboratório executa Spark em modo local, não em cluster. O volume atual é sintético e reduzido; não demonstra desempenho em escala de produção. O DW SQLite privilegia reprodutibilidade. O dashboard foi exercitado por testes JavaScript em DOM simulado; teste visual em navegador real ficou pendente. Power BI/Tableau, Docker e Actions foram preparados, não executados. Não existem dados reais da UPF ou de empregadores.

Possíveis extensões: Delta Lake/PostgreSQL, processamento incremental, partições, controles de acesso, testes em bases maiores, modelagem de eventos de pagamento e evasão, e publicação dos arquivos nativos BI após validação.

## Autoria e referências

Projeto de Ricardo Oliveira Junqueira Leite com foco em Business Intelligence, Big Data, Engenharia de Dados e Analytics. [Referências e proveniência](docs/06-referencias.md).

Licença [MIT](LICENSE) para código e documentação originais. O certificado e as marcas da UPF e dos fornecedores pertencem aos respectivos titulares.
