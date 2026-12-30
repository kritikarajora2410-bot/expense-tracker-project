"""Creates a reproducible sample expense CSV with deliberate data problems."""
import csv, random, calendar
from datetime import date
from pathlib import Path

random.seed(42)
DATA = Path(__file__).resolve().parents[1] / "data"
DATA.mkdir(exist_ok=True)

# merchant: (min, max, weight)
MERCHANTS = {
    "Swiggy": (150, 600, 14), "Zomato": (150, 700, 10), "College Canteen": (30, 150, 22),
    "Uber": (80, 400, 9), "Delhi Metro": (20, 60, 16), "Amazon": (200, 2500, 6),
    "Myntra": (400, 2000, 3), "Jio Recharge": (239, 349, 2), "Electricity Bill": (500, 1200, 1),
    "BookMyShow": (180, 600, 3), "Stationery Shop": (40, 300, 6), "Apollo Pharmacy": (80, 500, 3),
    "Local Kirana": (50, 400, 7), "Unknown UPI": (50, 500, 3),
}
MODES = ["UPI", "UPI", "UPI", "Cash", "Debit Card"]
names, weights = list(MERCHANTS), [v[2] for v in MERCHANTS.values()]

rows = []
for month in range(1, 13):
    last = calendar.monthrange(2025, month)[1]
    days = [1, last] + [random.randint(1, last) for _ in range(58)]  # includes boundary dates
    for d in days:
        m = random.choices(names, weights)[0]
        lo, hi, _ = MERCHANTS[m]
        rows.append([date(2025, month, d).isoformat(), m, random.randint(lo, hi), random.choice(MODES)])

for r in random.sample(rows, 15):      # refunds (negative amounts)
    rows.append([r[0], r[1], -r[2], r[3]])
dups = [list(r) for r in random.sample(rows, 12)]
for i, r in enumerate(rows, 1):
    r.insert(0, f"T{i:04d}")
ids = {tuple(r[1:]): r[0] for r in rows}
rows += [[ids[tuple(d)]] + d for d in dups]     # exact duplicate rows
for r in random.sample(rows[:700], 10):         # second date format
    y, m, d = r[1].split("-"); r[1] = f"{d}/{m}/{y}"
rows += [["T9001", "2025-02-30", "Swiggy", 200, "UPI"],   # impossible date
         ["T9002", "2025-03-10", "Uber", "", "UPI"],      # missing amount
         ["T9003", "2025-04-12", "", 120, "Cash"]]        # missing merchant
random.shuffle(rows)

with open(DATA / "raw_expenses.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["txn_id", "txn_date", "merchant", "amount", "payment_mode"]); w.writerows(rows)
print(len(rows), "raw rows written")
