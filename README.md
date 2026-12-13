# de-w3-M20266201181 — Həftə 3: ulduz sxemi və analitik SQL (kinoteatr)

```bash
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
mkdir data && cd data && python ../gen_w3.py 20266201181 && cd ..
python src/load.py               # DDL + ölçülər + stg_events + dim_date
python src/scd2.py               # changes -> dim_viewer SCD2
python src/build_fact.py         # fact_ticket_sales (point-in-time)
python src/run_query.py a_       # istənilən sorğu: a_, b_, c_, d_, d2, e_, scd_
python src/explain_index.py      # f) EXPLAIN ANALYZE, indeksdən əvvəl/sonra
python src/sql_injection_demo.py # lokal test bazasında injection
```

`schema.sql` · `queries/` · `schema/` (əl ilə çəkilmiş və Mermaid sxem) · [REPORT.md](REPORT.md) · [DECISIONS.md](DECISIONS.md) · [AI_USAGE.md](AI_USAGE.md) · `screenshots/`
