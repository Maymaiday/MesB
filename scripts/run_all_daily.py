from app.pipeline.orchestrator import crawl_all
from app.pipeline.filtering import score_recent_items
from app.db import repository as repo
from app.services.reporter import generate_report_for_subscription
from app.services.mail_sender import send_pending_reports

if __name__ == "__main__":
    crawl_all()
    score_recent_items(report_days=1)
    for sub in repo.get_enabled_subscriptions("daily"):
        generate_report_for_subscription(sub, "daily")
    send_pending_reports()
