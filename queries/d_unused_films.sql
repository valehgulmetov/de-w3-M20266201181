-- d) Heç vaxt istifadə olunmamış (bileti satılmamış) filmlər — anti-join
SELECT fl.film_id, fl.title, fl.category, fl.price
FROM dim_film fl
LEFT JOIN fact_ticket_sales f ON f.film_key = fl.film_key
WHERE f.film_key IS NULL
ORDER BY fl.film_id;
