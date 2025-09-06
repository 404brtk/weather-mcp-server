from typing import Any, Dict
import httpx
from mcp.server.fastmcp import FastMCP
from datetime import datetime

mcp = FastMCP("weather")

OPEN_METEO_BASE = "https://api.open-meteo.com/v1"


async def make_weather_request(url: str) -> Dict[str, Any] | None:
    """Make a request to Open-Meteo API."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, timeout=30.0)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error making request: {e}")
            return None


@mcp.tool()
async def get_current_weather(
    latitude: float, longitude: float, location_name: str = ""
) -> str:
    """Get current weather conditions for any location worldwide.

    Args:
        latitude: Latitude coordinate (e.g. 52.2297 for Warsaw)
        longitude: Longitude coordinate (e.g. 21.0122 for Warsaw)
        location_name: Optional name of the location for display
    """
    url = (
        f"{OPEN_METEO_BASE}/forecast"
        f"?latitude={latitude}&longitude={longitude}"
        "&current=temperature_2m,relative_humidity_2m,apparent_temperature,is_day,"
        "precipitation,rain,showers,snowfall,weather_code,cloud_cover,pressure_msl,"
        "surface_pressure,wind_speed_10m,wind_direction_10m,wind_gusts_10m"
    )

    data = await make_weather_request(url)
    if not data or "current" not in data:
        return f"Unable to fetch weather data for coordinates ({latitude}, {longitude})"

    current = data["current"]
    location = location_name if location_name else f"({latitude}, {longitude})"

    # Weather code interpretation
    weather_codes = {
        0: "☀️ Clear sky",
        1: "🌤️ Mainly clear",
        2: "⛅ Partly cloudy",
        3: "☁️ Overcast",
        45: "🌫️ Fog",
        48: "🌫️ Depositing rime fog",
        51: "🌦️ Light drizzle",
        53: "🌦️ Moderate drizzle",
        55: "🌦️ Dense drizzle",
        61: "🌧️ Slight rain",
        63: "🌧️ Moderate rain",
        65: "🌧️ Heavy rain",
        71: "🌨️ Slight snow",
        73: "❄️ Moderate snow",
        75: "❄️ Heavy snow",
        95: "⛈️ Thunderstorm",
    }

    weather_desc = weather_codes.get(current.get("weather_code", 0), "🌤️ Unknown")

    # Format the datetime for better readability
    time_str = current.get("time", "Unknown")
    if time_str != "Unknown":
        try:
            dt = datetime.fromisoformat(time_str)
            formatted_time = dt.strftime("%B %d, %Y at %I:%M %p")
        except ValueError:
            formatted_time = time_str
    else:
        formatted_time = "Unknown"

    return f"""🌡️ Current Weather for {location}:
    {weather_desc}
    🌡️ Temperature: {current.get('temperature_2m', 'N/A')}°C (feels like {current.get('apparent_temperature', 'N/A')}°C)
    💧 Humidity: {current.get('relative_humidity_2m', 'N/A')}%
    💨 Wind: {current.get('wind_speed_10m', 'N/A')} km/h from {current.get('wind_direction_10m', 'N/A')}°
    🌬️ Gusts: {current.get('wind_gusts_10m', 'N/A')} km/h
    ☁️ Cloud cover: {current.get('cloud_cover', 'N/A')}%
    🌧️ Precipitation: {current.get('precipitation', 'N/A')} mm
    📊 Pressure: {current.get('pressure_msl', 'N/A')} hPa
    🕐 Updated: {formatted_time}
    """


@mcp.tool()
async def get_weather_forecast(
    latitude: float, longitude: float, days: int = 5, location_name: str = ""
) -> str:
    """Get weather forecast for any location worldwide.

    Args:
        latitude: Latitude coordinate (e.g. 52.2297 for Warsaw)
        longitude: Longitude coordinate (e.g. 21.0122 for Warsaw)
        days: Number of forecast days (1-16, default 5)
        location_name: Optional name of the location for display
    """
    days = min(max(days, 1), 16)  # Limit between 1-16 days
    url = (
        f"{OPEN_METEO_BASE}/forecast"
        f"?latitude={latitude}&longitude={longitude}"
        "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,"
        "rain_sum,snowfall_sum,wind_speed_10m_max,wind_gusts_10m_max"
        f"&forecast_days={days}"
    )

    data = await make_weather_request(url)
    if not data or "daily" not in data:
        return f"Unable to fetch forecast for coordinates ({latitude}, {longitude})"

    daily = data["daily"]
    location = location_name if location_name else f"({latitude}, {longitude})"

    weather_codes = {
        0: "☀️",
        1: "🌤️",
        2: "⛅",
        3: "☁️",
        45: "🌫️",
        48: "🌫️",
        51: "🌦️",
        53: "🌦️",
        55: "🌦️",
        61: "🌧️",
        63: "🌧️",
        65: "🌧️",
        71: "🌨️",
        73: "❄️",
        75: "❄️",
        95: "⛈️",
    }

    forecasts = []
    for i in range(len(daily["time"])):
        weather_icon = weather_codes.get(daily["weather_code"][i], "🌤️")
        # Format the date for better readability
        date_str = daily["time"][i]
        try:
            dt = datetime.fromisoformat(date_str)
            formatted_date = dt.strftime("%B %d, %Y")
        except ValueError:
            formatted_date = date_str

        forecast = f"""📅 {formatted_date}:
        {weather_icon} High: {daily['temperature_2m_max'][i]}°C | Low: {daily['temperature_2m_min'][i]}°C
        🌧️ Precipitation: {daily['precipitation_sum'][i]} mm
        💨 Max wind: {daily['wind_speed_10m_max'][i]} km/h (gusts: {daily['wind_gusts_10m_max'][i]} km/h)"""
        forecasts.append(forecast)

    return f"🌤️ {days}-Day Weather Forecast for {location}:\n\n" + "\n---\n".join(
        forecasts
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
