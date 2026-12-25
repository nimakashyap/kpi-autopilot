"""Turns order data into sales KPIs and an HTML email.

Run it:   python kpi_report.py            (report for 3 pm)
          python kpi_report.py --hour 18  (report for 6 pm)

Uses only the Python standard library. The look of the email is in
email_template.py.
"""
import argparse
import csv
from datetime import date, timedelta
from pathlib import Path

from email_template import render_email

HERE = Path(__file__).parent
DATA = HERE / "sample_sales.csv"
OUTPUT = HERE / "sample_email.html"
DAILY_TARGET = 750_000  # made-up target for the sample data


def load_orders():
    with DATA.open(encoding="utf-8") as f:
        orders = list(csv.DictReader(f))
    for o in orders:
        o["date"] = date.fromisoformat(o["date"])
        for field in ("hour", "items", "sales", "discount", "cost", "returned"):
            o[field] = int(o[field])
    return orders


def change(now, before):
    """Percentage change, or None when there is nothing to compare with."""
    return round((now - before) / before * 100, 1) if before else None


def share(part, whole):
    return round(part / whole * 100, 1) if whole else 0


def summarise(orders, first_seen, start):
    """The main KPIs for any set of orders. New customers placed their first order on or after `start`."""
    sales = sum(o["sales"] for o in orders)
    items = sum(o["items"] for o in orders)
    discount = sum(o["discount"] for o in orders)
    count = len(orders)
    customers = {o["customer_id"] for o in orders}
    new = {c for c in customers if first_seen[c] >= start}
    return {
        "sales": sales,
        "orders": count,
        "customers": len(customers),
        "new_customers": len(new),
        "new_customer_pct": share(len(new), len(customers)),
        "returning_sales_pct": share(sum(o["sales"] for o in orders if o["customer_id"] not in new), sales),
        "items": items,
        "average_order": round(sales / count) if count else 0,
        "basket_size": round(items / count, 2) if count else 0,
        "sales_per_customer": round(sales / len(customers)) if customers else 0,
        "margin_pct": share(sales - sum(o["cost"] for o in orders), sales),
        "discount_pct": share(discount, sales + discount),
        "return_pct": share(sum(o["returned"] for o in orders), count),
    }


def get_kpis(hour=15):
    """Every KPI in the report, for the latest day up to `hour` (1 to 24)."""
    if not 1 <= hour <= 24:
        raise ValueError("hour must be between 1 and 24")
    orders = load_orders()
    today = max(o["date"] for o in orders)
    first_seen = {}
    for o in orders:  # the file is in date order
        first_seen.setdefault(o["customer_id"], o["date"])

    def days(start, end, until=24):
        """Orders from start to end. `until` cuts the last day off at an hour."""
        return [o for o in orders if start <= o["date"] <= end and (o["date"] < end or o["hour"] < until)]

    def period(start, end, until=24):
        return summarise(days(start, end, until), first_seen, start)

    day = timedelta(days=1)
    yesterday, week_ago = today - day, today - 7 * day
    now = period(today, today, hour)
    last_week = period(week_ago, week_ago, hour)

    # Calendar periods
    month_start = today.replace(day=1)
    last_month_end = month_start - day
    last_month_start = last_month_end.replace(day=1)
    month_before_end = last_month_start - day
    same_day_last_month = min(last_month_start + (today - month_start), last_month_end)
    recent = (today - 7 * day, yesterday)
    previous = (today - 14 * day, today - 8 * day)
    this_monday = today - today.weekday() * day
    last_monday = this_monday - 7 * day
    # "Last week" and "last month" stop at the same point as this week and month, so growth is like for like
    comparison = {
        "today": now,
        "this_week": period(this_monday, today, hour),
        "last_week": period(last_monday, week_ago, hour),
        "this_month": period(month_start, today, hour),
        "last_month": period(last_month_start, same_day_last_month, hour),
    }
    full_last_month = period(last_month_start, last_month_end)
    full_month_before = period(month_before_end.replace(day=1), month_before_end)

    # The last eight full weeks, Monday to Sunday, plus one more for the first comparison
    totals = []
    for n in range(9, 0, -1):
        monday = this_monday - 7 * n * day
        totals.append((monday, sum(o["sales"] for o in days(monday, monday + 6 * day))))
    weeks = [
        {"week_starting": monday.isoformat(), "sales": sales, "change_pct": change(sales, totals[i][1])}
        for i, (monday, sales) in enumerate(totals[1:])
    ]

    def split(field):
        """Last 7 full days against the 7 before, for each store or category."""
        result, total = {}, sum(o["sales"] for o in days(*recent))
        for name in sorted({o[field] for o in orders}):
            a = summarise([o for o in days(*recent) if o[field] == name], first_seen, recent[0])
            b = summarise([o for o in days(*previous) if o[field] == name], first_seen, previous[0])
            result[name] = {**a, "share_pct": share(a["sales"], total),
                            "change_pct": change(a["sales"], b["sales"])}
        return dict(sorted(result.items(), key=lambda x: -x[1]["sales"]))

    def hourly(d, h):
        return sum(o["sales"] for o in orders if o["date"] == d and o["hour"] == h)

    full_day_last_week = period(week_ago, week_ago)["sales"]
    compared = ("sales", "orders", "customers", "average_order", "basket_size", "items", "sales_per_customer")
    return {
        "date": today.isoformat(),
        "hour": hour,
        "today": now,
        "change_vs_last_week_pct": {name: change(now[name], last_week[name]) for name in compared},
        "points_vs_last_week": {
            name: round(now[name] - last_week[name], 1) for name in ("margin_pct", "discount_pct", "new_customer_pct")
        },
        "daily_target": DAILY_TARGET,
        "target_pct": share(now["sales"], DAILY_TARGET),
        "forecast": round(full_day_last_week * now["sales"] / last_week["sales"]) if last_week["sales"] else None,
        "comparison": comparison,
        "full_last_month": {"month": last_month_start.isoformat(), "sales": full_last_month["sales"],
                            "change_pct": change(full_last_month["sales"], full_month_before["sales"])},
        "weeks": weeks,
        "hours": [
            {"hour": h, "today": hourly(today, h), "last_week": hourly(week_ago, h)}
            for h in range(max(0, hour - 8), hour)
        ],
        "categories": split("category"),
        "stores": split("store"),
    }


def main():
    parser = argparse.ArgumentParser(description="Create the sales KPI email")
    parser.add_argument("--hour", type=int, default=15, help="report time, 1 to 24 (default 15)")
    args = parser.parse_args()
    try:
        kpis = get_kpis(args.hour)
    except ValueError as error:
        parser.error(str(error))
    OUTPUT.write_text(render_email(kpis), encoding="utf-8")
    today = kpis["today"]
    print(f"Sales {today['sales']:,} | orders {today['orders']:,} | customers {today['customers']:,}")
    print(f"Email saved to {OUTPUT}")


if __name__ == "__main__":
    main()
