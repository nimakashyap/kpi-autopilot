"""Creates data/sample_sales.csv: two days of made-up hourly sales.

Nothing here comes from a real company. The random seed is fixed, so the
file is identical every time you run this script.
"""
import csv
import random
from pathlib import Path

OUT = Path(__file__).parent / "data" / "sample_sales.csv"
DAYS = {"2026-01-14": 1.00, "2026-01-15": 1.09}  # second day is a little busier
STORES = {"Store North": 1.2, "Store South": 0.9, "Online": 1.5}
CATEGORIES = {"Clothing": 850, "Footwear": 1400, "Home": 1100, "Beauty": 600}

# How busy each hour of the day is, from midnight to 11 pm
STORE_CURVE = [0] * 10 + [3, 5, 7, 8, 7, 6, 7, 9, 11, 10, 7, 3, 0, 0]
ONLINE_CURVE = [2, 1, 1, 0, 0, 1, 2, 3, 4, 5, 5, 6, 6, 6, 5, 5, 5, 6, 7, 9, 10, 9, 6, 4]


def main():
    rng = random.Random(42)
    rows = []
    for day, lift in DAYS.items():
        for hour in range(24):
            for store, size in STORES.items():
                curve = ONLINE_CURVE if store == "Online" else STORE_CURVE
                for category, price in CATEGORIES.items():
                    orders = round(curve[hour] * size * lift * rng.uniform(0.6, 1.4))
                    if orders:
                        sales = round(orders * price * rng.uniform(0.85, 1.15))
                        rows.append([day, hour, store, category, orders, sales])
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "hour", "store", "category", "orders", "sales"])
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {OUT}")


if __name__ == "__main__":
    main()
