
import requests
import trafilatura

from trafilatura.metadata import extract_metadata
from urllib.parse import urlparse


def extract_article(url):

    print(f"\nExtracting article: {url}")

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    result = {
        "url": url,
        "title": None,
        "author": None,
        "date": None,
        "text": None,
        "available_words": 0,
        "total_words": None,
        "access_status": "unavailable",
        "storage_allowed": False,
        "analysis_note": None
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

        content_type = response.headers.get(
            "Content-Type", ""
        )

        if "html" not in content_type.lower():
            result["analysis_note"] = (
                "The page is not an HTML article."
            )
            return result

        downloaded = response.text

        metadata = extract_metadata(downloaded)

        if metadata:
            result["title"] = metadata.title
            result["author"] = metadata.author
            result["date"] = metadata.date

        text = trafilatura.extract(
            downloaded,
            include_comments=False,
            include_tables=False,
            favor_precision=True
        )

        if not text:
            result["analysis_note"] = (
                "No readable article text was extracted."
            )
            return result

        word_count = len(text.split())

        result["text"] = text
        result["available_words"] = word_count
        result["access_status"] = "partial_or_unverified"

        result["analysis_note"] = (
            "Extracted text is available, "
            "but full article access is not verified. "
            "Total article word count is unknown."
        )

        print("Title:", result["title"])
        print("Author:", result["author"])
        print("Date:", result["date"])
        print("Available words:", word_count)
        print("Access: Partial or unverified")

        return result

    except requests.RequestException as error:

        result["analysis_note"] = (
            f"Access error: {error}"
        )

        print("Access error:", error)

        return result


if __name__ == "__main__":

    test_url = input(
        "Enter an article URL: "
    ).strip()

    if test_url.startswith(("https://", "http://")):
        result = extract_article(test_url)

        print("\nExtraction completed.")
        print("Status:", result["access_status"])
        print("Available words:", result["available_words"])

    else:
        print("Invalid article URL.")
