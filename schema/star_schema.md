# Ulduz sxemi (Mermaid)

Kağızda əl ilə çəkilmiş versiya: `schema/star_schema_hand.jpg`.

```mermaid
erDiagram
    dim_date ||--o{ fact_ticket_sales : date_key
    dim_viewer ||--o{ fact_ticket_sales : viewer_key
    dim_film ||--o{ fact_ticket_sales : film_key
    dim_branch ||--o{ fact_ticket_sales : branch_key

    fact_ticket_sales {
        INTEGER event_id PK "degenerate"
        INTEGER date_key FK
        INTEGER viewer_key FK "SCD2 versiyası"
        INTEGER film_key FK
        INTEGER branch_key FK "bilet alınan filial"
        TINYINT quantity "CHECK 1..10"
        DECIMAL unit_price
        DECIMAL revenue "= quantity * unit_price"
    }
    dim_date {
        INTEGER date_key PK "YYYYMMDD"
        DATE full_date
        SMALLINT year
        TINYINT quarter
        TINYINT month
        VARCHAR month_name
        TINYINT iso_weekday
        BOOLEAN is_weekend
    }
    dim_viewer {
        INTEGER viewer_key PK "surroqat"
        INTEGER person_id "təbii açar"
        VARCHAR name
        VARCHAR home_branch
        VARCHAR plan
        DATE valid_from
        DATE valid_to
        BOOLEAN is_current
    }
    dim_film {
        INTEGER film_key PK
        INTEGER film_id
        VARCHAR title
        VARCHAR category
        DECIMAL price
    }
    dim_branch {
        INTEGER branch_key PK
        VARCHAR branch_name
    }
```
