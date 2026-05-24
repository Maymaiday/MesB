from app.models.item import RawItem
from app.sources.base import SourceCrawler
from app.utils.http import get_json
from app.utils.time import normalize_datetime
from app.utils.text import clean_text

class HackerNewsCrawler(SourceCrawler):
    source_name = "Hacker News Algolia"
    source_kind = "tech_news"

    def fetch(self, query: str, limit: int = 20) -> list[RawItem]:
        data = get_json(
            "https://hn.algolia.com/api/v1/search_by_date",
            params={"query": query, "tags": "story", "hitsPerPage": min(limit, 50)},
        )
        items: list[RawItem] = []
        for h in data.get("hits", []):
            url = h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}"
            summary = f"points={h.get('points', 0)}, comments={h.get('num_comments', 0)}"
            items.append(RawItem(
                source_name=self.source_name,
                source_kind=self.source_kind,
                item_type="tech_news",
                title=clean_text(h.get("title") or h.get("story_title", "")),
                summary=summary,
                url=url,
                published_at=normalize_datetime(h.get("created_at", "")),
                authors=h.get("author", ""),
                venue="Hacker News",
                external_id=h.get("objectID", ""),
                raw=h,
            ))
        return [i for i in items if i.title]
