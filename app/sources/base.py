from abc import ABC, abstractmethod
from app.models.item import RawItem

class SourceCrawler(ABC):
    source_name: str
    source_kind: str

    @abstractmethod
    def fetch(self, query: str, limit: int = 20) -> list[RawItem]:
        raise NotImplementedError
