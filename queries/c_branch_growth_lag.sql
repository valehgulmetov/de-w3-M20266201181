-- c) Filial üzrə aylıq gəlir artımı (%) — LAG
WITH monthly AS (
    SELECT b.branch_name, d.month, SUM(f.revenue) AS revenue
    FROM fact_ticket_sales f
    JOIN dim_branch b USING (branch_key)
    JOIN dim_date d USING (date_key)
    GROUP BY b.branch_name, d.month
)
SELECT branch_name, month, revenue,
       LAG(revenue) OVER (PARTITION BY branch_name ORDER BY month) AS prev_revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (PARTITION BY branch_name ORDER BY month))
             / LAG(revenue) OVER (PARTITION BY branch_name ORDER BY month), 2) AS growth_pct
FROM monthly
ORDER BY branch_name, month;
