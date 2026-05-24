from dataclasses import dataclass, asdict
from typing import Optional, Any
import json

@dataclass
class RawItem:
    source_name: str
    source_kind: str
    item_type: str
    title: str
    summary: str = ""
    url: str = ""
    published_at: str = ""
    authors: str = ""
    venue: str = ""
    external_id: str = ""
    raw: Optional[dict[str, Any]] = None

    def raw_json(self) -> str:
        return json.dumps(self.raw or {}, ensure_ascii=False)
