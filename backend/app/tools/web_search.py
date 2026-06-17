import aiohttp
import json
from typing import Optional, Type
from pydantic import BaseModel, Field
from langchain_core.tools import BaseTool
from app.config import settings


class WebSearchInput(BaseModel):
    query: str = Field(description="The search query string")
    max_results: int = Field(default=5, description="Maximum number of search results to return (1-10)")


class WebSearchTool(BaseTool):
    name: str = "web_search"
    description: str = "Search the web for current information. Use this to find recent data, news, facts, and online content."
    args_schema: Type[BaseModel] = WebSearchInput

    def _run(self, query: str, max_results: int = 5) -> str:
        raise NotImplementedError("Use async version")

    async def _run_async(self, query: str, max_results: int = 5) -> str:
        max_results = max(1, min(10, max_results))
        results = []

        try:
            if settings.TAVILY_API_KEY:
                results = await self._tavily_search(query, max_results)
            else:
                results = await self._duckduckgo_search(query, max_results)
        except Exception as e:
            try:
                results = await self._fallback_search(query, max_results)
            except Exception as e2:
                return json.dumps({
                    "error": f"Search failed: {str(e)}. Fallback also failed: {str(e2)}",
                    "query": query,
                })

        return json.dumps({"query": query, "results": results, "result_count": len(results)}, indent=2)

    async def _tavily_search(self, query: str, max_results: int) -> list:
        url = "https://api.tavily.com/search"
        payload = {"api_key": settings.TAVILY_API_KEY, "query": query, "max_results": max_results}
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                if resp.status != 200:
                    raise Exception(f"Tavily API error: {resp.status}")
                data = await resp.json()
                return [
                    {"title": r.get("title", ""), "url": r.get("url", ""), "snippet": r.get("content", "")}
                    for r in data.get("results", [])
                ]

    async def _duckduckgo_search(self, query: str, max_results: int) -> list:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Referer": "https://duckduckgo.com/",
        }
        url = "https://html.duckduckgo.com/html/"
        params = {"q": query}
        async with aiohttp.ClientSession(headers=headers) as session:
            async with session.post(url, data=params, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                if resp.status != 200:
                    raise Exception(f"DuckDuckGo error: HTTP {resp.status}")
                html = await resp.text()
                return self._parse_ddg_html(html, max_results)

    def _parse_ddg_html(self, html: str, max_results: int) -> list:
        results = []
        import re
        snippets = re.findall(
            r'<a rel="nofollow" class="result__a" href="(.*?)">.*?<b>(.*?)</b>.*?'
            r'<a class="result__snippet".*?>(.*?)</a>',
            html, re.DOTALL
        )
        for url, title, snippet in snippets[:max_results]:
            clean_title = re.sub(r'<[^>]+>', '', title).strip()
            clean_snippet = re.sub(r'<[^>]+>', '', snippet).strip()
            results.append({"title": clean_title, "url": url, "snippet": clean_snippet})

        if not results:
            import re
            fallback = re.findall(r'class="result__body".*?href="(.*?)".*?class="result__a".*?>(.*?)</a>.*?class="result__snippet".*?>(.*?)</a>', html, re.DOTALL)
            for url, title, snippet in fallback[:max_results]:
                clean_title = re.sub(r'<[^>]+>', '', title).strip()
                clean_snippet = re.sub(r'<[^>]+>', '', snippet).strip()
                results.append({"title": clean_title, "url": url, "snippet": clean_snippet})

        return results

    async def _fallback_search(self, query: str, max_results: int) -> list:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        }
        url = "https://lite.duckduckgo.com/lite/"
        params = {"q": query}
        async with aiohttp.ClientSession(headers=headers) as session:
            async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                if resp.status != 200:
                    raise Exception(f"DDG Lite error: HTTP {resp.status}")
                html = await resp.text()
                results = []
                import re
                rows = re.findall(r'<tr[^>]*>.*?<td[^>]*class="result-snippet"[^>]*>(.*?)</td>.*?</tr>', html, re.DOTALL)
                for row in rows[:max_results]:
                    snippet = re.sub(r'<[^>]+>', '', row).strip()
                    if snippet:
                        results.append({"title": "", "url": "", "snippet": snippet})
                return results
