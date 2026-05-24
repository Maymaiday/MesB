from app.db import repository as repo
from app.pipeline.scorer import score_item

def score_recent_items(report_days: int = 1) -> None:
    topics = repo.list_topics()
    raw_items = repo.get_recent_raw_items(days=max(report_days, 7))

    for topic in topics:
        keywords = repo.get_topic_keywords(topic["id"])
        if not keywords:
            continue
        for item in raw_items:
            scores = score_item(item, keywords, report_days=report_days)
            if scores["keyword_score"] <= 0:
                continue
            repo.upsert_scored_item(item["id"], topic["id"], scores)
