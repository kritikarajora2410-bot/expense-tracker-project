CREATE OR REPLACE PROCEDURE check_budget AS
BEGIN
  DELETE FROM budget_alert;   -- safe to re-run
  FOR r IN (SELECT * FROM v_month_category WHERE spent > monthly_budget) LOOP
    INSERT INTO budget_alert VALUES (r.month_start, r.category_name, r.spent, r.monthly_budget);
  END LOOP;
  COMMIT;
END;
/

BEGIN
  check_budget;
END;
/

SELECT TO_CHAR(month_start,'YYYY-MM') AS month, category_name, spent, budget,
       spent - budget AS over_by
FROM budget_alert ORDER BY month_start, over_by DESC;
