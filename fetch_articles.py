
import json
import os

from extract_article import extract_article
from bs4 import BeautifulSoup
import requests

from urllib.parse import urljoin, urlparse, urldefrag


SOURCES = {
    "Foreign Affairs": "https://www.foreignaffairs.com/",
    "Foreign Policy": "https://foreignpolicy.com/",
    "INSS": "https://www.inss.org.il/"
}

HISTORY_FILE = "articles_history.json"
MAX_ARTICLES_PER_SOURCE = 3


def load_history():
    if not os.path.exists(HISTORY_FILE):
        return {}

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        print("Warning: Could not read history.")
        return {}


def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, ensure_ascii=False, indent=2)


def normalize_url(url):
    url = urldefrag(url)[0]
    parsed = urlparse(url)

    return parsed._replace(
        query="",
        fragment=""
    ).geturl().rstrip("/")


def fetch_articles(source_name, url):
    print(f"\nChecking {source_name}...")

    try:
        response = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=30
        )

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        articles = {}

        base_domain = urlparse(url).netloc.replace("www.", "")

        excluded_paths = (
            "/about", "/contact", "/subscribe",
            "/privacy", "/search", "/authors",
            "/author", "/category", "/tag", "/topics"
        )

        for link in soup.find_all("a", href=True):

            title = link.get_text(" ", strip=True)
            article_url = normalize_url(
                urljoin(url, link["href"])
            )

            parsed = urlparse(article_url)

            domain = parsed.netloc.replace("www.", "")
            path = parsed.path.lower()

            if not title or len(title) < 25:
                continue

            if domain != base_domain:
                continue

            if not path or path == "/":
                continue

            if path.startswith(excluded_paths):
                continue

            if path.endswith((
                ".jpg", ".jpeg", ".png", ".pdf",
                ".gif", ".css", ".js"
            )):
                continue

            articles[article_url] = {
                "source": source_name,
                "title": title,
                "url": article_url
            }

        result = list(articles.values())

        print(f"Unique links found: {len(result)}")

        return result

    except requests.RequestException as error:
        print(f"Collection error: {error}")
        return []


def process_article(article, history):

    url = article["url"]

    print("\n--------------------------------")
    print("Processing:", article["title"])
    print("Source:", article["source"])

    result = extract_article(url)

    text = result.get("text")

    if not text:
        print("Extraction failed.")
        print("Article will be retried later.")
        return False

    available_words = result.get("available_words", 0)

    if available_words <= 0:
        print("No usable article text.")
        return False

    # Store metadata only.
    # Never store the article text here.

    history[url] = {
        "source": article["source"],
        "title": result.get("title") or article["title"],
        "url": url,
        "author": result.get("author"),
        "date": result.get("date"),
        "available_words": available_words,
        "total_words": None,
        "access_status": "partial_or_unverified"
    }

    print("Available words:", available_words)
    print("Total article words: Unknown")
    print("Access status: Partial or unverified")
    print("Article text was not saved.")

    return True


def main():

    history = load_history()

    total_found = 0
    total_previous = 0
    total_processed = 0
    total_failed = 0

    for source_name, source_url in SOURCES.items():

        articles = fetch_articles(source_name, source_url)

        total_found += len(articles)

        new_articles = [
    article for article in articles
    if (
        article["url"] not in history
        or not history[article["url"]].get("access_status")
    )
]

        previous = len(articles) - len(new_articles)
        total_previous += previous

        selected = new_articles[:MAX_ARTICLES_PER_SOURCE]

        print(f"\n========== {source_name} ==========")
        print("Found:", len(articles))
        print("Previously processed:", previous)
        print("New candidates:", len(new_articles))
        print("Selected for extraction:", len(selected))

        source_processed = 0
        source_failed = 0

        for article in selected:

            success = process_article(article, history)

            if success:
                source_processed += 1
            else:
                source_failed += 1

            save_history(history)

        total_processed += source_processed
        total_failed += source_failed

        print("\nSource summary:")
        print("Processed:", source_processed)
        print("Failed:", source_failed)

    save_history(history)

    print("\n========== FINAL REPORT ==========")
    print("Total links found:", total_found)
    print("Previously processed:", total_previous)
    print("Successfully extracted:", total_processed)
    print("Extraction failures:", total_failed)
    print("Articles in history:", len(history))

    print("\nArticle extraction completed.")


if __name__ == "__main__":
    main()
