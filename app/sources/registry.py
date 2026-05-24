from app.sources.arxiv_api import ArxivApiCrawler
from app.sources.openalex_api import OpenAlexCrawler
from app.sources.crossref_api import CrossrefCrawler
from app.sources.semantic_scholar_api import SemanticScholarCrawler
from app.sources.hackernews_api import HackerNewsCrawler
from app.sources.github_api import GitHubSearchCrawler
from app.sources.rss import RssCrawler

API_CRAWLERS = [
    ArxivApiCrawler(),
    OpenAlexCrawler(),
    CrossrefCrawler(),
    SemanticScholarCrawler(),
    HackerNewsCrawler(),
    GitHubSearchCrawler(),
]

DEFAULT_RSS_SOURCES = [
    ("MIT Technology Review AI", "https://www.technologyreview.com/feed/", "tech_news"),
    ("IEEE Spectrum Robotics", "https://spectrum.ieee.org/rss/robotics", "tech_news"),
]
