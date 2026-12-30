# Power BI dashboard: build steps

1. Get Data > Text/CSV: load `data/clean_expenses.csv` (name it Expense) and `data/budget.csv` (name it Budget).
2. Modeling > New table:
   `Calendar = CALENDAR(DATE(2025,1,1), DATE(2025,12,31))`
   Add columns `Month = FORMAT('Calendar'[Date],"MMM")` and `MonthNo = MONTH('Calendar'[Date])`; sort Month by MonthNo.
3. Relationships (one-to-many): Calendar[Date] to Expense[txn_date]; Budget[category] to Expense[category].
4. Measures:

```
Net Spend = SUM(Expense[amount])
Refunds = -CALCULATE([Net Spend], Expense[entry_type]="REFUND")
Transactions = COUNTROWS(Expense)
Avg Daily Spend = DIVIDE([Net Spend], COUNTROWS('Calendar'))
Budget Amount = SUMX(VALUES('Calendar'[MonthNo]), SUM(Budget[monthly_budget]))
Budget Used % = DIVIDE([Net Spend], [Budget Amount])
Breaches =
COUNTROWS(FILTER(
    CROSSJOIN(VALUES('Calendar'[MonthNo]), VALUES(Budget[category])),
    [Net Spend] > CALCULATE(SUM(Budget[monthly_budget]))))
```

5. Page "Overview": cards for Net Spend, Budget Used %, Avg Daily Spend, Transactions, Refunds and Breaches;
   pie of Net Spend by Budget[category]; line of Net Spend and Budget Amount by Month.
6. Slicers: Month, Budget[category], Expense[payment_mode].
7. Drill-down: add a matrix with rows Budget[category] then Expense[merchant].
8. Save as `expense_dashboard.pbix`. Check that Net Spend matches the total in `docs/insights.md`.
