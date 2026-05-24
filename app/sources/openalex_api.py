from app.models.item import RawItem
from app.sources.base import SourceCrawler
from app.utils.http import get_json
from app.utils.time import normalize_datetime
from app.utils.text import clean_text

class OpenAlexCrawler(SourceCrawler):
    source_name = "OpenAlex"
    source_kind = "paper"

    def fetch(self, query: str, limit: int = 20) -> list[RawItem]:
        data = get_json(
            "https://api.openalex.org/works",
            params={
                "search": query,
                "sort": "publication_date:desc",
                "per-page": min(limit, 50),
            },
        )
        items: list[RawItem] = []
        for w in data.get("results", []):
            authors = []
            for a in w.get("authorships", []):
                name = (a.get("author") or {}).get("display_name")
                if name:
                    authors.append(name)
            venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name", "")
            abstract = self._abstract_from_inverted_index(w.get("abstract_inverted_index"))
            items.append(RawItem(
                source_name=self.source_name,
                source_kind=self.source_kind,
                item_type="paper",
                title=clean_text(w.get("display_name", "")),
                summary=clean_text(abstract),
                url=w.get("doi") or w.get("id", ""),
                published_at=normalize_datetime(w.get("publication_date", "")),
                authors=", ".join(authors[:8]),
                venue=venue,
                external_id=w.get("id", ""),
                raw=w,
            ))
        return items

    def _abstract_from_inverted_index(self, inv) -> str:
        if not inv:
            return ""
        pairs = []
        for word, positions in inv.items():
            for p in positions:
                pairs.append((p, word))
        return " ".join(word for _, word in sorted(pairs))
