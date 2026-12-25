"""The look of the KPI email: one square page with text large enough to read easily.

Only tables and inline styles are used, because Outlook and other email apps
ignore SVG charts and much of modern CSS.
"""
from datetime import date
from html import escape

DARK, CREAM, GREEN, ORANGE, MUTED = "#3e2316", "#f6ede5", "#b7c99b", "#d9975c", "#6b4a38"
SOFT, UP, DOWN = "#e3d3c5", "#3f6212", "#a63a1f"
TABLE = 'role="presentation" cellpadding="0" cellspacing="0" border="0"'

# Rows of the main table: name, field, how to write it, growth unit, good when it goes up
ROWS = [
    ("Sales", "sales", lambda v: short_money(v), "%", True),
    ("Orders", "orders", "{:,}".format, "%", True),
    ("Customers", "customers", "{:,}".format, "%", True),
    ("New customers", "new_customers", "{:,}".format, "%", True),
    ("Average order", "average_order", lambda v: money(v), "%", True),
    ("Basket size", "basket_size", "{:.2f}".format, "%", True),
    ("Items sold", "items", "{:,}".format, "%", True),
    ("Sales per customer", "sales_per_customer", lambda v: money(v), "%", True),
    ("Gross margin", "margin_pct", "{}%".format, " pts", True),
    ("Discount rate", "discount_pct", "{}%".format, " pts", False),
    ("Return rate", "return_pct", "{}%".format, " pts", False),
]


def clock(hour):
    return f"{hour % 12 or 12} {'am' if hour % 24 < 12 else 'pm'}"


def money(value):
    return f"&#8377;{value:,}"


def short_money(value):
    if value >= 1_000_000:
        return f"&#8377;{value / 1_000_000:.2f}M"
    return f"&#8377;{value / 1000:.0f}K" if value >= 1000 else f"&#8377;{value}"


def trend(value, unit="%", good_when_up=True):
    """Coloured arrow and number, readable without the colour too."""
    if value is None:
        return f'<span style="color:{MUTED}">n/a</span>'
    if value == 0:
        return f'<span style="color:{MUTED}">Same</span>'
    colour = UP if (value > 0) == good_when_up else DOWN
    return f'<span style="color:{colour};font-weight:bold">{"&#9650;" if value > 0 else "&#9660;"} {abs(value)}{unit}</span>'


def growth(now, before, unit, good_when_up):
    if unit == "%":
        value = round((now - before) / before * 100, 1) if before else None
    else:
        value = round(now - before, 1)
    return trend(value, unit, good_when_up)


def block(width, height, colour):
    return f'<td width="{width}" height="{height}" style="background:{colour};font-size:0;line-height:0">&nbsp;</td>'


def strip(pct, colour, height, rest):
    width = max(1, min(100, round(pct)))
    cells = block(f"{width}%", height, colour)
    if width < 100:
        cells += block(f"{100 - width}%", height, rest)
    return f'<table {TABLE} width="100%"><tr>{cells}</tr></table>'


def heading(title, note):
    return (
        f'<div style="font-size:23px;font-weight:bold;color:{DARK}">{title}</div>'
        f'<div style="font-size:16px;color:{MUTED};padding:2px 0 12px">{note}</div>'
    )


def card(label, value, note, background=CREAM):
    return (
        f'<td width="20%" valign="top" style="background:{background};border:5px solid #ffffff;padding:14px 18px 15px">'
        f'<div style="font-size:17px;color:{DARK}">{label}</div>'
        f'<div style="font-size:32px;line-height:1.25;font-weight:bold;color:{DARK}">{value}</div>'
        f'<div style="font-size:17px;color:{DARK}">{note}</div></td>'
    )


def comparison_table(periods):
    """Every KPI for this week and this month next to the last ones, with growth."""
    names = ["Today", "This week", "Last week", "Growth", "This month", "Last month", "Growth"]
    head_style = f"font-size:17px;color:#ffffff;background:{DARK};padding:11px 12px"
    head = f'<th align="left" style="{head_style}">KPI</th>' + "".join(
        f'<th align="right" style="{head_style}">{n}</th>' for n in names
    )
    rows = ""
    for name, field, write, unit, good in ROWS:
        v = {period: values[field] for period, values in periods.items()}
        cells = [
            write(v["today"]), f'<b>{write(v["this_week"])}</b>', write(v["last_week"]),
            growth(v["this_week"], v["last_week"], unit, good),
            f'<b>{write(v["this_month"])}</b>', write(v["last_month"]),
            growth(v["this_month"], v["last_month"], unit, good),
        ]
        style = f"font-size:18px;color:{DARK};padding:8px 12px;border-bottom:1px solid {SOFT};white-space:nowrap"
        rows += f'<tr><td style="{style}"><b>{name}</b></td>' + "".join(
            f'<td align="right" style="{style};background:{CREAM if i in (3, 6) else "#ffffff"}">{cell}</td>'
            for i, cell in enumerate(cells)
        ) + "</tr>"
    return f'<table cellpadding="0" cellspacing="0" border="0" width="100%"><tr>{head}</tr>{rows}</table>'


def week_chart(weeks, height=105):
    """One column per week, with the change from the week before underneath."""
    biggest = max((w["sales"] for w in weeks), default=0) or 1
    top = bottom = ""
    for w in weeks:
        colour = ORANGE if w is weeks[-1] else DARK
        started = date.fromisoformat(w["week_starting"])
        top += (
            f'<td align="center" valign="bottom"><div style="font-size:16px;color:{DARK};padding-bottom:5px">'
            f'{short_money(w["sales"])}</div><table {TABLE}><tr>'
            f'{block(52, max(2, round(w["sales"] / biggest * height)), colour)}</tr></table></td>'
        )
        bottom += (
            f'<td align="center" style="font-size:16px;line-height:1.45;color:{MUTED};padding-top:6px;'
            f'border-top:1px solid {SOFT}">{started.day} {started.strftime("%b")}<br>{trend(w["change_pct"])}</td>'
        )
    return f'<table {TABLE} width="100%"><tr>{top}</tr><tr>{bottom}</tr></table>'


def category_bars(categories):
    biggest = max((c["sales"] for c in categories.values()), default=0) or 1
    rows = "".join(
        f'<tr><td width="112" style="font-size:17px;color:{DARK};padding:7px 0"><b>{escape(name)}</b></td>'
        f'<td style="padding:7px 12px">{strip(c["sales"] / biggest * 100, GREEN, 18, CREAM)}</td>'
        f'<td width="72" align="right" style="font-size:17px;color:{DARK};padding:7px 0">{short_money(c["sales"])}</td>'
        f'<td width="92" align="right" style="font-size:17px;padding:7px 0;white-space:nowrap">{trend(c["change_pct"])}</td></tr>'
        for name, c in categories.items()
    )
    return f'<table {TABLE} width="100%">{rows}</table>'


def headline(pct):
    if pct is None:
        return "The day has started"
    if pct == 0:
        return "Level with the same day last week"
    return f"{abs(pct)}% {'ahead of' if pct > 0 else 'behind'} the same day last week"


def render_email(k):
    now, moved, last_month = k["today"], k["change_vs_last_week_pct"], k["full_last_month"]
    day = date.fromisoformat(k["date"])
    forecast = k["forecast"]
    if forecast is None:
        outlook = "Too early to say"
    else:
        gap = round((forecast - k["daily_target"]) / k["daily_target"] * 100)
        outlook = "On target" if gap == 0 else f"{abs(gap)}% {'above' if gap > 0 else 'below'} target"
    cards = "".join([
        card("Customers today", f'{now["customers"]:,}', trend(moved["customers"])),
        card("Basket size", f'{now["basket_size"]} items', trend(moved["basket_size"])),
        card("Average order", money(now["average_order"]), trend(moved["average_order"])),
        card(date.fromisoformat(last_month["month"]).strftime("%B sales"), short_money(last_month["sales"]),
             trend(last_month["change_pct"])),
        card("Expected by midnight", short_money(forecast) if forecast is not None else "&ndash;", outlook, GREEN),
    ])

    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>Sales Revenue Analysis</title></head>
<body style="margin:0;padding:0;background:{SOFT};font-family:Segoe UI,Inter,Arial,sans-serif">
<table {TABLE} width="100%"><tr><td align="center" style="padding:20px">
<table {TABLE} width="1160" style="width:1160px;background:#ffffff">

<tr><td style="background:{DARK};padding:24px 32px 26px"><table {TABLE} width="100%"><tr>
<td valign="top"><div style="font-size:36px;font-weight:bold;color:#ffffff">Sales Revenue Analysis</div>
<div style="font-size:18px;color:#f0e0d2;padding-top:4px">{day.strftime("%A")}, {day.day} {day.strftime("%B %Y")}, up to {clock(k["hour"])}</div></td>
<td align="right" valign="top"><div style="font-size:46px;line-height:1.05;font-weight:bold;color:{ORANGE}">{money(now["sales"])}</div>
<div style="font-size:18px;color:#ffffff;padding-top:4px">{headline(moved["sales"])}</div></td></tr></table>
<div style="font-size:18px;color:#f0e0d2;padding:16px 0 8px"><b style="color:#ffffff">{k["target_pct"]}%</b> of the {short_money(k["daily_target"])} daily target</div>
{strip(k["target_pct"], ORANGE, 14, MUTED)}</td></tr>

<tr><td style="padding:14px 27px 0"><table {TABLE} width="100%"><tr>{cards}</tr></table></td></tr>

<tr><td style="padding:16px 32px 0">{comparison_table(k["comparison"])}</td></tr>

<tr><td style="padding:24px 32px 0"><table {TABLE} width="100%"><tr>
<td width="53%" valign="top">{heading("Weekly sales trend", "Last 6 full weeks, by the Monday each one started")}{week_chart(k["weeks"][-6:])}</td>
<td width="5%" style="font-size:0">&nbsp;</td>
<td width="42%" valign="top">{heading("Sales by category", "Last 7 days, compared with the 7 before")}{category_bars(k["categories"])}</td></tr></table></td></tr>

<tr><td style="padding:16px 32px 20px;font-size:15px;line-height:1.5;color:{MUTED}">Sample data. Last week and last month stop at the same day and hour as this week and month. Basket size is items per order.</td></tr>
</table></td></tr></table>
</body>
</html>
"""
