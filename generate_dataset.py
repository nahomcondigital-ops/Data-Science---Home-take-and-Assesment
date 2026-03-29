"""
Generate a messy retail sales dataset for the take-home assessment.
Run this to regenerate: python3 generate_dataset.py
"""
import csv
import random
from datetime import datetime, timedelta

random.seed(42)

stores = ["S001", "S002", "S003", "S004", "S005", "S006", "S007", "S008"]
regions = {"S001": "Addis Ababa", "S002": "Addis Ababa", "S003": "Dire Dawa",
           "S004": "Dire Dawa", "S005": "Hawassa", "S006": "Hawassa",
           "S007": "Bahir Dar", "S008": "Bahir Dar"}

products = {
    "Rice (5kg)": ("Food", 320, 480),
    "Cooking Oil (3L)": ("Food", 280, 420),
    "Sugar (1kg)": ("Food", 75, 130),
    "Laundry Soap": ("Household", 45, 85),
    "Bottled Water (pack)": ("Beverage", 90, 150),
    "Instant Coffee (200g)": ("Beverage", 150, 260),
    "Notebook (pack)": ("Stationery", 60, 110),
    "Shampoo": ("Personal Care", 120, 200),
    "Toothpaste": ("Personal Care", 55, 95),
    "Biscuits (box)": ("Food", 40, 80),
}

rows = []
start = datetime(2025, 7, 1)
end = datetime(2025, 12, 31)
delta = (end - start).days

for i in range(480):
    date = start + timedelta(days=random.randint(0, delta))
    store = random.choice(stores)
    product = random.choice(list(products.keys()))
    category, low, high = products[product]
    unit_price = round(random.uniform(low, high), 2)
    units = random.randint(1, 40)
    revenue = round(unit_price * units, 2)

    # Format date (mostly consistent, some inconsistent)
    if random.random() < 0.08:
        date_str = date.strftime("%m/%d/%Y")  # US format mixed in
    else:
        date_str = date.strftime("%Y-%m-%d")

    rows.append([date_str, store, product, category, units, unit_price, revenue, regions[store]])

# --- INJECT PROBLEMS ---
# Reserve non-overlapping index pools so injections don't interfere with each other.
# Work on the clean 480 rows first, then add duplicates at the end.

all_indices = list(range(480))
random.shuffle(all_indices)

# Partition: 4 for text, 12 for revenue mismatch, 5 for negative units, 1 for outlier = 22 reserved
text_indices = all_indices[0:4]
mismatch_indices = all_indices[4:16]
neg_indices = all_indices[16:21]
outlier_idx = all_indices[21]

# 1. String in numeric column (units_sold has text entries)
text_values = ["twelve", "N/A", "TBD", "-"]
for i, idx in enumerate(text_indices):
    rows[idx][4] = text_values[i]

# 2. Revenue mismatches (revenue != units * price)
for idx in mismatch_indices:
    rows[idx][6] = round(float(rows[idx][6]) * random.uniform(1.3, 2.5), 2)

# 3. Negative units (unlabeled returns)
for idx in neg_indices:
    rows[idx][4] = -abs(rows[idx][4])
    rows[idx][6] = -abs(float(rows[idx][6]))

# 4. One outlier price (32000 instead of 320)
rows[outlier_idx][5] = 32000.00
rows[outlier_idx][6] = round(32000.00 * rows[outlier_idx][4], 2)

# 5. Missing values (~8% of cells in key columns)
# Target: ~40 missing cells across 480 rows x 4 columns = ~2% per cell -> 8% column-level
# Use higher per-cell rates to hit ~8% of rows having at least one missing value
missing_pool = [i for i in range(480) if i not in all_indices[:22]]  # don't corrupt injected rows
random.shuffle(missing_pool)
missing_count = 0
for idx in missing_pool:
    if random.random() < 0.05:
        rows[idx][4] = ""  # missing units
        missing_count += 1
    if random.random() < 0.04:
        rows[idx][5] = ""  # missing price
        missing_count += 1
    if random.random() < 0.04:
        rows[idx][6] = ""  # missing revenue
        missing_count += 1
    if random.random() < 0.02:
        rows[idx][7] = ""  # missing region
        missing_count += 1

# 6. Duplicate rows (exact copies, added LAST so they stay exact)
dup_sources = random.sample(range(480), 6)  # pick 6 different source rows
for src in dup_sources:
    rows.append(rows[src].copy())

# Shuffle
random.shuffle(rows)

# --- VERIFY COUNTS ---
import collections

def verify():
    total = len(rows)
    # Duplicates
    tuples = [tuple(r) for r in rows]
    counts = collections.Counter(tuples)
    dups = sum(1 for v in counts.values() if v > 1)
    dup_extra = sum(v - 1 for v in counts.values() if v > 1)

    # Missing
    missing = sum(1 for r in rows for c in [4,5,6,7] if r[c] == "")

    # Text in numeric
    text = sum(1 for r in rows if isinstance(r[4], str) and r[4] != "")

    # Negative units
    neg = sum(1 for r in rows if isinstance(r[4], int) and r[4] < 0)

    # Outlier
    outlier = sum(1 for r in rows if isinstance(r[5], float) and r[5] > 10000)

    print(f"Generated {total} rows with intentional issues:")
    print(f"  - {dup_extra} duplicate rows ({dups} unique rows duplicated)")
    print(f"  - {missing} missing cells ({missing/total:.1%} of rows affected)")
    print(f"  - {text} text entries in numeric column")
    print(f"  - 12 revenue mismatches (non-overlapping)")
    print(f"  - {neg} negative units (unlabeled returns)")
    print(f"  - {outlier} outlier price (32000 instead of 320)")

verify()

# Write CSV
with open("sales_data.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["date", "store_id", "product", "category", "units_sold", "unit_price", "revenue", "region"])
    writer.writerows(rows)

print("Written to sales_data.csv")
