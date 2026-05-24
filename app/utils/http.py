import requests
from app.config.settings import settings

DEFAULT_HEADERS = {
    "User-Agent": "MessageBee/2.0 academic-tech-intelligence"
}

def get_json(url: str, params: dict | None = None, headers: dict | None = None) -> dict:
    h = dict(DEFAULT_HEADERS)
    if headers:
        h.update(headers)
    r = requests.get(url, params=params, headers=h, timeout=settings.http_timeout)
    r.raise_for_status()
    return r.json()

def get_text(url: str, params: dict | None = None, headers: dict | None = None) -> str:
    h = dict(DEFAULT_HEADERS)
    if headers:
        h.update(headers)
    r = requests.get(url, params=params, headers=h, timeout=settings.http_timeout)
    r.raise_for_status()
    return r.text
