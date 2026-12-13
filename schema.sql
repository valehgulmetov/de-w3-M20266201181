-- schema.sql — Həftə 3, kinoteatr ulduz sxemi (DuckDB)
-- Fakt dənəvərliyi: bir sətir = bir bilet alışı (event_id): bir tamaşaçı, bir film,
-- bir filial, bir gün, quantity ədəd bilet.

DROP TABLE IF EXISTS fact_ticket_sales;
DROP TABLE IF EXISTS dim_viewer;
DROP TABLE IF EXISTS dim_film;
DROP TABLE IF EXISTS dim_branch;
DROP TABLE IF EXISTS dim_date;
DROP SEQUENCE IF EXISTS seq_viewer_key;

CREATE TABLE dim_date (
    date_key    INTEGER PRIMARY KEY,            -- YYYYMMDD
    full_date   DATE     NOT NULL UNIQUE,
    year        SMALLINT NOT NULL,
    quarter     TINYINT  NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month       TINYINT  NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name  VARCHAR  NOT NULL,
    day         TINYINT  NOT NULL,
    iso_weekday TINYINT  NOT NULL CHECK (iso_weekday BETWEEN 1 AND 7),
    is_weekend  BOOLEAN  NOT NULL
);

CREATE TABLE dim_branch (
    branch_key  INTEGER PRIMARY KEY,
    branch_name VARCHAR NOT NULL UNIQUE
);

CREATE TABLE dim_film (
    film_key    INTEGER PRIMARY KEY,
    film_id     INTEGER NOT NULL UNIQUE,         -- təbii açar (items.item_id)
    title       VARCHAR NOT NULL,
    category    VARCHAR NOT NULL CHECK (category IN ('A', 'B', 'C', 'D')),
    price       DECIMAL(8, 2) NOT NULL CHECK (price > 0)
);

-- SCD tip 2: hər tamaşaçının hər versiyası ayrıca sətirdir.
-- Aralıq yarımaçıqdır: [valid_from, valid_to)
CREATE SEQUENCE seq_viewer_key START 1;
CREATE TABLE dim_viewer (
    viewer_key  INTEGER PRIMARY KEY DEFAULT nextval('seq_viewer_key'),  -- surroqat açar
    person_id   INTEGER NOT NULL,                -- təbii açar (people.person_id)
    name        VARCHAR NOT NULL,
    home_branch VARCHAR NOT NULL,
    plan        VARCHAR NOT NULL CHECK (plan IN ('standart', 'premium')),
    valid_from  DATE    NOT NULL,
    valid_to    DATE    NOT NULL DEFAULT DATE '9999-12-31',
    is_current  BOOLEAN NOT NULL DEFAULT TRUE,
    CHECK (valid_from < valid_to),
    UNIQUE (person_id, valid_from)
);

CREATE TABLE fact_ticket_sales (
    event_id    INTEGER PRIMARY KEY,             -- degenerate ölçü
    date_key    INTEGER NOT NULL REFERENCES dim_date (date_key),
    viewer_key  INTEGER NOT NULL REFERENCES dim_viewer (viewer_key),
    film_key    INTEGER NOT NULL REFERENCES dim_film (film_key),
    branch_key  INTEGER NOT NULL REFERENCES dim_branch (branch_key),
    quantity    TINYINT NOT NULL CHECK (quantity BETWEEN 1 AND 10),
    unit_price  DECIMAL(8, 2) NOT NULL CHECK (unit_price > 0),
    revenue     DECIMAL(10, 2) NOT NULL CHECK (revenue = quantity * unit_price)
);
