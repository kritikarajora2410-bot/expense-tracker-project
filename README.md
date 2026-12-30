# Personal Expense Tracker and Budget Dashboard (Project 9)

## Problem statement
A student spending through UPI, cash and card cannot easily see where money goes or when a
category exceeds its budget. This project cleans expense records, categorises them, stores them
in Oracle, flags budget breaches with PL/SQL and reports them in Power BI.

## KPI definitions
| KPI | Definition |
|---|---|
| Net spend | Sum of all amounts; refunds are negative |
| Budget used % | Net spend / budget for the selected months and categories |
| Average daily spend | Net spend / calendar days |
| Breaches | Category-months where net spend is above the monthly budget |
| Refunds | Total value of refund entries |

## Star schema
```mermaid
erDiagram
  DIM_CATEGORY ||--o{ FACT_EXPENSE : classifies
  DIM_CATEGORY { number category_id PK
    string category_name
    number monthly_budget }
  FACT_EXPENSE { string txn_id PK
    date txn_date
    number category_id FK
    string merchant
    number amount
    string payment_mode
    string entry_type }
```
In Power BI a Calendar table is the second dimension. BUDGET_ALERT holds the PL/SQL output.

## How to run
1. `pip install pandas matplotlib`
2. `python python/generate_data.py`
3. `python python/clean_and_analyse.py`
4. In SQL Developer, use an empty schema and run `sql/01` to `sql/04` in order (F5).
5. Follow `powerbi/BUILD_GUIDE.md`.

## Test cases
| Case | Handling | Where to check |
|---|---|---|
| Uncategorised expense | Unknown or blank merchant goes to "Uncategorised" | last query in sql/03 |
| Refund entries | Kept as negative, reduce monthly spend | data quality report |
| Month-end boundary dates | First and last day of every month are included | monthly totals |
| Duplicates, bad dates, blank amount | Removed or rejected | data/rejected_rows.csv |

## Assumptions
Data is synthetic (fixed random seed). Budgets are sample values; edit BUDGET in the cleaning script.

## Acceptance check
Monthly totals in Python, the Oracle query and Power BI should match. BUDGET_ALERT should match
data/python_breaches.csv.
