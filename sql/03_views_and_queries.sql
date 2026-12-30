CREATE OR REPLACE VIEW v_month_category AS
SELECT TRUNC(f.txn_date,'MM') AS month_start, c.category_name,
       SUM(f.amount) AS spent, c.monthly_budget
FROM fact_expense f JOIN dim_category c ON c.category_id = f.category_id
GROUP BY TRUNC(f.txn_date,'MM'), c.category_name, c.monthly_budget;

-- Monthly totals (reconcile with data/python_monthly_totals.csv)
SELECT TO_CHAR(txn_date,'YYYY-MM') AS month, SUM(amount) AS net_spend
FROM fact_expense GROUP BY TO_CHAR(txn_date,'YYYY-MM') ORDER BY month;

-- Month-on-month change (window function)
SELECT month_start, SUM(spent) AS net_spend,
       SUM(spent) - LAG(SUM(spent)) OVER (ORDER BY month_start) AS change_vs_prev
FROM v_month_category GROUP BY month_start ORDER BY month_start;

-- Top category in each month
SELECT month_start, category_name, spent FROM (
  SELECT v.*, RANK() OVER (PARTITION BY month_start ORDER BY spent DESC) AS rnk
  FROM v_month_category v) WHERE rnk = 1 ORDER BY month_start;

-- Uncategorised entries to review
SELECT f.* FROM fact_expense f JOIN dim_category c ON c.category_id = f.category_id
WHERE c.category_name = 'Uncategorised';
