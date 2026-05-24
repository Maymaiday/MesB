import json
from datetime import datetime, timezone
from app.utils.time import parse_datetime

SOURCE_BASE_SCORE = {
    "arXiv API": 9.0,
    "OpenAlex": 8.5,
    "Semantic Scholar": 8.5,
    "Crossref": 8.0,
    "GitHub Search API": 7.5,
    "Hacker News Algolia": 6.5,
    "IEEE Spectrum Robotics": 8.0,
    "MIT Technology Review AI": 7.5,
}

TYPE_SCORE = {
    "paper": 9.0,
    "github": 8.0,
    "tech_news": 7.0,
    "news": 6.5,
}

def score_item(item: dict, keywords: list[dict], report_days: int = 1) -> dict:
    text_title = (item.get("title") or "").lower()
    text_all = ((item.get("title") or "") + " " + (item.get("summary") or "")).lower()

    matched = []
    keyword_raw = 0.0

    for kw in keywords:
        k = kw["keyword"].lower()
        w = float(kw.get("weight", 1.0))
        if k in text_title:
            keyword_raw += 3.0 * w
            matched.append({"keyword": kw["keyword"], "where": "title", "weight": w})
        elif k in text_all:
            keyword_raw += 1.5 * w
            matched.append({"keyword": kw["keyword"], "where": "summary", "weight": w})

    keyword_score = min(10.0, keyword_raw)

    source_score = SOURCE_BASE_SCORE.get(item.get("source_name", ""), 6.0)
    type_score = TYPE_SCORE.get(item.get("item_type", ""), 6.0)

    recency_score = calc_recency_score(item.get("published_at") or item.get("created_at"), report_days)

    total_score = (
        0.45 * keyword_score +
        0.25 * source_score +
        0.20 * recency_score +
        0.10 * type_score
    )

    return {
        "keyword_score": round(keyword_score, 3),
        "source_score": round(source_score, 3),
        "recency_score": round(recency_score, 3),
        "type_score": round(type_score, 3),
        "total_score": round(total_score, 3),
        "matched_keywords": matched,
        "select_threshold": 5.5,
    }

def calc_recency_score(dt_str: str | None, report_days: int) -> float:
    dt = parse_datetime(dt_str)
    if not dt:
        return 3.0
    now = datetime.now(timezone.utc)
    hours = max(0.0, (now - dt).total_seconds() / 3600)
    if report_days <= 1:
        return max(0.0, 10.0 - hours / 3.6)
    return max(0.0, 10.0 - hours / (24 * report_days / 10))
