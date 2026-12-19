from __future__ import annotations

import html
import re
from html.parser import HTMLParser
from urllib.parse import parse_qs, unquote, urlparse

import httpx


class _DuckDuckGoParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.results = []
        self._capture = None
        self._href = ""
        self._parts = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "").split()
        if tag == "a" and "result__a" in classes:
            self._capture = "title"
            self._href = attrs.get("href", "")
            self._parts = []
        elif tag in {"a", "div", "td"} and ("result__snippet" in classes or "result-snippet" in classes):
            self._capture = "snippet"
            self._parts = []

    def handle_data(self, data):
        if self._capture:
            self._parts.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._capture == "title":
            title = re.sub(r"\s+", " ", " ".join(self._parts)).strip()
            self.results.append({"title": title, "url": self._href, "snippet": ""})
            self._capture = None
            self._parts = []
        elif tag in {"a", "div", "td"} and self._capture == "snippet":
            snippet = re.sub(r"\s+", " ", " ".join(self._parts)).strip()
            if snippet and self.results and not self.results[-1]["snippet"]:
                self.results[-1]["snippet"] = snippet
            self._capture = None
            self._parts = []


def _clean_result_url(raw: str) -> str:
    raw = html.unescape(raw or "")
    parsed = urlparse(raw)
    if parsed.netloc.endswith("duckduckgo.com"):
        target = parse_qs(parsed.query).get("uddg", [""])[0]
        raw = unquote(target)
        parsed = urlparse(raw)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return ""
    if parsed.netloc.endswith("duckduckgo.com"):
        return ""
    return raw


async def search_khasi_web(question: str, limit: int = 4) -> list[dict]:
    """Search the public web for each Khasi-language prompt; return short, attributed leads."""
    query = f"Khasi language {question[:350]} dictionary grammar vocabulary translation"
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; KhasiGPT/1.0; +https://khasi-gpt.vercel.app)",
        "Accept": "text/html,application/xhtml+xml",
    }
    async with httpx.AsyncClient(timeout=httpx.Timeout(12.0, connect=6.0), follow_redirects=True, headers=headers) as client:
        response = await client.get("https://html.duckduckgo.com/html/", params={"q": query})
        response.raise_for_status()
    parser = _DuckDuckGoParser()
    parser.feed(response.text)
    cleaned = []
    seen = set()
    for item in parser.results:
        url = _clean_result_url(item["url"])
        title = html.unescape(item["title"]).strip()
        snippet = html.unescape(item["snippet"]).strip()
        if not url or url in seen or not title:
            continue
        seen.add(url)
        cleaned.append({"title": title[:240], "url": url[:1000], "snippet": snippet[:900]})
        if len(cleaned) >= limit:
            break
    return cleaned
