"""queries/*.sql faylını icra edib ilk sətirləri göstərir.

İstifadə: python src/run_query.py <fayl adı və ya prefiks> [n=10] [ad=dəyər ...]
Parametrlər (:ad) SQLAlchemy ilə bind olunur.
"""
import sys
import time

import pandas as pd
from sqlalchemy import text

from common import QUERIES, get_engine

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)


def run(name, n=10, **params):
    path = next(p for p in sorted(QUERIES.glob("*.sql")) if p.stem.startswith(name))
    sql = path.read_text(encoding="utf-8")
    with get_engine().connect() as conn:
        t0 = time.perf_counter()
        df = pd.DataFrame(conn.execute(text(sql), params).mappings().all())
        ms = (time.perf_counter() - t0) * 1000
    print(f"-- {path.name}: {len(df)} sətir, {ms:.1f} ms; ilk {min(n, len(df))}:")
    print(df.head(n).to_string(index=False) if len(df) else "(boş nəticə)")
    return df


if __name__ == "__main__":
    args = sys.argv[1:]
    n = int(args[1]) if len(args) > 1 and args[1].isdigit() else 10
    params = dict(a.split("=", 1) for a in args[1:] if "=" in a)
    run(args[0], n, **params)
