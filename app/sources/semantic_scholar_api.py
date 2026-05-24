from app.config.settings import settings
from app.models.item import RawItem
from app.sources.base import SourceCrawler
from app.utils.http import get_json
from app.utils.time import normalize_datetime
from app.utils.text import clean_text

class SemanticScholarCrawler(SourceCrawler):
    source_name = "Semantic Scholar"
    source_kind = "paper"

    def fetch(self, query: str, limit: int = 20) -> list[RawItem]:
        headers = {}
        if settings.semantic_scholar_api_key:
            headers["x-api-key"] = settings.semantic_scholar_api_key
        data = get_json(
            "https://api.semanticscholar.org/graph/v1/paper/search",
            params={
                "query": query,
                "limit": min(limit, 20),
                "fields": "title,abstract,url,year,authors,venue,publicationDate,citationCount",
            },
            headers=headers,
        )
        items: list[RawItem] = []
        for p in data.get("data", []):
            authors = ", ".join(a.get("name", "") for a in p.get("authors", [])[:8])
            items.append(RawItem(
                source_name=self.source_name,
                source_kind=self.source_kind,
                item_type="paper",
                title=clean_text(p.get("title", "")),
                summary=clean_text(p.get("abstract", "")),
                url=p.get("url", ""),
                published_at=normalize_datetime(p.get("publicationDate") or str(p.get("year") or "")),
                authors=authors,
                venue=p.get("venue", ""),
                external_id=p.get("paperId", ""),
                raw=p,
            ))
        return items
