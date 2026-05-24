from app.config.settings import settings
from app.db import repository as repo
from app.sources.registry import API_CRAWLERS, DEFAULT_RSS_SOURCES
from app.sources.rss import RssCrawler

def crawl_all() -> dict:
    topics = repo.list_topics()
    inserted_total = 0
    fetched_total = 0

    for topic in topics:
        keywords = repo.get_topic_keywords(topic["id"])
        query = build_query(keywords)
        if not query:
            continue

        for crawler in API_CRAWLERS:
            try:
                items = crawler.fetch(query=query, limit=settings.max_items_per_source)
                fetched_total += len(items)
                inserted = sum(1 for item in items if repo.insert_raw_item(item))
                inserted_total += inserted
                print(f"[OK] {crawler.source_name} topic={topic['name']} fetched={len(items)} inserted={inserted}")
            except Exception as e:
                print(f"[ERR] {crawler.source_name} topic={topic['name']} {e}")

    for name, url, kind in DEFAULT_RSS_SOURCES:
        crawler = RssCrawler(name, url, kind)
        try:
            items = crawler.fetch(limit=settings.max_items_per_source)
            fetched_total += len(items)
            inserted = sum(1 for item in items if repo.insert_raw_item(item))
            inserted_total += inserted
            print(f"[OK] RSS {name} fetched={len(items)} inserted={inserted}")
        except Exception as e:
            print(f"[ERR] RSS {name} {e}")

    return {"fetched": fetched_total, "inserted": inserted_total}

def build_query(keywords: list[dict]) -> str:
    priority = sorted(keywords, key=lambda x: float(x.get("weight", 1.0)), reverse=True)
    top = [k["keyword"] for k in priority[:4]]
    return " OR ".join(top)
