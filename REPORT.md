# Həftə 3 — Hesabat · Valeh Gülmətov · ID M20266201181 · M656a

## 1. Domen
`python gen_w3.py 20266201181` → **kinoteatr** (tamaşaçı, film, bilet). Filiallar: **Nərimanov, Xətai, Səbail**.

**Biznes prosesi.** Kinoteatr şəbəkəsinin 3 filialı var. Qeydiyyatlı tamaşaçılar (800 nəfər) hər hansı filialda film üçün bilet alır. Bir alışda 1–4 bilet olur, qiymət filmdən asılıdır (2–40 AZN, kateqoriya A–D). Tamaşaçının ev filialı və planı (standart/premium) il ərzində dəyişə bilir (51 dəyişiklik qeydi). Rəhbərlik filial və ay üzrə satışı, populyar filmləri və tamaşaçı seqmentlərini izləyir.

**Dənəvərlik:** fakt cədvəlinin bir sətri bir bilet alışıdır (`event_id`): bir tamaşaçı, bir film, bir filial, bir gün və `quantity` ədəd bilet.

## 2. Sxem
- **Əl ilə çəkilmiş sxem:** `schema/star_schema_hand.jpg`.
- **Kodla çəkilmiş sxem:** `schema/star_schema.md` (Mermaid `erDiagram`).
- **DDL:** `schema.sql`.

Sxemdə fakt cədvəli `fact_ticket_sales` və 4 ölçü var: `dim_date`, `dim_viewer` (SCD2), `dim_film`, `dim_branch`. DDL-də PK/FK, NOT NULL və 10 CHECK məhdudiyyəti var. Məsələn: `quantity BETWEEN 1 AND 10`, `revenue = quantity * unit_price`, `valid_from < valid_to`.

## 3. Yükləmə (SQLAlchemy, parametrli)
| Cədvəl | Sətir |
|---|---:|
| dim_date | **332** (2026-01-01 – 2026-11-28, `range` ilə bir INSERT … SELECT) |
| dim_branch | 3 |
| dim_film | 300 |
| dim_viewer | 800 → **847** (SCD2-dən sonra) |
| stg_events | 25 000 |
| fact_ticket_sales | **25 000**, gəlir **1 347 774.88** |

## 4. SCD tip 2
51 dəyişiklikdən **47-si** tətbiq olundu (36-da filial, 27-də plan dəyişdi). **4-ü** heç nə dəyişmirdi (no-op), ona görə yeni versiya yaradılmadı. Nəticədə 46 tamaşaçının 1-dən çox versiyası var. Versiya aralıqları üst-üstə düşmür (yoxlama nəticəsi 0). 937 bilet sətri tamaşaçının köhnə (qeyri-cari) versiyasına bağlıdır.

Ən çox dəyişən tamaşaçı #195-dir (`queries/scd_top_person_versions.sql`):
| viewer_key | home_branch | plan | valid_from | valid_to | cari | bilet sətri |
|---:|---|---|---|---|---|---:|
| 195 | Xətai | premium | 2026-01-01 | 2026-07-01 | yox | 18 |
| 809 | Səbail | standart | 2026-07-01 | 2026-10-01 | yox | 17 |
| 833 | Xətai | standart | 2026-10-01 | 9999-12-31 | bəli | 6 |

## 5. Analitik sorğular (`queries/`)
**a. Filial × ay (CTE):** 33 sətir. Nərimanovun ilk ayları: yanvar 746 alış / 38 776.63, fevral 739 / 38 956.87, mart 754 / 40 926.97. İllik cəmlər: Xətai 452 026.74, Səbail 449 845.21, Nərimanov 445 902.93. Ən gəlirli ay iyuldur (128 462.85).

**b. Hər ayın top-3 filmi:** `RANK` seçdim. Yanvarda film_180 və film_7 39 biletlə 1-ci yeri bölüşür, sonrakı yer 3-cü olur (film_152, film_269). `RANK` "ilk 3 mövqe" mənasını saxlayır və 11 ayda 45 sətir qaytarır. `DENSE_RANK` ilə bərabərliklər səbəbindən 53 sətir alınardı, yanvarda isə 6 film "top-3"ə düşərdi (`RANK` ilə 4).

**c. Aylıq artım (LAG):** ən böyük artım Xətaidə mayda **+13.32%**, ən böyük düşüş Səbaildə oktyabrda **−13.41%**-dir. Hər filialın 1-ci ayında əvvəlki ay olmadığı üçün `NULL` alınır.

**d. Anti-join:** `LEFT JOIN … IS NULL` boş nəticə qaytardı, yəni **0 film**. Yoxlama (`d2`): 300 filmin hamısı satılıb, hər filmin ən azı 59 alışı var. `NOT EXISTS` variantı da 0 verir, Səbail filialı üçün də 0.

**e. SCD2 və SCD1 (tamaşaçının ev filialı üzrə gəlir):**
| Filial | SCD2 | SCD1 (cari) | Fərq | % |
|---|---:|---:|---:|---:|
| Nərimanov | 449 726.28 | 446 281.45 | −3 444.83 | −0.77 |
| Səbail | 436 570.49 | 442 972.28 | **+6 401.79** | +1.47 |
| Xətai | 461 478.11 | 458 521.15 | −2 956.96 | −0.64 |

SCD1-də 689 bilet sətrinin gəliri tamaşaçının indiki filialına köçür. Cəm dəyişmir (1 347 774.88), amma filiallar arasında bölgü dəyişir. Hansı nəticənin düzgün olduğu suala bağlıdır:
- **Tarixi performansı** (o vaxt hansı filialın müştərisi idi) qiymətləndirən filial rəhbəri üçün **SCD2** düzgündür.
- **Bugünkü müştəri bazasının** dəyərini görmək istəyən marketinq üçün **SCD1** daha uyğundur.

**f. EXPLAIN ANALYZE.** 5 icranın medianasına görə ən yavaş sorğu `b` oldu (~10 ms). `fact_ticket_sales(date_key)` və `(film_key)` üzərində indeks yaratdım. Nəticə:
- Plan dəyişmədi, hər iki halda `Sequential Scan` + `Hash Join` + `Window` qaldı.
- Total Time hər iki halda 8.90 ms oldu, median icra isə 10.02 ms-dən 9.55 ms-ə dəyişdi. Bu fərq ölçmə səs-küyü daxilindədir.

DuckDB sütunlu bazadır və bütün cədvəli aqreqasiya edən sorğuda ART indeksi istifadə etmir: hər halda bütün sətirləri oxumaq lazımdır, min/max zonemap-lar isə artıq var. Hətta `WHERE event_id = :eid` (PK) üçün də plan `Sequential Scan` göstərdi. Nəticə: bu datada və DuckDB-də indeks sürət vermir. Tam planlar `results/explain_before.txt` və `results/explain_after.txt` fayllarındadır.

## 6. SQL injection (lokal `test_injection.duckdb`)
- Sətir birləşdirmə ilə `"Xətai' OR '1'='1"` girişi WHERE şərtini `... AND home_branch = 'Xətai' OR '1'='1'` formasına saldı. Nəticədə 268 əvəzinə **847 sətir** qayıtdı: bütün filiallar, hətta qeyri-cari SCD versiyaları da, çünki `OR` `is_current` şərtini də aradan qaldırdı.
- Parametrli sorğu (`:branch`) ilə eyni giriş adi mətn kimi qəbul olundu və **0 sətir** qaytardı. Normal `Xətai` girişi isə yenə 268 sətir verdi.

## Məsləhətlərdən öyrəndiklərim
- **Mermaid `erDiagram`:** sxem kod kimi Git-də saxlanılır və GitHub onu özü çəkir.
- **`range` ilə `dim_date`:** 332 sətir bir INSERT … SELECT ilə yarandı, Python dövrü lazım olmadı.
- **`QUALIFY`:** top-3 sorğusunda pəncərə funksiyasını alt sorğusuz filtrlədi.

Rəqəmlər bu kompüterdə alınıb (DuckDB 2.0.1, SQLAlchemy 2.1.10). Ekranlar `screenshots/` qovluğundadır.
