"""Creates sample_sales.csv: made-up orders from 1 November 2025 to 15 January 2026.

One row is one order. Nothing here comes from a real company. The random
seed is fixed, so the file is identical every time you run this script.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

OUT = Path(__file__).parent / "sample_sales.csv"
FIRST_DAY, LAST_DAY = date(2025, 11, 1), date(2026, 1, 15)

STORES = {"Online": 0.46, "Store North": 0.31, "Store South": 0.23}
# share of orders, price per item, cost as a share of the price, chance of a return
CATEGORIES = {
    "Clothing": (0.28, 950, 0.52, 0.09),
    "Footwear": (0.19, 1900, 0.58, 0.08),
    "Home": (0.17, 1250, 0.61, 0.03),
    "Beauty": (0.21, 520, 0.41, 0.02),
    "Accessories": (0.15, 700, 0.45, 0.04),
}
WEEKDAYS = [0.88, 0.86, 0.92, 0.96, 1.10, 1.28, 1.18]  # Monday to Sunday
STORE_HOURS = [0] * 10 + [3, 5, 7, 8, 7, 6, 7, 9, 11, 10, 7, 3, 0, 0]
ONLINE_HOURS = [2, 1, 1, 0, 0, 1, 2, 3, 4, 5, 5, 6, 6, 6, 5, 5, 5, 6, 7, 9, 10, 9, 6, 4]


def main():
    rng = random.Random(7)
    known_customers = [f"C{n:05d}" for n in range(1, 2501)]
    order_no, rows = 0, []
    for n in range((LAST_DAY - FIRST_DAY).days + 1):
        day = FIRST_DAY + timedelta(days=n)
        festive = 1.22 if date(2025, 12, 12) <= day <= date(2025, 12, 31) else 1.0
        growth = 1 + n * 0.0022
        for _ in range(round(275 * WEEKDAYS[day.weekday()] * festive * growth * rng.uniform(0.95, 1.05))):
            store = rng.choices(list(STORES), list(STORES.values()))[0]
            hour = rng.choices(range(24), ONLINE_HOURS if store == "Online" else STORE_HOURS)[0]
            category = rng.choices(list(CATEGORIES), [c[0] for c in CATEGORIES.values()])[0]
            _, price, cost_share, return_chance = CATEGORIES[category]
            units = rng.choices([1, 2, 3, 4, 5, 6], [30, 28, 19, 12, 7, 4])[0]
            full_price = units * price * rng.uniform(0.75, 1.35)
            discount = full_price * rng.choices([0, 0.1, 0.2, 0.3], [60, 22, 13, 5])[0]
            if rng.random() < 0.30:
                customer = f"C{len(known_customers) + 1:05d}"
                known_customers.append(customer)
            else:
                customer = rng.choice(known_customers)
            order_no += 1
            rows.append([
                f"O{order_no:06d}", day.isoformat(), hour, store, category, customer, units,
                round(full_price - discount), round(discount),
                round(full_price * cost_share), int(rng.random() < return_chance),
            ])
    rows.sort(key=lambda r: (r[1], r[2], r[0]))
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["order_id", "date", "hour", "store", "category", "customer_id", "items",
                         "sales", "discount", "cost", "returned"])
        writer.writerows(rows)
    print(f"Wrote {len(rows):,} orders to {OUT}")


if __name__ == "__main__":
    main()
