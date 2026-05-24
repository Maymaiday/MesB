from datetime import datetime
import markdown
from app.db import repository as repo
from app.services.ai_client import chat_completion, has_ai_config

def generate_report_for_subscription(sub: dict, report_type: str = "daily") -> int:
    days = 1 if report_type == "daily" else 7
    top_items = repo.get_top_scored_items(sub["topic_id"], days=days, limit=12)

    title = f"{sub['display_name']}{'日报' if report_type == 'daily' else '周报'} - {datetime.now().strftime('%Y-%m-%d')}"

    if not top_items:
        content_md = f"# {title}\n\n本期没有筛选到足够高质量的候选内容。\n\n建议：增加数据源、放宽关键词、或扩大时间范围。"
    else:
        content_md = build_markdown_report(title, sub["display_name"], top_items, use_ai=has_ai_config())

    content_html = markdown.markdown(content_md, extensions=["tables"])
    return repo.insert_report(
        subscription_id=sub["id"],
        topic_id=sub["topic_id"],
        report_type=report_type,
        title=title,
        content_md=content_md,
        content_html=content_html,
    )

def build_markdown_report(title: str, topic_display: str, items: list[dict], use_ai: bool = False) -> str:
    lines = [f"# {title}", "", f"主题：{topic_display}", "", "## 一、本期重点内容", ""]

    if use_ai:
        ai_summary = generate_overall_ai_summary(topic_display, items)
        if ai_summary:
            lines += ["## 二、AI 综合分析", "", ai_summary, "", "## 三、候选条目明细", ""]

    for idx, item in enumerate(items, start=1):
        lines += [
            f"### {idx}. {item['title']}",
            "",
            f"- 来源：{item.get('source_name', '')}",
            f"- 类型：{item.get('item_type', '')}",
            f"- 时间：{item.get('published_at', '')}",
            f"- 综合分：{item.get('total_score', '')}",
            f"- 链接：{item.get('url', '')}",
            "",
        ]
        summary = item.get("summary") or ""
        if summary:
            lines += [summary[:700], ""]
    return "\n".join(lines)

def generate_overall_ai_summary(topic_display: str, items: list[dict]) -> str:

    brief = []

    for i, item in enumerate(items[:10], start=1):
        brief.append(
            f"{i}. 标题：{item.get('title')}\n"
            f"来源：{item.get('source_name')}\n"
            f"摘要：{(item.get('summary') or '')[:500]}\n"
            f"链接：{item.get('url')}"
        )

    items_text = "\n\n".join(brief)

    generated_at = datetime.now().strftime("%Y年%m月%d日 %H:%M")

    prompt = f"""
你是科技情报分析员。

不要简单翻译新闻。
不要机械罗列。

你需要：
1. 总结最近发生了什么
2. 判断哪些内容真正重要
3. 分析技术趋势
4. 给出建议

必须使用简体中文输出。

主题：
{topic_display}

以下是候选内容：

{items_text}

请按下面格式输出：

# 本期总体趋势

# 最值得关注的内容

# 技术方向变化

# 建议后续关注什么
"""

    try:
        ai_text = chat_completion(prompt)
        return ai_text + f"\n\n# 报告生成时间\n\n{generated_at}"
    except Exception as e:
        return f"AI 分析生成失败：{e}"