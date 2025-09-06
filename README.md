# Weather MCP Server

A Model Context Protocol (MCP) server for weather information using the Open-Meteo API.

## Configuration

Copy the example settings file to your Qwen directory:

```bash
cp .qwen/example.settings.json .qwen/settings.json
```

Then update the path in `.qwen/settings.json` to point to your project directory.

## Tools

- `get_current_weather`: Get current weather for any location
- `get_weather_forecast`: Get weather forecast

Both tools accept latitude, longitude, and optional location name parameters.
