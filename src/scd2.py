"""Addım 4: changes faylını dim_viewer-ə SCD tip 2 kimi tətbiq et.

Hər dəyişiklik üçün (changed_at, person_id sırası ilə):
  * cari versiya ilə eynidirsə (filial və plan dəyişmir) -> yeni versiya yaradılmır;
  * əks halda cari versiya bağlanır (valid_to = changed_at, is_current = false)
    və yeni versiya açılır (valid_from = changed_at).
Fakt cədvəli bundan sonra build_fact.py ilə qurulur (point-in-time join).
"""
import csv

from sqlalchemy import text

from common import csv_path, get_engine

CURRENT = text("""SELECT viewer_key, name, home_branch, plan, valid_from
                  FROM dim_viewer WHERE person_id = :pid AND is_current""")
CLOSE = text("""UPDATE dim_viewer SET valid_to = CAST(:d AS DATE), is_current = FALSE
                WHERE viewer_key = :vk""")
OPEN = text("""INSERT INTO dim_viewer (person_id, name, home_branch, plan, valid_from)
               VALUES (:pid, :name, :branch, :plan, CAST(:d AS DATE))""")


def main():
    with open(csv_path("changes"), encoding="utf-8", newline="") as f:
        changes = list(csv.DictReader(f))
    changes.sort(key=lambda c: (c["changed_at"], int(c["person_id"])))  # sabit sıralama

    applied = noop = 0
    engine = get_engine()
    with engine.begin() as conn:
        for c in changes:
            pid = int(c["person_id"])
            cur = conn.execute(CURRENT, {"pid": pid}).one()
            if cur.home_branch == c["new_branch"] and cur.plan == c["new_plan"]:
                noop += 1
                continue
            assert str(cur.valid_from) < c["changed_at"], "eyni gündə iki dəyişiklik"
            conn.execute(CLOSE, {"d": c["changed_at"], "vk": cur.viewer_key})
            conn.execute(OPEN, {"pid": pid, "name": cur.name, "branch": c["new_branch"],
                                "plan": c["new_plan"], "d": c["changed_at"]})
            applied += 1

        versions = conn.execute(text("SELECT COUNT(*) FROM dim_viewer")).scalar()
        changed_people = conn.execute(text(
            "SELECT COUNT(*) FROM (SELECT person_id FROM dim_viewer GROUP BY 1 HAVING COUNT(*) > 1)")).scalar()
        overlap = conn.execute(text("""SELECT COUNT(*) FROM dim_viewer a JOIN dim_viewer b
                                       ON a.person_id = b.person_id AND a.viewer_key < b.viewer_key
                                       AND a.valid_from < b.valid_to AND b.valid_from < a.valid_to""")).scalar()

    print(f"changes faylı           : {len(changes)} sətir")
    print(f"tətbiq olundu (versiya) : {applied}")
    print(f"dəyişiklik yoxdur (no-op): {noop}")
    print(f"dim_viewer              : 800 -> {versions} sətir; {changed_people} tamaşaçının >1 versiyası var")
    print(f"yoxlama: üst-üstə düşən versiya aralığı = {overlap}")


if __name__ == "__main__":
    main()
