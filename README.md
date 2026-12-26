# KPI Autopilot

Hourly KPI emails, built with Claude, MCP and Power Automate.

<img src="KPIs-on-Autopilot.png" alt="KPIs on Autopilot" width="380">



## The idea

A client asked: "Can you email me KPIs hourly?"

The numbers were already in a Power BI report. What was missing was the delivery. So Claude was connected to the report through an MCP server, it generated the KPI email as HTML, and Power Automate sent it every hour.

This repository is a small proof of concept of that approach. **All data here is made up**, and no client data, names or credentials are included. A small Python MCP server stands in for Power BI, so anyone can run the demo without a licence.

## How it works

| Step | In the real solution | In this demo |
| --- | --- | --- |
| Data | Power BI report | `sample_sales.csv` |
| Connection | Local MCP server for Power BI | `mcp_server.py` |
| HTML email | Generated with Claude | `kpi_report.py` and `email_template.py` |
| Delivery | Power Automate, every hour | Steps in [power-automate-flow.md](power-automate-flow.md) |

## What the email looks like

![Email preview](email-preview.png)

It shows today's sales against the target, then 11 KPIs for today, this week and this month. Each one is compared with last week and last month at the same point. The KPIs include customers, basket size, average order, gross margin, discounts and returns. Below that are the weekly trend and sales by category. The full HTML is in [sample_email.html](sample_email.html).

The sample file holds about 24,500 made-up orders, from 1 November 2025 to 15 January 2026.

## Run it

You need Python 3.10 or newer. The report itself needs no extra packages:

```
python kpi_report.py --hour 15
```

This writes the email to `sample_email.html`. Open it in a browser. Try another hour from 1 to 24 to see the numbers change.

## Connect it to Claude Desktop

1. Install the MCP library: `pip install -r requirements.txt`
2. In Claude Desktop, open Settings, then Developer, then Edit Config.
3. Add this, with the full path to the file on your computer:

```json
{
  "mcpServers": {
    "kpi-autopilot": {
      "command": "python",
      "args": ["C:\\path\\to\\kpi-autopilot\\mcp_server.py"]
    }
  }
}
```

4. Restart Claude Desktop and ask: "How are sales at 3 pm compared with last week?" or "Create the KPI email for 6 pm."

## Use it with a real Power BI report

Replace the demo server with an MCP server that can query a Power BI model, such as Microsoft's [Power BI Modeling MCP server](https://github.com/microsoft/powerbi-modeling-mcp). Check your organisation's data rules before connecting an AI tool to real data.

## Files

| File | What it does |
| --- | --- |
| `kpi_report.py` | Calculates the KPIs and saves the email |
| `email_template.py` | The look of the HTML email |
| `mcp_server.py` | Gives Claude two tools: read the KPIs, create the email |
| `make_sample_data.py` | Creates the made-up orders |
| `power-automate-flow.md` | Steps to send the email every hour |

## Author

Nima Kashyap, BI Lead & Architect. [GitHub profile](https://github.com/nimakashyap)
