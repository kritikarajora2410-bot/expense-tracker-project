"""Cleans the raw CSV, categorises expenses, writes Oracle load script and reports."""
from pathlib import Path
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA, DOCS, SQL = ROOT / "data", ROOT / "docs", ROOT / "sql"

CATEGORY = {"Swiggy": "Food", "Zomato": "Food", "College Canteen": "Food", "Uber": "Transport",
            "Delhi Metro": "Transport", "Amazon": "Shopping", "Myntra": "Shopping",
            "Jio Recharge": "Bills", "Electricity Bill": "Bills", "BookMyShow": "Entertainment",
            "Stationery Shop": "Education", "Apollo Pharmacy": "Health", "Local Kirana": "Groceries"}
BUDGET = {"Food": 8000, "Transport": 2500, "Shopping": 5000, "Bills": 2000,
          "Entertainment": 1200, "Education": 1000, "Health": 800, "Groceries": 1500,
          "Uncategorised": 800}

raw = pd.read_csv(DATA / "raw_expenses.csv", dtype=str)
df = raw.drop_duplicates().copy()
n_dup = len(raw) - len(df)

iso = pd.to_datetime(df.txn_date, format="%Y-%m-%d", errors="coerce")
dmy = pd.to_datetime(df.txn_date, format="%d/%m/%Y", errors="coerce")
n_dmy = int(dmy.notna().sum())
df["txn_date"] = iso.fillna(dmy)
df["amount"] = pd.to_numeric(df.amount, errors="coerce")

bad = df.txn_date.isna() | df.amount.isna()
rejected = raw.loc[df.index[bad]]
rejected.to_csv(DATA / "rejected_rows.csv", index=False)
df = df[~bad].copy()

df["merchant"] = df.merchant.fillna("Unknown").str.strip()
df["category"] = df.merchant.map(CATEGORY).fillna("Uncategorised")
df["entry_type"] = df.amount.map(lambda a: "REFUND" if a < 0 else "EXPENSE")
df = df.sort_values(["txn_date", "txn_id"])
assert df.txn_id.is_unique, "duplicate transaction IDs remain"
df.to_csv(DATA / "clean_expenses.csv", index=False, date_format="%Y-%m-%d")

budget = pd.DataFrame(BUDGET.items(), columns=["category", "monthly_budget"])
budget.to_csv(DATA / "budget.csv", index=False)

df["month"] = df.txn_date.dt.strftime("%Y-%m")
monthly = df.groupby("month").amount.sum()
by_cat = df.groupby("category").amount.sum().sort_values(ascending=False)
mc = df.groupby(["month", "category"]).amount.sum().reset_index().merge(budget, on="category")
breach = mc[mc.amount > mc.monthly_budget].copy()
breach["over_by"] = breach.amount - breach.monthly_budget
monthly.to_csv(DATA / "python_monthly_totals.csv")
breach.to_csv(DATA / "python_breaches.csv", index=False)

# Oracle load script
q = lambda s: "'" + str(s).replace("'", "''") + "'"
lines = ["SET DEFINE OFF"]
ids = {c: i for i, c in enumerate(BUDGET, 1)}
lines += [f"INSERT INTO dim_category VALUES ({ids[c]}, {q(c)}, {b});" for c, b in BUDGET.items()]
lines += [f"INSERT INTO fact_expense VALUES ({q(r.txn_id)}, DATE '{r.txn_date:%Y-%m-%d}', {ids[r.category]}, "
          f"{q(r.merchant)}, {r.amount:.2f}, {q(r.payment_mode)}, {q(r.entry_type)});" for r in df.itertuples()]
(SQL / "02_load.sql").write_text("\n".join(lines + ["COMMIT;"]) + "\n")

DOCS.joinpath("data_quality_report.md").write_text(f"""# Data quality report

| Check | Result |
|---|---|
| Raw rows | {len(raw)} |
| Exact duplicates removed | {n_dup} |
| Rows rejected (bad date or missing amount) | {len(rejected)} |
| Clean rows | {len(df)} |
| DD/MM/YYYY dates converted | {n_dmy} |
| Refund entries kept (negative) | {(df.entry_type == 'REFUND').sum()} |
| Uncategorised transactions | {(df.category == 'Uncategorised').sum()} |

Row check: {len(raw)} - {n_dup} - {len(rejected)} = {len(df)}
""")
assert len(raw) - n_dup - len(rejected) == len(df)

total = df.amount.sum()
top = by_cat.index[0]
DOCS.joinpath("insights.md").write_text(f"""# Insights (sample data, 2025)

- Net spend for the year was Rs {total:,.0f}, an average of Rs {total/12:,.0f} a month.
- {top} was the largest category at Rs {by_cat.iloc[0]:,.0f} ({by_cat.iloc[0]/total:.0%} of net spend).
- The highest month was {monthly.idxmax()} (Rs {monthly.max():,.0f}); the lowest was {monthly.idxmin()} (Rs {monthly.min():,.0f}).
- There were {len(breach)} category-month budget breaches. Most frequent: {breach.category.value_counts().index[0]}.

The data is synthetic, so these figures show that the method works. They do not describe real behaviour.
""")

fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
ax[0].pie(by_cat, labels=by_cat.index, autopct="%1.0f%%", textprops={"fontsize": 8}); ax[0].set_title("Net spend by category")
ax[1].plot(monthly.index.str[-2:], monthly.values, marker="o"); ax[1].set_title("Monthly net spend, 2025 (Rs)"); ax[1].set_ylim(0)
plt.tight_layout(); plt.savefig(DOCS / "charts.png", dpi=130)
print(f"clean={len(df)} total={total:,.0f} breaches={len(breach)}")
