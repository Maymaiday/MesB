from app.config.settings import settings
from app.db import repository as repo

DEFAULT_EMAIL = settings.mail_to or "test@example.com"

TOPICS = [
    {
        "name": "underwater_robotics",
        "display": "水下机器人科技情报",
        "desc": "AUV、ROV、水下视觉、水下SLAM、海洋机器人等方向",
        "keywords": [
            ("underwater robotics", 2.0),
            ("AUV", 1.8),
            ("ROV", 1.8),
            ("underwater vision", 1.7),
            ("marine robot", 1.6),
            ("underwater SLAM", 1.8),
            ("sonar", 1.2),
            ("ocean robot", 1.4),
        ],
    },
    {
        "name": "embodied_ai",
        "display": "具身智能科技情报",
        "desc": "Embodied AI、机器人学习、VLA、移动操作等方向",
        "keywords": [
            ("embodied AI", 2.0),
            ("robot learning", 1.8),
            ("vision language action", 1.8),
            ("VLA", 1.6),
            ("mobile manipulation", 1.6),
            ("humanoid robot", 1.5),
            ("policy learning", 1.2),
            ("robot foundation model", 1.8),
        ],
    },
]

if __name__ == "__main__":
    user_id = repo.get_or_create_user(DEFAULT_EMAIL)
    for t in TOPICS:
        topic_id = repo.get_or_create_topic(t["name"], t["display"], t["desc"])
        for kw, weight in t["keywords"]:
            repo.add_keyword(topic_id, kw, weight)
        repo.add_subscription(user_id, topic_id, "daily")
        repo.add_subscription(user_id, topic_id, "weekly")
        print(f"已添加主题：{t['display']}")
    print("默认主题初始化完成")
