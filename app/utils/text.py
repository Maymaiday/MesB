import hashlib
import re
from html import unescape

_SPACE_RE = re.compile(r"\s+")
_PUNCT_RE = re.compile(r"[^\w\u4e00-\u9fff]+")

def clean_text(text: str | None) -> str:
    if not text:
        return ""
    text = unescape(text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = _SPACE_RE.sub(" ", text).strip()
    return text

def normalize_for_hash(text: str | None) -> str:
    text = clean_text(text).lower()
    text = _PUNCT_RE.sub(" ", text)
    text = _SPACE_RE.sub(" ", text).strip()
    return text

def md5_text(text: str | None) -> str:
    return hashlib.md5((text or "").encode("utf-8")).hexdigest()
