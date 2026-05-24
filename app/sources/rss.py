import feedparser
from app.models.item import RawItem
from app.sources.base import SourceCrawler
from app.utils.time import normalize_datetime
from app.utils.text import clean_text

class RssCrawler(SourceCrawler):
    source_name = "RSS"
    source_kind = "rss"

    def __init__(self, source_name: str, rss_url: str, source_kind: str = "rss"):
        self.source_name = source_name
        self.source_kind = source_kind
        self.rss_url = rss_url

    def fetch(self, query: str = "", limit: int = 20) -> list[RawItem]:
        feed = feedparser.parse(self.rss_url)
        items: list[RawItem] = []
        for e in feed.entries[:limit]:
            summary = clean_text(e.get("summary", "") or e.get("description", ""))
            items.append(RawItem(
                source_name=self.source_name,
                source_kind=self.source_kind,
                item_type="news",
                title=clean_text(e.get("title", "")),
                summary=summary,
                url=e.get("link", ""),
                published_at=normalize_datetime(e.get("published", "") or e.get("updated", "")),
                authors=e.get("author", ""),
                venue=self.source_name,
                external_id=e.get("id", "") or e.get("guid", ""),
                raw=dict(e),
            ))
        return [i for i in items if i.title]
