-- d) yoxlama: anti-join boşdursa, səbəbi — filmlərin hamısı satılıb.
-- NOT EXISTS ilə eyni anti-join + :branch filialında heç vaxt göstərilməyən filmlər
SELECT
    (SELECT COUNT(*) FROM dim_film) AS films_total,
    (SELECT COUNT(DISTINCT film_key) FROM fact_ticket_sales) AS films_sold,
    (SELECT COUNT(*) FROM dim_film fl
      WHERE NOT EXISTS (SELECT 1 FROM fact_ticket_sales f WHERE f.film_key = fl.film_key)) AS never_sold,
    (SELECT COUNT(*) FROM dim_film fl
      WHERE NOT EXISTS (SELECT 1 FROM fact_ticket_sales f JOIN dim_branch b USING (branch_key)
                        WHERE f.film_key = fl.film_key AND b.branch_name = :branch)) AS never_sold_in_branch,
    (SELECT MIN(cnt) FROM (SELECT COUNT(*) AS cnt FROM fact_ticket_sales GROUP BY film_key)) AS min_events_per_film;
