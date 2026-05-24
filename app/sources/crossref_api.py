from app.models.item import RawItem
from app.sources.base import SourceCrawler
from app.utils.http import get_json
from app.utils.time import normalize_datetime
from app.utils.text import clean_text

class CrossrefCrawler(SourceCrawler):
    source_name = "Crossref"
    source_kind = "paper"

    def fetch(self, query: str, limit: int = 20) -> list[RawItem]:
        data = get_json(
            "https://api.crossref.org/works",
            params={
                "query": query,
                "rows": min(limit, 50),
                "sort": "published",
                "order": "desc",
            },
        )
        items: list[RawItem] = []
        for w in data.get("message", {}).get("items", []):
            title = " ".join(w.get("title", [])[:1])
            abstract = w.get("abstract", "")
            authors = []
            for a in w.get("author", []):
                full = " ".join(x for x in [a.get("given", ""), a.get("family", "")] if x)
                if full:
                    authors.append(full)
            published = self._date_parts_to_str(w)
            items.append(RawItem(
                source_name=self.source_name,
                source_kind=self.source_kind,
                item_type="paper",
                title=clean_text(title),
                summary=clean_text(abstract),
                url=w.get("URL", ""),
                published_at=normalize_datetime(published),
                authors=", ".join(authors[:8]),
                venue="; ".join(w.get("container-title", [])[:1]),
                external_id=w.get("DOI", ""),
                raw=w,
            ))
        return [i for i in items if i.title]

    def _date_parts_to_str(self, w: dict) -> str:
        parts = (((w.get("published-print") or w.get("published-online") or w.get("created") or {}).get("date-parts") or [[]])[0])
        if not parts:
            return ""
        y = parts[0]
        m = parts[1] if len(parts) > 1 else 1
        d = parts[2] if len(parts) > 2 else 1
        return f"{y:04d}-{m:02d}-{d:02d}"
