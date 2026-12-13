# AI istifadəsi

**Alət:** Claude (Anthropic), Claude Code tətbiqi.

**Harada istifadə olunub:**
- Mühitin qurulması.
- `schema.sql`, `src/` qovluğundakı yükləmə və SCD2 kodu, `queries/` sorğuları, EXPLAIN ANALYZE və SQL injection skriptləri.
- `REPORT.md` və `DECISIONS.md` mətninin qaralaması.
- Ekran görüntülərinin çəkilməsi.

Bütün rəqəmlər bu kompüterdə işlədilən sorğuların real nəticəsidir.

**Necə yoxladım:**
- SCD2 versiya aralıqlarının üst-üstə düşmədiyini yoxladım (0).
- Hər fakt sətrinin öz versiyasının aralığına düşdüyünü yoxladım (0 uyğunsuzluq).
- SCD1 və SCD2 gəlir cəmlərinin eyni (1 347 774.88) olduğunu yoxladım.

**Müdafiədə izah etməli olduğum yerlər:** hər sorğu (`queries/*.sql`), pəncərə funksiyaları (`RANK`, `DENSE_RANK`, `LAG`), SCD2 məntiqi (`src/scd2.py`) və fakt cədvəlinin niyə SCD2-dən sonra qurulduğu.
