# Arquitetura da plataforma

```mermaid
flowchart LR
    A[Gerador sintético] --> B[Bronze CSV]
    B --> C[PySpark local]
    C --> D[Quarentena de rejeições]
    C --> E[Silver Parquet]
    E --> F[Gold SQLite Star Schema]
    C --> G[Spark ROLLUP e CUBE]
    F --> H[SQL OLAP e CSV]
    H --> I[Power BI / Tableau]
    F --> J[Cubo JSON para dashboard]
    J --> K[Painel HTML offline]
    C --> L[Relatório de qualidade]
```

## Grão e modelo

Uma linha por inscrição fictícia; a inscrição tem no máximo uma matrícula, associada a um único campus, curso, canal e data. O status final simulado é ACTIVE, DROPPED ou NOT_ENROLLED. Não há histórico individual de mudanças de status, pagamento ou eventos; análise mensal é por **coorte de inscrição**.

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_APPLICATION : date_key
    DIM_CAMPUS ||--o{ FACT_APPLICATION : campus_id
    DIM_COURSE ||--o{ FACT_APPLICATION : course_id
    DIM_CHANNEL ||--o{ FACT_APPLICATION : channel_id
    DIM_DATE {
      int date_key PK
      date date_iso
      int year
      int quarter
      int month
    }
    DIM_CAMPUS {
      int campus_id PK
      string campus
    }
    DIM_COURSE {
      int course_id PK
      string course
      string degree
    }
    DIM_CHANNEL {
      int channel_id PK
      string channel
    }
    FACT_APPLICATION {
      string application_id PK
      int date_key FK
      int campus_id FK
      int course_id FK
      int channel_id FK
      string status
      int enrolled
      int dropped
      int active
      int billed_cents
      int paid_cents
      int outstanding_cents
    }
```

A arquitetura usa Spark local com dois threads, CSV Bronze, Parquet Silver e SQLite Gold para reprodução sem nuvem. Spark faz validação, tipos, deduplicação, derivação de flags, rollup e cube; SQLite materializa o modelo dimensional, agrega para BI e executa SQL. A transferência para SQLite é iterativa, porém a solução é destinada a amostras locais; produção exigiria armazenamento distribuído, particionamento, controle transacional e governança. Não é um benchmark de Big Data em cluster.

## Qualidade
- Normalização de espaços; esquema e tipos obrigatórios.
- Duplicatas exatas removidas; duplicatas com conflito enviadas à quarentena.
- Datas, chaves de dimensões, status e valores monetários validados.
- Integridade referencial e reconciliação de contagens e valores.
- Centavos inteiros para evitar erro de ponto flutuante nas medidas financeiras.
- Dados e resultados reproduzíveis por semente.
