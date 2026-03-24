from firecrawl import Firecrawl
import pickle
import os
import hashlib

from firecrawl.v2.types import CrawlJob

fc = Firecrawl(api_key='fc-1f5b6de485ba44ce8dd60eca7d119881')

url = "https://www.citybeats.at/de/"
crawl_limit = 50

cache_key = hashlib.sha256()
cache_key.update(url.encode('utf-8'))
cache_key.update(str(crawl_limit).encode('utf-8'))
cache_path = f"cache/{cache_key.hexdigest()}.pkl"

if os.path.exists(cache_path):
    with open(cache_path, "rb") as f:
        docs = pickle.load(f)
else:
    docs = fc.crawl(url=url, limit=crawl_limit)
    with open(cache_path, "wb") as f:
        pickle.dump(docs, f)

query = f"{url}\n"

for idx, doc in enumerate(docs.data):
    if doc.metadata is not None:
        query += f"===================\n"
        query += f"Crawled Page {idx}\n"
        query += f"Page Title: {doc.metadata.title}\n"
        query += f"Page URL: {doc.metadata.url}\n"
        query += f"===================\n\n"
        #query += doc.markdown
        query += "\n"

print(query)

