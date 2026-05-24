import sys
from app.db.db import get_conn

def show_counts():
    tables = ["users", "topics", "topic_keywords", "subscriptions", "raw_items", "scored_items", "reports"]
    with get_conn() as conn:
        for t in tables:
            n = conn.execute(f"SELECT COUNT(*) AS n FROM {t}").fetchone()["n"]
            print(f"{t}: {n}")

def show_raw():
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, source_name, item_type, title, published_at, created_at FROM raw_items ORDER BY id DESC LIMIT 20"
        ).fetchall()
        for r in rows:
            print(dict(r))

def show_reports():
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, title, report_type, sent_status, created_at FROM reports ORDER BY id DESC LIMIT 20"
        ).fetchall()
        for r in rows:
            print(dict(r))

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "counts"
    if mode == "raw":
        show_raw()
    elif mode == "reports":
        show_reports()
    else:
        show_counts()
