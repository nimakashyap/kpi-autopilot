"""Turns hourly sales data into KPIs and an HTML email.

Run it:   python kpi_report.py            (report for 3 pm)
          python kpi_report.py --hour 18  (report for 6 pm)

Uses only the Python standard library.
"""
import argparse
import csv
from collections import defaultdict
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data" / "sample_sales.csv"
OUTPUT = HERE / "docs" / "sample_email.html"
DAILY_TARGET = 1_000_000  # made-up target for the sample data

DARK, CREAM, GREEN, ORANGE, MUTED = "#3e2316", "#f6ede5", "#b7c99b", "#d9975c", "#6b4a38"


def load_rows():
    with DATA.open(encoding="utf-8") as f:
        return [
            {**r, "hour": int(r["hour"]), "orders": int(r["orders"]), "sales": int(r["sales"])}
            for r in csv.DictReader(f)
        ]


def change(now, before):
    """Percentage change, or None when there is nothing to compare with."""
    return round((now - before) / before * 100, 1) if before else None


def get_kpis(hour=15):
    """KPIs for the latest day, counting every full hour before `hour`,
    compared with the same hours of the day before."""
    if not 1 <= hour <= 24:
        raise ValueError("hour must be between 1 and 24")
    rows = load_rows()
    yesterday, today = sorted({r["date"] for r in rows})[-2:]
    now = [r for r in rows if r["date"] == today and r["hour"] < hour]
    before = [r for r in rows if r["date"] == yesterday and r["hour"] < hour]

    def total(data, field):
        return sum(r[field] for r in data)

    def by(data, field):
        sums = defaultdict(int)
        for r in data:
            sums[r[field]] += r["sales"]
        return sums

    sales, sales_before = total(now, "sales"), total(before, "sales")
    orders, orders_before = total(now, "orders"), total(before, "orders")
    average = round(sales / orders) if orders else 0
    average_before = round(sales_before / orders_before) if orders_before else 0
    category_now, category_before = by(now, "category"), by(before, "category")
    hourly = by(now, "hour")

    return {
        "date": today,
        "hour": hour,
        "sales": sales,
        "sales_change_pct": change(sales, sales_before),
        "orders": orders,
        "orders_change_pct": change(orders, orders_before),
        "average_order": average,
        "average_order_change_pct": change(average, average_before),
        "daily_target": DAILY_TARGET,
        "target_pct": round(sales / DAILY_TARGET * 100, 1),
        "sales_by_store": dict(sorted(by(now, "store").items(), key=lambda x: -x[1])),
        "sales_by_category": {
            name: {"today": value, "yesterday": category_before[name]}
            for name, value in sorted(category_now.items(), key=lambda x: -x[1])
        },
        "last_hours": [{"hour": h, "sales": hourly[h]} for h in range(max(0, hour - 6), hour)],
    }


def clock(hour):
    return f"{hour % 12 or 12} {'am' if hour % 24 < 12 else 'pm'}"


def money(value):
    return f"&#8377;{value:,}"


def badge(pct):
    if pct is None:
        return "No comparison yet"
    if pct == 0:
        return "Same as yesterday"
    return f"{'&#9650; Up' if pct > 0 else '&#9660; Down'} {abs(pct)}% vs yesterday"


def card(label, value, note):
    return (
        f'<td width="50%" style="padding:6px"><table role="presentation" width="100%" cellpadding="0" '
        f'cellspacing="0" style="background:{CREAM}"><tr><td style="padding:16px">'
        f'<div style="font-size:14px;color:{MUTED}">{label}</div>'
        f'<div style="font-size:26px;font-weight:bold;color:{DARK};padding:4px 0">{value}</div>'
        f'<div style="font-size:13px;color:{MUTED}">{note}</div></td></tr></table></td>'
    )


def bar(label, value, biggest, colour, note=""):
    """One bar made from table cells, because many email apps ignore SVG and modern CSS."""
    width = max(1, round(value / biggest * 100)) if biggest else 1
    rest = f'<td style="font-size:0">&nbsp;</td>' if width < 100 else ""
    return (
        f'<tr><td width="90" style="font-size:14px;color:{DARK};padding:5px 0">{escape(label)}</td>'
        f'<td style="padding:5px 8px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
        f'<td width="{width}%" height="16" style="background:{colour};font-size:0">&nbsp;</td>{rest}</tr></table></td>'
        f'<td width="150" align="right" style="font-size:14px;color:{DARK};padding:5px 0">{money(value)}{note}</td></tr>'
    )


def section(title, rows):
    return (
        f'<tr><td style="padding:18px 30px 0"><div style="font-size:17px;font-weight:bold;color:{DARK};'
        f'padding-bottom:6px">{title}</div><table role="presentation" width="100%" cellpadding="0" '
        f'cellspacing="0">{rows}</table></td></tr>'
    )


def render_email(k):
    """Builds the HTML email: tables and inline styles only, so it holds up in Outlook."""
    stores = k["sales_by_store"]
    categories = k["sales_by_category"]
    hours = k["last_hours"]
    top_store = max(stores.values(), default=0)
    top_category = max((c["today"] for c in categories.values()), default=0)
    top_hour = max((h["sales"] for h in hours), default=0)

    hour_rows = "".join(bar(clock(h["hour"]), h["sales"], top_hour, GREEN) for h in hours)
    store_rows = "".join(bar(s, v, top_store, ORANGE) for s, v in stores.items())
    category_rows = ""
    for name, c in categories.items():
        pct = change(c["today"], c["yesterday"])
        note = "" if pct is None else f' <span style="color:{MUTED}">({pct:+}%)</span>'
        category_rows += bar(name, c["today"], top_category, DARK, note)

    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Hourly KPI report</title></head>
<body style="margin:0;padding:0;background:#eee6de;font-family:Segoe UI,Arial,sans-serif">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:20px 8px">
<table role="presentation" width="640" cellpadding="0" cellspacing="0" style="max-width:640px;width:100%;background:#ffffff">
<tr><td style="background:{DARK};padding:26px 30px">
<div style="font-size:26px;font-weight:bold;color:#ffffff">Hourly KPI report</div>
<div style="font-size:15px;color:#f0e0d2;padding-top:4px">{k["date"]}, sales up to {clock(k["hour"])}</div></td></tr>
<tr><td style="padding:18px 24px 0"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">
<tr>{card("Sales today", money(k["sales"]), badge(k["sales_change_pct"]))}{card("Daily target reached", f'{k["target_pct"]}%', f'Target {money(k["daily_target"])}')}</tr>
<tr>{card("Orders", f'{k["orders"]:,}', badge(k["orders_change_pct"]))}{card("Average order", money(k["average_order"]), badge(k["average_order_change_pct"]))}</tr>
</table></td></tr>
{section("Sales in the last hours", hour_rows)}
{section("Sales by category, compared with yesterday", category_rows)}
{section("Sales by store", store_rows)}
<tr><td style="padding:22px 30px 26px;font-size:13px;color:{MUTED}">Sample data. &ldquo;Yesterday&rdquo; means the same hours of the day before.</td></tr>
</table></td></tr></table>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description="Create the hourly KPI email")
    parser.add_argument("--hour", type=int, default=15, help="report time, 1 to 24 (default 15)")
    args = parser.parse_args()
    try:
        kpis = get_kpis(args.hour)
    except ValueError as error:
        parser.error(str(error))
    OUTPUT.write_text(render_email(kpis), encoding="utf-8")
    print(f"Sales {kpis['sales']:,} | orders {kpis['orders']:,} | target {kpis['target_pct']}%")
    print(f"Email saved to {OUTPUT}")


if __name__ == "__main__":
    main()
