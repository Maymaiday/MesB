import json
from app.db.db import get_conn
from app.models.item import RawItem
from app.utils.text import normalize_for_hash, md5_text
from app.utils.time import normalize_datetime

def get_or_create_user(email: str) -> int:
    with get_conn() as conn:
        conn.execute("INSERT OR IGNORE INTO users(email) VALUES (?)", (email,))
        row = conn.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()
        conn.commit()
        return int(row["id"])

def get_or_create_topic(name: str, display_name: str, description: str = "") -> int:
    with get_conn() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO topics(name, display_name, description) VALUES (?, ?, ?)",
            (name, display_name, description),
        )
        row = conn.execute("SELECT id FROM topics WHERE name=?", (name,)).fetchone()
        conn.commit()
        return int(row["id"])

def add_keyword(topic_id: int, keyword: str, weight: float = 1.0, keyword_type: str = "normal") -> None:
    with get_conn() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO topic_keywords(topic_id, keyword, weight, keyword_type) VALUES (?, ?, ?, ?)",
            (topic_id, keyword, weight, keyword_type),
        )
        conn.commit()

def add_subscription(user_id: int, topic_id: int, report_type: str = "daily") -> int:
    with get_conn() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO subscriptions(user_id, topic_id, report_type, enabled) VALUES (?, ?, ?, 1)",
            (user_id, topic_id, report_type),
        )
        row = conn.execute(
            "SELECT id FROM subscriptions WHERE user_id=? AND topic_id=? AND report_type=?",
            (user_id, topic_id, report_type),
        ).fetchone()
        conn.commit()
        return int(row["id"])

def insert_raw_item(item: RawItem) -> bool:
    title_norm = normalize_for_hash(item.title)
    content_norm = normalize_for_hash(item.title + " " + item.summary)
    url_hash = md5_text(item.url) if item.url else None
    title_hash = md5_text(title_norm)
    content_hash = md5_text(content_norm)

    with get_conn() as conn:
        try:
            conn.execute(
                """
                INSERT INTO raw_items(
                    source_name, source_kind, item_type, title, summary, url,
                    published_at, authors, venue, external_id, raw_json,
                    url_hash, title_hash, content_hash
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item.source_name, item.source_kind, item.item_type, item.title, item.summary,
                    item.url, normalize_datetime(item.published_at), item.authors, item.venue,
                    item.external_id, item.raw_json(), url_hash, title_hash, content_hash,
                ),
            )
            conn.commit()
            return True
        except Exception:
            return False

def list_topics() -> list[dict]:
    with get_conn() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM topics ORDER BY id").fetchall()]

def get_topic_keywords(topic_id: int) -> list[dict]:
    with get_conn() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM topic_keywords WHERE topic_id=?", (topic_id,)).fetchall()]

def get_recent_raw_items(days: int = 7) -> list[dict]:
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM raw_items WHERE datetime(created_at) >= datetime('now', ?) ORDER BY published_at DESC, created_at DESC",
            (f"-{days} days",),
        ).fetchall()]

def upsert_scored_item(raw_item_id: int, topic_id: int, scores: dict) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO scored_items(
                raw_item_id, topic_id, keyword_score, source_score, recency_score,
                type_score, total_score, matched_keywords, selected_for_ai
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(raw_item_id, topic_id) DO UPDATE SET
                keyword_score=excluded.keyword_score,
                source_score=excluded.source_score,
                recency_score=excluded.recency_score,
                type_score=excluded.type_score,
                total_score=excluded.total_score,
                matched_keywords=excluded.matched_keywords,
                selected_for_ai=excluded.selected_for_ai
            """,
            (
                raw_item_id, topic_id, scores["keyword_score"], scores["source_score"],
                scores["recency_score"], scores["type_score"], scores["total_score"],
                json.dumps(scores["matched_keywords"], ensure_ascii=False),
                1 if scores["total_score"] >= scores.get("select_threshold", 5.5) else 0,
            ),
        )
        conn.commit()

def get_top_scored_items(topic_id: int, days: int, limit: int = 12) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT s.*, r.title, r.summary, r.url, r.published_at, r.source_name, r.item_type, r.authors, r.venue
            FROM scored_items s
            JOIN raw_items r ON r.id = s.raw_item_id
            WHERE s.topic_id = ?
              AND datetime(r.created_at) >= datetime('now', ?)
            ORDER BY s.total_score DESC, r.published_at DESC
            LIMIT ?
            """,
            (topic_id, f"-{days} days", limit),
        ).fetchall()
        return [dict(r) for r in rows]

def insert_report(subscription_id: int, topic_id: int, report_type: str, title: str, content_md: str, content_html: str = "", start: str = "", end: str = "") -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO reports(subscription_id, topic_id, report_type, title, content_md, content_html, time_range_start, time_range_end)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (subscription_id, topic_id, report_type, title, content_md, content_html, start, end),
        )
        conn.commit()
        return int(cur.lastrowid)

def get_pending_reports() -> list[dict]:
    with get_conn() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM reports WHERE sent_status='pending' ORDER BY id").fetchall()]

def mark_report_sent(report_id: int, sent_to: str) -> None:
    with get_conn() as conn:
        conn.execute(
            "UPDATE reports SET sent_status='sent', sent_to=?, sent_time=CURRENT_TIMESTAMP WHERE id=?",
            (sent_to, report_id),
        )
        conn.commit()

def get_enabled_subscriptions(report_type: str = "daily") -> list[dict]:
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(
            """
            SELECT s.*, u.email, t.name AS topic_name, t.display_name
            FROM subscriptions s
            JOIN users u ON u.id=s.user_id
            JOIN topics t ON t.id=s.topic_id
            WHERE s.enabled=1 AND s.report_type=?
            ORDER BY s.id
            """,
            (report_type,),
        ).fetchall()]
