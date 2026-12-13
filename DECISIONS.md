# Qərar jurnalı · M20266201181

## Q0. Generatora hansı ID verilir
- **Seçim:** `python gen_w3.py 20266201181`.
- **Rədd edilən:** `M20266201181`.
- **Niyə:** generator `int()` istifadə edir və "M" ilə `ValueError` verir. 1-ci və 2-ci həftədə də eyni qayda ilə işlədim.

## Q1. Fakt cədvəlinin dənəvərliyi
- **Seçim:** bir sətir = bir bilet alışı (`event_id`), `quantity` ölçü kimi saxlanılır.
- **Rədd edilən:** (a) bir sətir = bir bilet, yəni alışı `quantity` qədər açmaq; (b) gün × film × filial üzrə aqreqat.
- **Niyə:** (a) 25 000 sətri 62 725-ə çıxarardı (cəmi bilet sayı), amma yeni məlumat verməzdi. (b) tamaşaçını itirərdi, onda SCD2 və tamaşaçı analizi mümkün olmazdı. Ən aşağı mənbə dənəvərliyi hər iki tələbi ödəyir.

## Q2. Surroqat açar
- **Seçim:** `dim_viewer.viewer_key`, SEQUENCE ilə yaradılan surroqat açar. `person_id` təbii açar kimi ayrıca sütunda qalır.
- **Rədd edilən:** `person_id`-ni PK etmək.
- **Niyə:** SCD2-də bir tamaşaçının bir neçə versiyası olur. #195-in 3 versiyası var, ona görə `person_id` unikal deyil. Fakt cədvəli versiyaya `viewer_key` ilə bağlanır. `dim_film` və `dim_branch`-də dəyişiklik yoxdur, orada sadəlik üçün açar təbii id-yə bərabərdir.

## Q3. SCD tipi
- **Seçim:** `dim_viewer` üçün SCD tip 2, yarımaçıq aralıq `[valid_from, valid_to)`, `valid_to = 9999-12-31`, `is_current`. İlkin versiyaların `valid_from` tarixi `2026-01-01`-dir, yəni data aralığının başlanğıcı.
- **Rədd edilən:** SCD1 (üstündən yazmaq) və SCD3 (`previous_branch` sütunu).
- **Niyə:** SCD1 filial gəlirini yerdəyişdirir: Səbail +6 401.79, Nərimanov −3 444.83 (REPORT §5e). SCD3 yalnız bir əvvəlki dəyəri saxlayır, #195-in isə 2 dəyişikliyi var. Dəyişiklik cari versiyadan fərqlənmirsə, yeni versiya yaradılmır: 4 belə hal oldu.

## Q4. Fakt cədvəli nə vaxt qurulur
- **Seçim:** ölçülər yüklənir, sonra SCD2 tətbiq olunur, ən sonda `build_fact.py` faktı point-in-time join ilə qurur.
- **Rədd edilən:** faktı əvvəl yükləyib SCD2-dən sonra `UPDATE` ilə yenidən bağlamaq.
- **Niyə:** DuckDB xarici açarla istinad olunan sətri yeniləməyə icazə vermir ("Violates foreign key constraint … still referenced"). FK-ları silmək tapşırığın tələbinə ziddir. Fakt hər dəfə tam yenidən qurulur, 25 000 sətir üçün bu saniyədən azdır.

## Q5. Top-3 üçün RANK və DENSE_RANK
- **Seçim:** `RANK`.
- **Rədd edilən:** `DENSE_RANK` və `ROW_NUMBER`.
- **Niyə:** bilet sayında bərabərlik çoxdur. `DENSE_RANK <= 3` 53 sətir verir, yanvarda 6 film. `RANK <= 3` isə 45 sətir verir və "ilk 3 yer" mənasını saxlayır. `ROW_NUMBER` bərabər filmlərdən birini təsadüfi atardı.

## Q6. İndeks
- **Seçim:** `fact(date_key)` və `fact(film_key)` üzərində indeks yaradıldı və ölçüldü. Nəticə: plan dəyişmədi.
- **Rədd edilən:** indekslərin sürət verdiyini iddia etmək.
- **Niyə:** EXPLAIN ANALYZE hər iki halda `Sequential Scan` göstərdi və fərq səs-küy səviyyəsindədir (Total Time hər iki halda 8.90 ms, median 10.02 → 9.55 ms). DuckDB-də analitik sorğular üçün indeks lazım deyil.
