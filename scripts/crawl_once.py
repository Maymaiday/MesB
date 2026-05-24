from app.pipeline.orchestrator import crawl_all

if __name__ == "__main__":
    result = crawl_all()
    print(f"采集完成 fetched={result['fetched']} inserted={result['inserted']}")
