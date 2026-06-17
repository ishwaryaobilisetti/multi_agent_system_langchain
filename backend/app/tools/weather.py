import aiohttp
import json
from typing import Optional, Type
from pydantic import BaseModel, Field
from langchain_core.tools import BaseTool
from app.config import settings


class WeatherInput(BaseModel):
    location: str = Field(description="City name and optionally country, e.g. 'London, UK' or 'New York'")
    units: str = Field(default="metric", description="Units: 'metric' for Celsius, 'imperial' for Fahrenheit")


class WeatherTool(BaseTool):
    name: str = "weather"
    description: str = "Get current weather data for any location worldwide. Use this when you need weather information."
    args_schema: Type[BaseModel] = WeatherInput

    def _run(self, location: str, units: str = "metric") -> str:
        raise NotImplementedError("Use async version")

    async def _run_async(self, location: str, units: str = "metric") -> str:
        units = "metric" if units not in ("metric", "imperial") else units

        if settings.WEATHER_API_KEY:
            return await self._openweathermap(location, units)
        else:
            return await self._wttr_in(location, units)

    async def _openweathermap(self, location: str, units: str) -> str:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {"q": location, "appid": settings.WEATHER_API_KEY, "units": units}
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 404:
                    return json.dumps({"error": f"Location not found: {location}"})
                if resp.status != 200:
                    return json.dumps({"error": f"Weather API error: HTTP {resp.status}"})
                data = await resp.json()
                temp_unit = "°C" if units == "metric" else "°F"
                speed_unit = "m/s" if units == "metric" else "mph"
                return json.dumps({
                    "location": data.get("name", location),
                    "country": data.get("sys", {}).get("country", ""),
                    "temperature": f"{data['main']['temp']}{temp_unit}",
                    "feels_like": f"{data['main']['feels_like']}{temp_unit}",
                    "humidity": f"{data['main']['humidity']}%",
                    "pressure": f"{data['main']['pressure']} hPa",
                    "weather": data["weather"][0]["description"].capitalize(),
                    "wind_speed": f"{data['wind']['speed']} {speed_unit}",
                    "cloudiness": f"{data.get('clouds', {}).get('cloudiness', 0)}%",
                }, indent=2)

    async def _wttr_in(self, location: str, units: str) -> str:
        url = f"https://wttr.in/{location}?format=j1"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status != 200:
                    return json.dumps({"error": f"Weather service error: HTTP {resp.status}"})
                data = await resp.json()
                cc = data.get("current_condition", [{}])[0]
                temp_key = "temp_C" if units == "metric" else "temp_F"
                return json.dumps({
                    "location": data.get("nearest_area", [{}])[0].get("areaName", [{}])[0].get("value", location),
                    "country": data.get("nearest_area", [{}])[0].get("country", [{}])[0].get("value", ""),
                    "temperature": f"{cc.get(temp_key, 'N/A')}{'°C' if units == 'metric' else '°F'}",
                    "humidity": f"{cc.get('humidity', 'N/A')}%",
                    "weather": cc.get("weatherDesc", [{}])[0].get("value", "N/A"),
                    "wind_speed": f"{cc.get('windspeedKmph', 'N/A')} km/h",
                }, indent=2)
