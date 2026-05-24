from app.db import repository as repo
from app.pipeline.filtering import score_recent_items
from app.services.reporter import generate_report_for_subscription

if __name__ == "__main__":
    print("开始打分最近数据...")
    score_recent_items(report_days=1)

    subs = repo.get_enabled_subscriptions("daily")
    if not subs:
        print("没有启用的日报订阅")
    for sub in subs:
        report_id = generate_report_for_subscription(sub, "daily")
        print(f"已生成日报 report_id={report_id} topic={sub['topic_name']}")
