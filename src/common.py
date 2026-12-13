"""Ortaq parametrlər: yollar və SQLAlchemy engine."""
from pathlib import Path

from sqlalchemy import create_engine, text

STUDENT_ID = "M20266201181"
SEED_ID = 20266201181  # gen_w3.py ID-ni int() ilə oxuyur (DECISIONS.md, Q0)
DOMAIN = "kinoteatr"

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
QUERIES = ROOT / "queries"
DB_PATH = DATA / "kinoteatr.duckdb"


def csv_path(name: str) -> Path:
    return DATA / f"{DOMAIN}_{name}_{SEED_ID}.csv"


def get_engine(path: Path = DB_PATH):
    return create_engine(f"duckdb:///{path.as_posix()}")


def run_sql_file(conn, path: Path):
    """; ilə ayrılmış SQL faylını icra edir (DDL üçün)."""
    sql = path.read_text(encoding="utf-8")
    body = "\n".join(line for line in sql.splitlines() if not line.strip().startswith("--"))
    for stmt in body.split(";"):
        if stmt.strip():
            conn.execute(text(stmt))
