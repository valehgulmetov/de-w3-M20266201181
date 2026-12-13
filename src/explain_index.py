"""Addım 5f: ən yavaş sorğunu tap, indeksdən əvvəl və sonra EXPLAIN ANALYZE.

Bütün planlar results/ qovluğuna tam yazılır, ekranda qısa xülasə çıxır.
"""
import re
import statistics
import time

from sqlalchemy import text

from common import QUERIES, ROOT, get_engine

RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)
PARAMS = {"branch": "Səbail"}
# ən yavaş sorğu (b) faktı date_key və film_key ilə birləşdirir
INDEXES = {
    "idx_fact_date": "CREATE INDEX idx_fact_date ON fact_ticket_sales (date_key)",
    "idx_fact_film": "CREATE INDEX idx_fact_film ON fact_ticket_sales (film_key)",
}


def timed(conn, sql, repeat=5):
    times = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        conn.execute(text(sql), PARAMS).fetchall()
        times.append((time.perf_counter() - t0) * 1000)
    return statistics.median(times)


def explain(conn, sql, repeat=3):
    """EXPLAIN ANALYZE 3 dəfə; Total Time-ın medianası, son plan saxlanılır."""
    totals = []
    for _ in range(repeat):
        rows = conn.execute(text("EXPLAIN ANALYZE " + sql), PARAMS).fetchall()
        plan = "\n".join(str(r[-1]) for r in rows)
        totals.append(float(re.search(r"Total Time:\s*([\d.]+)s", plan).group(1)) * 1000)
    ops = re.findall(r"╭─ ([A-Za-z][A-Za-z_ ]*?) ─", plan) + re.findall(r"Type: ([A-Za-z ]+?Scan)", plan)
    return plan, statistics.median(totals), ops


def main():
    with get_engine().connect() as conn:
        for name in INDEXES:
            conn.execute(text(f"DROP INDEX IF EXISTS {name}"))
        conn.commit()

        files = sorted(QUERIES.glob("*.sql"))
        timings = {p.stem: timed(conn, p.read_text(encoding="utf-8")) for p in files}
        print("Sorğuların müddəti (5 icranın medianası, ms):")
        for k, v in sorted(timings.items(), key=lambda kv: -kv[1]):
            print(f"  {k:<36}{v:8.2f}")
        slow = max(timings, key=timings.get)
        sql = (QUERIES / f"{slow}.sql").read_text(encoding="utf-8")
        print(f"\nƏn yavaş: {slow}")

        before, t_before, ops_before = explain(conn, sql)
        (RESULTS / "explain_before.txt").write_text(before, encoding="utf-8")
        for ddl in INDEXES.values():
            conn.execute(text(ddl))
        conn.commit()
        after, t_after, ops_after = explain(conn, sql)
        (RESULTS / "explain_after.txt").write_text(after, encoding="utf-8")
        med_after = timed(conn, sql)

        print(f"İndekslər: {', '.join(INDEXES)}")
        print(f"EXPLAIN ANALYZE Total Time: əvvəl {t_before:.2f} ms, sonra {t_after:.2f} ms")
        print(f"Median icra: əvvəl {timings[slow]:.2f} ms, sonra {med_after:.2f} ms")
        print(f"Operatorlar əvvəl: {sorted(set(ops_before))}")
        print(f"Operatorlar sonra: {sorted(set(ops_after))}")
        print(f"Index Scan istifadə olundu: {'Index Scan' in ops_after}")

        # nəzarət: seçici nöqtə sorğusu — ART indeksin işlədiyi hal
        point = "SELECT * FROM fact_ticket_sales WHERE event_id = :eid"
        p_plan = "\n".join(str(r[-1]) for r in conn.execute(text("EXPLAIN " + point), {"eid": 12345}).fetchall())
        print(f"Nəzarət (WHERE event_id = :eid, PK) planında Index Scan: {'Index Scan' in p_plan}")
        print("Tam planlar: results/explain_before.txt, results/explain_after.txt")


if __name__ == "__main__":
    main()
