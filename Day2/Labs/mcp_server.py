"""
mcp_server.py
-------------
A FastMCP server that exposes two tools:
  - get_weather(city)   – returns a weather report for a city
  - get_time(timezone)  – returns the current local time for a timezone

Run this server on its own; provider.py will start it as a subprocess
and talk to it over stdio.

    python mcp_server.py
"""

import datetime
import zoneinfo

from fastmcp import FastMCP

mcp = FastMCP("weather-time-server")


@mcp.tool()
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    forecasts = {
        "london":   "Cloudy, 14 °C, light drizzle.",
        "new york": "Sunny, 22 °C, light breeze.",
        "tokyo":    "Partly cloudy, 19 °C, humid.",
        "sydney":   "Clear skies, 25 °C, perfect beach weather.",
        "paris":    "Overcast, 16 °C, chance of showers.",
    }
    return forecasts.get(city.lower(), f"No weather data available for '{city}'.")


@mcp.tool()
def get_time(timezone: str) -> str:
    """Get the current local time for a timezone (IANA name, e.g. 'Europe/London')."""
    try:
        tz = zoneinfo.ZoneInfo(timezone)
        now = datetime.datetime.now(tz)
        return now.strftime("%H:%M on %A, %d %b %Y (%Z)")
    except Exception:
        return f"Unknown timezone '{timezone}'. Use an IANA name, e.g. 'Europe/London'."


if __name__ == "__main__":
    mcp.run(transport="stdio")
