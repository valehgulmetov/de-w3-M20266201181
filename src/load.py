"""Addım 3: CSV -> ulduz sxemi. SQLAlchemy, bütün sorğular parametrli (:ad).

Ardıcıllıq: DDL -> dim_branch, dim_film, dim_viewer (ilkin versiya) -> stg_events
-> dim_date (data aralığı) -> fact_ticket_sales (point-in-time join).
"""
import csv
import time

from sqlalchemy import text

from common import ROOT, csv_path, get_engine, run_sql_file

INITIAL_VALID_FROM = "2026-01-01"  # data aralığının başlanğıcı (DECISIONS.md, Q3)


def read_csv(name):
    with open(csv_path(name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    t0 = time.perf_counter()
    people, films, events = read_csv("people"), read_csv("items"), read_csv("events")
    engine = get_engine()
    with engine.begin() as conn:
        run_sql_file(conn, ROOT / "schema.sql")

        branches = sorted({e["branch"] for e in events} | {p["branch"] for p in people})
        conn.execute(text("INSERT INTO dim_branch (branch_key, branch_name) VALUES (:k, :name)"),
                     [{"k": i, "name": b} for i, b in enumerate(branches, 1)])

        conn.execute(text("""INSERT INTO dim_film (film_key, film_id, title, category, price)
                             VALUES (:id, :id, :title, :category, :price)"""),
                     [{"id": int(f["item_id"]), "title": f["title"], "category": f["category"],
                       "price": float(f["price"])} for f in films])

        conn.execute(text("""INSERT INTO dim_viewer (person_id, name, home_branch, plan, valid_from)
                             VALUES (:pid, :name, :branch, :plan, CAST(:vf AS DATE))"""),
                     [{"pid": int(p["person_id"]), "name": p["name"], "branch": p["branch"],
                       "plan": p["plan"], "vf": INITIAL_VALID_FROM} for p in people])

        # staging: xam hadisələr (SCD2 sonradan faktı yenidən bağlamaq üçün də lazımdır)
        conn.execute(text("""CREATE OR REPLACE TABLE stg_events (
            event_id INTEGER PRIMARY KEY, person_id INTEGER NOT NULL, film_id INTEGER NOT NULL,
            branch VARCHAR NOT NULL, event_date DATE NOT NULL, quantity INTEGER NOT NULL)"""))
        conn.execute(text("""INSERT INTO stg_events VALUES
                             (:eid, :pid, :fid, :branch, CAST(:d AS DATE), :q)"""),
                     [{"eid": int(e["event_id"]), "pid": int(e["person_id"]), "fid": int(e["item_id"]),
                       "branch": e["branch"], "d": e["event_date"], "q": int(e["quantity"])} for e in events])

        lo, hi = conn.execute(text("SELECT MIN(event_date), MAX(event_date) FROM stg_events")).one()
        # dim_date bir INSERT ... SELECT ilə (range), sərhədlər parametrdir
        conn.execute(text("""
            INSERT INTO dim_date
            SELECT CAST(strftime(d, '%Y%m%d') AS INTEGER), d::DATE, year(d), quarter(d), month(d),
                   monthname(d), day(d), isodow(d), isodow(d) IN (6, 7)
            FROM range(CAST(:lo AS TIMESTAMP), CAST(:hi AS TIMESTAMP) + INTERVAL 1 DAY, INTERVAL 1 DAY) t(d)
        """), {"lo": lo, "hi": hi})

        conn.execute(text("""
            INSERT INTO fact_ticket_sales
            SELECT s.event_id, CAST(strftime(s.event_date, '%Y%m%d') AS INTEGER), v.viewer_key,
                   f.film_key, b.branch_key, s.quantity, f.price, s.quantity * f.price
            FROM stg_events s
            JOIN dim_film f   ON f.film_id = s.film_id
            JOIN dim_branch b ON b.branch_name = s.branch
            JOIN dim_viewer v ON v.person_id = s.person_id
                             AND s.event_date >= v.valid_from AND s.event_date < v.valid_to
        """))

        print(f"Data aralığı: {lo} — {hi}")
        print(f"{'Cədvəl':<20}{'Sətir':>8}")
        for t in ["dim_date", "dim_branch", "dim_film", "dim_viewer", "stg_events", "fact_ticket_sales"]:
            n = conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar()  # cədvəl adı sabit siyahıdan
            print(f"{t:<20}{n:>8}")
        rev = conn.execute(text("SELECT SUM(revenue) FROM fact_ticket_sales")).scalar()
        print(f"Ümumi gəlir: {rev:,.2f}   Müddət: {time.perf_counter() - t0:.1f} s")


if __name__ == "__main__":
    main()
