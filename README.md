# KPI Autopilot

Hourly KPI emails, built with Claude, MCP and Power Automate.

![KPIs on Autopilot](docs/KPIs-on-Autopilot.png)

## The idea

A client asked: "Can you email me KPIs hourly?"

The numbers were already in a Power BI report. What was missing was the delivery. So Claude was connected to the report through an MCP server, it generated the KPI email as HTML, and Power Automate sent it every hour.

This repository is a small proof of concept of that approach. **All data here is made up**, and no client data, names or credentials are included. A small Python MCP server stands in for Power BI, so anyone can run the demo without a licence.

## How it works

| Step | In the real solution | In this demo |
| --- | --- | --- |
| Data | Power BI report | `data/sample_sales.csv` |
| Connection | Local MCP server for Power BI | `mcp_server.py` |
| HTML email | Generated with Claude | `kpi_report.py` |
| Delivery | Power Automate, every hour | Steps in [docs/power-automate-flow.md](docs/power-automate-flow.md) |

## What the email looks like

![Email preview](docs/email-preview.png)

It shows sales, orders, average order value and progress against the daily target. It also has the hourly trend, a comparison with yesterday and a split by store. The full HTML is in [docs/sample_email.html](docs/sample_email.html).

## Run it

You need Python 3.10 or newer. The report itself needs no extra packages:

```
python kpi_report.py --hour 15
```

This writes the email to `docs/sample_email.html`. Open it in a browser. Try another hour from 1 to 24 to see the numbers change.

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

4. Restart Claude Desktop and ask: "How are sales at 3 pm compared with yesterday?" or "Create the KPI email for 6 pm."

## Use it with a real Power BI report

Replace the demo server with an MCP server that can query a Power BI model, such as Microsoft's [Power BI Modeling MCP server](https://github.com/microsoft/powerbi-modeling-mcp). Check your organisation's data rules before connecting an AI tool to real data.

## Files

| File | What it does |
| --- | --- |
| `kpi_report.py` | Calculates the KPIs and builds the HTML email |
| `mcp_server.py` | Gives Claude two tools: read the KPIs, create the email |
| `make_sample_data.py` | Creates the made-up sales data |
| `docs/power-automate-flow.md` | Steps to send the email every hour |

## Author

Nima Kashyap, BI Lead & Architect. [GitHub profile](https://github.com/nimakashyap)
