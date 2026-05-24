from flask import Flask, render_template, request, redirect, url_for, session, flash
from pathlib import Path
import sqlite3
import os
import json
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]
PROJECT_DIR = BASE_DIR.parent

DB_PATH = os.getenv("DB_PATH", str(PROJECT_DIR / "data" / "xinfeng_v2.db"))

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "messagebee-dev-secret")


# =========================
# 数据库基础函数
# =========================

def get_conn():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_web_tables():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS web_users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS web_subscriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        topic TEXT NOT NULL,
        keywords TEXT NOT NULL,
        send_email TEXT NOT NULL,
        report_type TEXT NOT NULL DEFAULT 'weekly',
        send_weekday TEXT,
        send_time TEXT,
        is_active INTEGER DEFAULT 1,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES web_users(id)
    )
    """)

    conn.commit()
    conn.close()


init_web_tables()


# =========================
# AI 关键词扩展
# =========================

def expand_keywords_by_ai(topic: str):
    """
    优先调用你已有的 app/services/ai_client.py。
    如果项目里的 AI 接口还没配好，就用兜底词库，保证网页一定能跑。
    """
    topic = topic.strip()

    prompt = f"""
你是一个科研情报系统的关键词扩展助手。
用户输入的研究领域是：{topic}

请生成 10 个适合用于论文、新闻、GitHub 项目检索的关键词。
要求：
1. 包含中文关键词和英文关键词；
2. 包含近义词、上位词、常用技术表达；
3. 不要解释；
4. 只返回 JSON 数组，例如：
["关键词1", "keyword2"]
"""

    try:
        from app.services.ai_client import chat_completion

        result = chat_completion(prompt)

        if isinstance(result, str):
            text = result.strip()
        else:
            text = str(result).strip()

        start = text.find("[")
        end = text.rfind("]")

        if start != -1 and end != -1:
            arr = json.loads(text[start:end + 1])
            return [str(x).strip() for x in arr if str(x).strip()]

    except Exception as e:
        print("[WARN] AI关键词扩展失败，使用兜底词库：", e)

    return fallback_keywords(topic)


def fallback_keywords(topic: str):
    lower = topic.lower()

    if "水下" in topic or "underwater" in lower:
        return [
            "水下机器人",
            "水下视觉",
            "水下目标检测",
            "underwater robotics",
            "AUV",
            "ROV",
            "marine robot",
            "underwater perception",
            "underwater image enhancement",
            "ocean robotics"
        ]

    if "具身" in topic or "embodied" in lower:
        return [
            "具身智能",
            "机器人学习",
            "embodied AI",
            "robot learning",
            "vision language action",
            "VLA",
            "manipulation",
            "humanoid robot",
            "generalist robot",
            "robot foundation model"
        ]

    if "半导体" in topic or "芯片" in topic or "semiconductor" in lower:
        return [
            "半导体自动化",
            "晶圆搬运",
            "AOI视觉检测",
            "semiconductor automation",
            "wafer handling",
            "chip packaging",
            "die bonding",
            "visual inspection",
            "industrial control",
            "smart manufacturing"
        ]

    return [
        topic,
        f"{topic} 技术",
        f"{topic} 论文",
        f"{topic} 综述",
        f"{topic} 应用",
        f"{topic} benchmark",
        f"{topic} dataset",
        f"{topic} survey",
        f"{topic} GitHub",
        f"{topic} research"
    ]


# =========================
# 登录检查
# =========================

def current_user():
    if "user_id" not in session:
        return None

    conn = get_conn()
    user = conn.execute(
        "SELECT * FROM web_users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()
    conn.close()
    return user


def login_required():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return None


# =========================
# 路由
# =========================

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not email or not password:
            flash("用户名、邮箱和密码不能为空")
            return redirect(url_for("register"))

        conn = get_conn()
        try:
            conn.execute(
                """
                INSERT INTO web_users(username, email, password_hash)
                VALUES (?, ?, ?)
                """,
                (username, email, generate_password_hash(password))
            )
            conn.commit()
        except sqlite3.IntegrityError:
            flash("用户名已存在，请换一个")
            conn.close()
            return redirect(url_for("register"))

        conn.close()
        flash("注册成功，请登录")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        conn = get_conn()
        user = conn.execute(
            "SELECT * FROM web_users WHERE username = ?",
            (username,)
        ).fetchone()
        conn.close()

        if not user or not check_password_hash(user["password_hash"], password):
            flash("用户名或密码错误")
            return redirect(url_for("login"))

        session["user_id"] = user["id"]
        session["username"] = user["username"]
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    check = login_required()
    if check:
        return check

    user = current_user()

    conn = get_conn()
    subscriptions = conn.execute(
        """
        SELECT * FROM web_subscriptions
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        (user["id"],)
    ).fetchall()
    conn.close()

    return render_template(
        "dashboard.html",
        user=user,
        subscriptions=subscriptions
    )


@app.route("/expand", methods=["POST"])
def expand():
    check = login_required()
    if check:
        return check

    topic = request.form.get("topic", "").strip()

    if not topic:
        flash("请先输入你想订阅的领域")
        return redirect(url_for("dashboard"))

    keywords = expand_keywords_by_ai(topic)

    session["pending_topic"] = topic
    session["pending_keywords"] = keywords

    return redirect(url_for("keyword_confirm"))


@app.route("/keyword-confirm", methods=["GET", "POST"])
def keyword_confirm():
    check = login_required()
    if check:
        return check

    topic = session.get("pending_topic")
    keywords = session.get("pending_keywords", [])

    if not topic:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        action = request.form.get("action")

        if action == "regen":
            keywords = expand_keywords_by_ai(topic)
            session["pending_keywords"] = keywords
            return redirect(url_for("keyword_confirm"))

        selected = request.form.getlist("keywords")
        extra = request.form.get("extra_keywords", "").strip()

        final_keywords = []

        for kw in selected:
            kw = kw.strip()
            if kw and kw not in final_keywords:
                final_keywords.append(kw)

        if extra:
            for kw in extra.replace("，", ",").split(","):
                kw = kw.strip()
                if kw and kw not in final_keywords:
                    final_keywords.append(kw)

        if not final_keywords:
            flash("至少保留一个关键词")
            return redirect(url_for("keyword_confirm"))

        session["final_keywords"] = final_keywords
        return redirect(url_for("schedule"))

    return render_template(
        "keyword_confirm.html",
        topic=topic,
        keywords=keywords
    )


@app.route("/schedule", methods=["GET", "POST"])
def schedule():
    check = login_required()
    if check:
        return check

    user = current_user()
    topic = session.get("pending_topic")
    keywords = session.get("final_keywords")

    if not topic or not keywords:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        send_email = request.form.get("send_email", "").strip()
        report_type = request.form.get("report_type", "weekly")
        send_weekday = request.form.get("send_weekday", "Monday")
        send_time = request.form.get("send_time", "09:00")

        if not send_email:
            flash("发送邮箱不能为空")
            return redirect(url_for("schedule"))

        conn = get_conn()
        conn.execute(
            """
            INSERT INTO web_subscriptions
            (user_id, topic, keywords, send_email, report_type, send_weekday, send_time)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user["id"],
                topic,
                json.dumps(keywords, ensure_ascii=False),
                send_email,
                report_type,
                send_weekday,
                send_time
            )
        )
        conn.commit()
        conn.close()

        session.pop("pending_topic", None)
        session.pop("pending_keywords", None)
        session.pop("final_keywords", None)

        flash("订阅已保存")
        return redirect(url_for("dashboard"))

    return render_template(
        "schedule.html",
        user=user,
        topic=topic,
        keywords=keywords
    )


@app.route("/delete-subscription/<int:sub_id>", methods=["POST"])
def delete_subscription(sub_id):
    check = login_required()
    if check:
        return check

    user = current_user()

    conn = get_conn()
    conn.execute(
        """
        DELETE FROM web_subscriptions
        WHERE id = ? AND user_id = ?
        """,
        (sub_id, user["id"])
    )
    conn.commit()
    conn.close()

    flash("订阅已删除")
    return redirect(url_for("dashboard"))


@app.template_filter("load_keywords")
def load_keywords(value):
    try:
        return json.loads(value)
    except Exception:
        return []