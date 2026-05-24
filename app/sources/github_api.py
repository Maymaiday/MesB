from datetime import datetime, timedelta, timezone
from app.config.settings import settings
from app.models.item import RawItem
from app.sources.base import SourceCrawler
from app.utils.http import get_json
from app.utils.time import normalize_datetime
from app.utils.text import clean_text

class GitHubSearchCrawler(SourceCrawler):
    source_name = "GitHub Search API"
    source_kind = "github"

    def fetch(self, query: str, limit: int = 20) -> list[RawItem]:
        since = (datetime.now(timezone.utc) - timedelta(days=90)).date().isoformat()
        q = f"{query} created:>={since}"
        headers = {}
        if settings.github_token:
            headers["Authorization"] = f"Bearer {settings.github_token}"
        data = get_json(
            "https://api.github.com/search/repositories",
            params={
                "q": q,
                "sort": "stars",
                "order": "desc",
                "per_page": min(limit, 30),
            },
            headers=headers,
        )
        items: list[RawItem] = []
        for r in data.get("items", []):
            summary = clean_text(r.get("description", ""))
            summary += f" | stars={r.get('stargazers_count', 0)}, forks={r.get('forks_count', 0)}"
            items.append(RawItem(
                source_name=self.source_name,
                source_kind=self.source_kind,
                item_type="github",
                title=clean_text(r.get("full_name", "")),
                summary=summary,
                url=r.get("html_url", ""),
                published_at=normalize_datetime(r.get("created_at", "")),
                authors=(r.get("owner") or {}).get("login", ""),
                venue="GitHub",
                external_id=str(r.get("id", "")),
                raw=r,
            ))
        return items
