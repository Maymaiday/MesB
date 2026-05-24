import feedparser
from urllib.parse import urlencode
from app.models.item import RawItem
from app.sources.base import SourceCrawler
from app.utils.time import normalize_datetime
from app.utils.text import clean_text

class ArxivApiCrawler(SourceCrawler):
    source_name = "arXiv API"
    source_kind = "paper"

    def fetch(self, query: str, limit: int = 20) -> list[RawItem]:
        params = {
            "search_query": f'all:"{query}"',
            "start": 0,
            "max_results": limit,
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        }
        url = "http://export.arxiv.org/api/query?" + urlencode(params)
        feed = feedparser.parse(url)
        items: list[RawItem] = []
        for e in feed.entries:
            authors = ", ".join(a.get("name", "") for a in e.get("authors", []))
            items.append(RawItem(
                source_name=self.source_name,
                source_kind=self.source_kind,
                item_type="paper",
                title=clean_text(e.get("title", "")),
                summary=clean_text(e.get("summary", "")),
                url=e.get("link", ""),
                published_at=normalize_datetime(e.get("published", "")),
                authors=authors,
                venue="arXiv",
                external_id=e.get("id", ""),
                raw=dict(e),
            ))
        return items
