"""A small MCP server that lets Claude read the sample KPIs.

It stands in for a Power BI MCP server, so the demo runs without a Power BI
licence. See README.md for how to connect it to Claude Desktop.
"""
from mcp.server.mcpserver import MCPServer

import kpi_report

server = MCPServer("kpi-autopilot")


@server.tool()
def get_hourly_kpis(hour: int = 15) -> dict:
    """Sales KPIs up to the given hour (1 to 24), with this week and this month against last week and last month."""
    return kpi_report.get_kpis(hour)


@server.tool()
def create_kpi_email(hour: int = 15) -> str:
    """Returns the finished HTML email for the given hour (1 to 24)."""
    return kpi_report.render_email(kpi_report.get_kpis(hour))


if __name__ == "__main__":
    server.run()
