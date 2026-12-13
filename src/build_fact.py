"""Fakt cədvəli: stg_events + ölçülər, tamaşaçı versiyası hadisə tarixinə görə (SCD2)."""
from sqlalchemy import text

from common import get_engine

BUILD = text("""
    INSERT INTO fact_ticket_sales
    SELECT s.event_id, CAST(strftime(s.event_date, '%Y%m%d') AS INTEGER), v.viewer_key,
           f.film_key, b.branch_key, s.quantity, f.price, s.quantity * f.price
    FROM stg_events s
    JOIN dim_film f   ON f.film_id = s.film_id
    JOIN dim_branch b ON b.branch_name = s.branch
    JOIN dim_viewer v ON v.person_id = s.person_id
                     AND s.event_date >= v.valid_from AND s.event_date < v.valid_to
""")


def main():
    with get_engine().begin() as conn:
        conn.execute(text("DELETE FROM fact_ticket_sales"))
        conn.execute(BUILD)
        n, rev = conn.execute(text("SELECT COUNT(*), SUM(revenue) FROM fact_ticket_sales")).one()
        old = conn.execute(text("""SELECT COUNT(*) FROM fact_ticket_sales f
                                   JOIN dim_viewer v USING (viewer_key) WHERE NOT v.is_current""")).scalar()
        bad = conn.execute(text("""SELECT COUNT(*) FROM fact_ticket_sales f
                                   JOIN dim_date d USING (date_key) JOIN dim_viewer v USING (viewer_key)
                                   WHERE NOT (d.full_date >= v.valid_from AND d.full_date < v.valid_to)""")).scalar()
    print(f"fact_ticket_sales       : {n} sətir, gəlir {rev:,.2f}")
    print(f"köhnə (qeyri-cari) versiyaya bağlanan bilet: {old}")
    print(f"yoxlama: versiya aralığına düşməyən fakt = {bad}")


if __name__ == "__main__":
    main()
