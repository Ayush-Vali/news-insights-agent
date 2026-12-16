import asyncio

import httpx
from bs4 import BeautifulSoup

from models import ArticleInput


def clean_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer", "aside"]):
        tag.decompose()
    return soup.get_text(" ", strip=True)


async def fetch_article(client: httpx.AsyncClient, url: str) -> ArticleInput:
    try:
        response = await client.get(url, timeout=10.0, follow_redirects=True)
        response.raise_for_status()  #?
        return ArticleInput(
            url=url,
            content=clean_html(response.text),
            fetch_status="success",
        )
    except httpx.TimeoutException:
        return ArticleInput(
            url=url, content="", fetch_status="failed", error="timeout"
        )
    except httpx.HTTPStatusError as exc:
        return ArticleInput(
            url=url,
            content="",
            fetch_status="failed",
            error=f"HTTP {exc.response.status_code}",
        )
    except httpx.RequestError:
        return ArticleInput(
            url=url, content="", fetch_status="failed", error="network error"
        )


async def fetch_all_node(state):
    async with httpx.AsyncClient() as client:
        tasks = [fetch_article(client, url) for url in state["urls"]]
        articles = await asyncio.gather(*tasks)

    return {"articles": articles}
