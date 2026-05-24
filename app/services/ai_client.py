from openai import OpenAI
from app.config.settings import settings


def has_ai_config() -> bool:
    return bool(
        settings.openai_api_key
        and settings.openai_base_url
        and settings.openai_model
    )


def chat_completion(prompt: str) -> str:
    if not has_ai_config():
        return ""

    client = OpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
    )

    resp = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {
                "role": "system",
                "content": """
你是一个中文科技情报分析助手。

无论输入资料是中文还是英文，你都必须用简体中文输出。

你的任务不是简单翻译、摘抄或罗列新闻，而是：
1. 归纳本期发生了什么；
2. 判断哪些信息真正值得关注；
3. 分析技术趋势；
4. 给出后续关注建议。

输出要像科技情报简报，简洁、可靠、避免夸张。
""".strip(),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0.3,
    )

    return resp.choices[0].message.content or ""