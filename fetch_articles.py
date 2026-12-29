
            
import requests
import json
import os

from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, urldefrag


SOURCES = {
    "Foreign Affairs": "https://www.foreignaffairs.com/",
    "Foreign Policy": "https://foreignpolicy.com/",
    "INSS": "https://www.inss.org.il/"
}

HISTORY_FILE = "articles_history.json"


def load_history():
    if not os.path.exists(HISTORY_FILE):
        return {}

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        print("Warning: Could not read article history.")
        return {}


def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(
            history,
            file,
            ensure_ascii=False,
            indent=2
        )


def normalize_url(url):
    url = urldefrag(url)[0]
    parsed = urlparse(url)

    return parsed._replace(
        query="",
        fragment=""
    ).geturl().rstrip("/")


def fetch_articles(source_name, url):
    print(f"\nChecking {source_name}...")

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        articles = {}
        base_domain = urlparse(url).netloc.replace("www.", "")

        excluded_paths = (
            "/about",
            "/contact",
            "/subscribe",
            "/privacy",
            "/search",
            "/authors",
            "/author",
            "/category",
            "/tag",
            "/topics"
        )

        for link in soup.find_all("a", href=True):
            title = link.get_text(" ", strip=True)
            article_url = urljoin(url, link["href"])

            article_url = normalize_url(article_url)
            parsed = urlparse(article_url)

            article_domain = parsed.netloc.replace("www.", "")
            path = parsed.path.lower()

            if not title or len(title) < 25:
                continue

            if article_domain != base_domain:
                continue

            if not path or path == "/":
                continue

            if path.startswith(excluded_paths):
                continue

            if path.endswith((
                ".jpg", ".jpeg", ".png",
                ".pdf", ".gif", ".css", ".js"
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
        print(f"Error checking {source_name}: {error}")
        return []


def main():
    history = load_history()

    total_found = 0
    total_new = 0
    total_duplicates = 0

    new_articles = []

    for source_name, url in SOURCES.items():

        articles = fetch_articles(source_name, url)

        source_new = 0
        source_duplicates = 0

        total_found += len(articles)

        for article in articles:

            article_url = article["url"]

            if article_url in history:
                source_duplicates += 1
                continue

            history[article_url] = article

            new_articles.append(article)
            source_new += 1

        total_new += source_new
        total_duplicates += source_duplicates

        print(f"\nReport: {source_name}")
        print(f"Found: {len(articles)}")
        print(f"New: {source_new}")
        print(f"Previously collected: {source_duplicates}")

    save_history(history)

    print("\n========== FINAL REPORT ==========")
    print(f"Total found: {total_found}")
    print(f"New articles: {total_new}")
    print(f"Previously collected: {total_duplicates}")
    print(f"Total in history: {len(history)}")

    print("\n========== NEW ARTICLES ==========")

    for article in new_articles:
        print("\nSource:", article["source"])
        print("Title:", article["title"])
        print("URL:", article["url"])

    print("\nArticle collection completed.")


if __name__ == "__main__":
    main()
        
                    