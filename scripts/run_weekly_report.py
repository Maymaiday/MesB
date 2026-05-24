from app.db import repository as repo
from app.pipeline.filtering import score_recent_items
from app.services.reporter import generate_report_for_subscription

if __name__ == "__main__":
    print("开始打分最近 7 天数据...")
    score_recent_items(report_days=7)

    subs = repo.get_enabled_subscriptions("weekly")
    if not subs:
        print("没有启用的周报订阅")
    for sub in subs:
        report_id = generate_report_for_subscription(sub, "weekly")
        print(f"已生成周报 report_id={report_id} topic={sub['topic_name']}")
