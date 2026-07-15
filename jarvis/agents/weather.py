from __future__ import annotations

import logging
from typing import Any

import httpx

from jarvis.agents.base import BaseAgent

logger = logging.getLogger("jarvis.agents")


class WeatherAgent(BaseAgent):
    name = "weather"
    description = "Gets weather information for locations"

    def __init__(self) -> None:
        self._cache: dict[str, tuple[float, dict[str, Any]]] = {}
        self._cache_ttl = 600

    async def get_weather(self, location: str) -> dict[str, Any]:
        cache_key = f"weather:{location}"
        import time
        now = time.time()

        if cache_key in self._cache:
            timestamp, data = self._cache[cache_key]
            if now - timestamp < self._cache_ttl:
                return data

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"https://wttr.in/{location}?format=j1",
                )
                response.raise_for_status()
                data = response.json()

            current = data.get("current_condition", [{}])[0]
            result = {
                "location": location,
                "temperature": current.get("temp_C", "N/A"),
                "feels_like": current.get("FeelsLikeC", "N/A"),
                "humidity": current.get("humidity", "N/A"),
                "description": current.get("weatherDesc", [{}])[0].get("value", ""),
                "wind_speed": current.get("windspeedKmph", "N/A"),
                "wind_direction": current.get("winddir16Point", "N/A"),
                "pressure": current.get("pressure", "N/A"),
                "visibility": current.get("visibility", "N/A"),
                "uv_index": current.get("uvIndex", "N/A"),
            }
            self._cache[cache_key] = (time.time(), result)
            return result
        except Exception as e:
            logger.error("Weather fetch failed for %s: %s", location, e)
            return {"error": f"Could not fetch weather for {location}", "location": location}

    async def run(self, **kwargs: Any) -> dict[str, Any]:
        location = kwargs.get("location", kwargs.get("input", ""))
        if not location:
            return {"error": "No location specified"}
        return await self.get_weather(location)

    def get_capabilities(self) -> list[str]:
        return ["weather", "forecast", "temperature"]
