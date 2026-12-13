-- a) Filial üzrə aylıq hadisə (bilet alışı) sayı və gəlir — CTE ilə
WITH monthly AS (
    SELECT b.branch_name,
           d.month,
           COUNT(*)        AS events,
           SUM(f.quantity) AS tickets,
           SUM(f.revenue)  AS revenue
    FROM fact_ticket_sales f
    JOIN dim_branch b USING (branch_key)
    JOIN dim_date d USING (date_key)
    GROUP BY b.branch_name, d.month
)
SELECT branch_name, month, events, tickets, revenue
FROM monthly
ORDER BY branch_name, month;
