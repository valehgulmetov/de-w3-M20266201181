"""Addım 6: SQL injection — YALNIZ lokal test bazasında (data/test_injection.duckdb).

1) Filial adı ilə axtarış sətir birləşdirmə (f-string) ilə -> injection işləyir.
2) Eyni funksiya parametrli sorğu ilə -> eyni giriş adi mətn kimi qəbul olunur.
"""
import shutil

from sqlalchemy import text

from common import DATA, DB_PATH, get_engine

TEST_DB = DATA / "test_injection.duckdb"
ATTACK = "Xətai' OR '1'='1"


def search_unsafe(conn, branch: str):
    sql = f"SELECT person_id, name, home_branch FROM dim_viewer WHERE is_current AND home_branch = '{branch}'"
    print(f"   icra olunan SQL: {sql}")
    return conn.execute(text(sql)).fetchall()


def search_safe(conn, branch: str):
    sql = "SELECT person_id, name, home_branch FROM dim_viewer WHERE is_current AND home_branch = :branch"
    print(f"   icra olunan SQL: {sql}   parametr: branch={branch!r}")
    return conn.execute(text(sql), {"branch": branch}).fetchall()


def summary(rows):
    by = {}
    for r in rows:
        by[r.home_branch] = by.get(r.home_branch, 0) + 1
    return f"{len(rows)} sətir {dict(sorted(by.items()))}"


def main():
    shutil.copyfile(DB_PATH, TEST_DB)  # əsas bazaya toxunmuruq
    with get_engine(TEST_DB).connect() as conn:
        print(f"Test bazası: {TEST_DB.name}\n")
        print("A) Təhlükəsiz giriş 'Xətai':")
        print("   unsafe ->", summary(search_unsafe(conn, "Xətai")))
        print(f"\nB) Hücum girişi {ATTACK!r}, sətir birləşdirmə ilə:")
        print("   unsafe ->", summary(search_unsafe(conn, ATTACK)), " <- bütün filiallar qayıtdı, injection işlədi")
        print(f"\nC) Eyni hücum girişi, parametrli sorğu ilə:")
        print("   safe   ->", summary(search_safe(conn, ATTACK)), " <- giriş adi mətn sayıldı, injection işləmədi")
        print("\nD) Parametrli sorğu normal girişlə:")
        print("   safe   ->", summary(search_safe(conn, "Xətai")))


if __name__ == "__main__":
    main()
