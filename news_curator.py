"""
The Daily News Curator
======================
Uses Amazon Nova Act to search Google News for specified topics,
extract top headlines and links, and save results to CSV + MongoDB.

Features:
  - Parallel topic searches (concurrent browser sessions)
  - Headline deduplication
  - AI-powered article summarization
  - CSV + MongoDB dual storage
"""

import os
import csv
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv
from pydantic import BaseModel
from nova_act import NovaAct

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
load_dotenv()
API_KEY = os.getenv("NOVA_ACT_API_KEY")

TOPICS = [
    "F1 Formula 1 racing news",
    "AWS Amazon Web Services updates",
    "Geopolitics war latest news",
    "DevOps Kubernetes IT latest updates",
]

MAX_PARALLEL = 2  # number of concurrent browser sessions

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
LOGS_DIR = os.path.join(os.path.dirname(__file__), "logs")

# ---------------------------------------------------------------------------
# Pydantic schemas
# ---------------------------------------------------------------------------
class Article(BaseModel):
    headline: str
    link: str
    source: str

class TopArticles(BaseModel):
    articles: list[Article]

# ---------------------------------------------------------------------------
# Core: search one topic and extract articles
# ---------------------------------------------------------------------------
def search_topic(topic: str) -> list[dict]:
    """Open Google News, search for a topic, and return top 3 articles."""
    print(f"\n{'='*60}")
    print(f"  Searching: {topic}")
    print(f"{'='*60}")

    with NovaAct(
        starting_page="https://news.google.com",
        nova_act_api_key=API_KEY,
        logs_directory=LOGS_DIR,
    ) as nova:
        # Step 1: Search for the topic
        nova.act(
            f'Click on the search icon, type "{topic}" in the search box, '
            f"and press Enter to search."
        )

        # Step 2: Extract top 3 articles
        result = nova.act_get(
            "Look at the search results on this page. "
            "Return the top 3 news articles you can see. "
            "For each article return the headline text, "
            "the URL/link of the article, "
            "and the source/publisher name. "
            "If you cannot find a link, return an empty string for link.",
            schema=TopArticles.model_json_schema(),
        )

        articles = TopArticles.model_validate(result.parsed_response)

        # Step 3: Generate a one-line summary for each article
        summaries = {}
        for art in articles.articles[:3]:
            try:
                summary_result = nova.act_get(
                    f'Based on the headline "{art.headline}" from {art.source}, '
                    f"write a one-sentence summary of what this article is likely about. "
                    f"Keep it under 30 words.",
                )
                summaries[art.headline] = summary_result.response or ""
            except Exception:
                summaries[art.headline] = ""

        results = []
        for art in articles.articles[:3]:
            results.append({
                "topic": topic,
                "headline": art.headline,
                "link": art.link,
                "source": art.source,
                "summary": summaries.get(art.headline, ""),
                "fetched_at": datetime.now().isoformat(),
            })

        for i, r in enumerate(results, 1):
            print(f"  {i}. [{r['source']}] {r['headline']}")
            if r["summary"]:
                print(f"     > {r['summary']}")

        return results

# ---------------------------------------------------------------------------
# Parallel search across all topics
# ---------------------------------------------------------------------------
def search_all_topics_parallel(topics: list[str]) -> list[dict]:
    """Search all topics concurrently using a thread pool."""
    all_results = []
    with ThreadPoolExecutor(max_workers=MAX_PARALLEL) as pool:
        futures = {pool.submit(search_topic, t): t for t in topics}
        for future in as_completed(futures):
            topic = futures[future]
            try:
                articles = future.result()
                all_results.extend(articles)
            except Exception as e:
                print(f"  ERROR searching '{topic}': {e}")
    return all_results

# ---------------------------------------------------------------------------
# Deduplication
# ---------------------------------------------------------------------------
def deduplicate(articles: list[dict]) -> list[dict]:
    """Remove articles with duplicate headlines (keeps first occurrence)."""
    seen = set()
    unique = []
    for art in articles:
        key = art["headline"].strip().lower()
        if key not in seen:
            seen.add(key)
            unique.append(art)
    return unique

# ---------------------------------------------------------------------------
# Save to CSV
# ---------------------------------------------------------------------------
FIELDS = ["topic", "headline", "link", "source", "summary", "fetched_at"]

def save_to_csv(all_results: list[dict]) -> str:
    """Save the collected articles to a timestamped CSV file."""
    os.makedirs(DATA_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    filepath = os.path.join(DATA_DIR, f"news_{timestamp}.csv")

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(all_results)

    return filepath

# ---------------------------------------------------------------------------
# Save to MongoDB
# ---------------------------------------------------------------------------
def save_to_mongodb(all_results: list[dict]) -> bool:
    """Save articles to a local MongoDB collection. Returns True on success."""
    try:
        from pymongo import MongoClient
        from pymongo.errors import ConnectionFailure

        client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=3000)
        client.admin.command("ping")

        db = client["news_curator"]
        collection = db["articles"]

        for art in all_results:
            # Upsert: avoid duplicates if re-run same day
            collection.update_one(
                {"headline": art["headline"], "topic": art["topic"]},
                {"$set": art},
                upsert=True,
            )

        total = collection.count_documents({})
        print(f"  MongoDB: {len(all_results)} articles upserted ({total} total in DB)")
        client.close()
        return True
    except Exception as e:
        print(f"  MongoDB: skipped ({e})")
        return False

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    if not API_KEY:
        print("ERROR: NOVA_ACT_API_KEY not found. Check your .env file.")
        return

    print("=" * 60)
    print("  The Daily News Curator")
    print(f"  Topics: {len(TOPICS)} | Parallel: {MAX_PARALLEL}")
    print(f"  Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 60)

    # Search all topics in parallel
    all_results = search_all_topics_parallel(TOPICS)

    # Deduplicate
    before = len(all_results)
    all_results = deduplicate(all_results)
    dupes = before - len(all_results)

    if all_results:
        # Save to CSV
        filepath = save_to_csv(all_results)

        # Save to MongoDB (gracefully skips if not running)
        save_to_mongodb(all_results)

        print(f"\n{'='*60}")
        print(f"  Done! {len(all_results)} articles saved")
        if dupes:
            print(f"  ({dupes} duplicate(s) removed)")
        print(f"  CSV: {filepath}")
        print(f"{'='*60}")
    else:
        print("\nNo articles were found. Check the logs for details.")

if __name__ == "__main__":
    main()
