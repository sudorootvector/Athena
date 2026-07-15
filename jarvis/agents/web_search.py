from __future__ import annotations

import json
import logging
from typing import Any, Optional

import httpx

from jarvis.agents.base import BaseAgent

logger = logging.getLogger("jarvis.agents")


class WebSearchAgent(BaseAgent):
    name = "web_search"
    description = "Searches the web for current information"

    def __init__(self) -> None:
        self._cache: dict[str, tuple[float, dict[str, Any]]] = {}
        self._cache_ttl = 300

    async def search(
        self,
        query: str,
        max_results: int = 5,
    ) -> dict[str, Any]:
        cache_key = f"search:{query}:{max_results}"
        cached = self._check_cache(cache_key)
        if cached:
            return cached

        try:
            results = await self._duckduckgo_search(query, max_results)
            self._set_cache(cache_key, results)
            return results
        except Exception as e:
            logger.error("Web search failed: %s", e)
            return {"error": str(e), "results": []}

    async def get_weather(self, location: str) -> dict[str, Any]:
        cache_key = f"weather:{location}"
        cached = self._check_cache(cache_key)
        if cached:
            return cached

        try:
            results = await self._search_weather(location)
            self._set_cache(cache_key, results)
            return results
        except Exception as e:
            logger.error("Weather lookup failed: %s", e)
            return {"error": str(e)}

    async def get_news(
        self,
        topic: str,
        max_results: int = 5,
    ) -> dict[str, Any]:
        cache_key = f"news:{topic}:{max_results}"
        cached = self._check_cache(cache_key)
        if cached:
            return cached

        try:
            results = await self._duckduckgo_search(f"latest {topic} news", max_results)
            self._set_cache(cache_key, results)
            return results
        except Exception as e:
            logger.error("News fetch failed: %s", e)
            return {"error": str(e), "articles": []}

    async def _duckduckgo_search(
        self, query: str, max_results: int = 5
    ) -> dict[str, Any]:
        try:
            from duckduckgo_search import DDGS

            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))
                formatted = [
                    {
                        "title": r.get("title", ""),
                        "url": r.get("href", ""),
                        "snippet": r.get("body", ""),
                    }
                    for r in results
                ]
                return {"results": formatted, "query": query, "count": len(formatted)}
        except ImportError:
            return await self._fallback_search(query, max_results)
        except Exception as e:
            logger.warning("DuckDuckGo search failed, trying fallback: %s", e)
            return await self._fallback_search(query, max_results)

    async def _fallback_search(
        self, query: str, max_results: int = 5
    ) -> dict[str, Any]:
        try:
            url = "https://html.duckduckgo.com/html/"
            params = {"q": query}

            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(url, data=params)
                response.raise_for_status()

            from bs4 import BeautifulSoup

            soup = BeautifulSoup(response.text, "html.parser")
            results = []
            for item in soup.select(".result")[:max_results]:
                title_elem = item.select_one(".result__title a")
                snippet_elem = item.select_one(".result__snippet")
                if title_elem:
                    results.append({
                        "title": title_elem.get_text(strip=True),
                        "url": title_elem.get("href", ""),
                        "snippet": snippet_elem.get_text(strip=True) if snippet_elem else "",
                    })

            return {"results": results, "query": query, "count": len(results)}
        except Exception as e:
            logger.error("Fallback search failed: %s", e)
            return {"results": [], "query": query, "error": str(e)}

    async def _search_weather(self, location: str) -> dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"https://wttr.in/{location}?format=j1",
                )
                response.raise_for_status()
                data = response.json()

            current = data.get("current_condition", [{}])[0]
            return {
                "location": location,
                "temperature": current.get("temp_C", "N/A"),
                "feels_like": current.get("FeelsLikeC", "N/A"),
                "humidity": current.get("humidity", "N/A"),
                "description": current.get("weatherDesc", [{}])[0].get("value", ""),
                "wind_speed": current.get("windspeedKmph", "N/A"),
            }
        except Exception as e:
            logger.error("Weather API failed: %s", e)
            return {"error": str(e), "location": location}

    def _check_cache(self, key: str) -> Optional[dict[str, Any]]:
        if key in self._cache:
            timestamp, data = self._cache[key]
            import time
            if time.time() - timestamp < self._cache_ttl:
                return data
            del self._cache[key]
        return None

    def _set_cache(self, key: str, data: dict[str, Any]) -> None:
        import time
        self._cache[key] = (time.time(), data)

    async def run(self, **kwargs: Any) -> dict[str, Any]:
        action = kwargs.get("action", "search")
        if action == "search":
            return await self.search(
                kwargs.get("query", kwargs.get("input", "")),
                kwargs.get("max_results", 5),
            )
        elif action == "weather":
            return await self.get_weather(kwargs.get("location", kwargs.get("input", "")))
        elif action == "news":
            return await self.get_news(
                kwargs.get("topic", kwargs.get("input", "")),
                kwargs.get("max_results", 5),
            )
        return {"error": f"Unknown action: {action}"}

    def get_capabilities(self) -> list[str]:
        return ["web_search", "weather", "news", "internet"]
