-- b) Hər ayın top-3 filmi (satılan bilet sayına görə)
-- RANK seçildi: bərabər bilet sayında filmlər eyni yeri bölüşür, amma sonrakı yer
-- atlanır (1,1,3), ona görə "top-3" 3 mövqedən artıq yer yaratmır.
-- DENSE_RANK (1,1,2,3) bərabərliklərdə ayda daha çox film qaytarardı (REPORT.md).
WITH film_month AS (
    SELECT d.month, fl.title, SUM(f.quantity) AS tickets, SUM(f.revenue) AS revenue
    FROM fact_ticket_sales f
    JOIN dim_date d USING (date_key)
    JOIN dim_film fl USING (film_key)
    GROUP BY d.month, fl.title
)
SELECT month, title, tickets, revenue,
       RANK()       OVER (PARTITION BY month ORDER BY tickets DESC) AS rnk,
       DENSE_RANK() OVER (PARTITION BY month ORDER BY tickets DESC) AS dense_rnk
FROM film_month
QUALIFY rnk <= 3
ORDER BY month, rnk, title;
