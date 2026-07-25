from __future__ import annotations

from typing import Optional

import requests
import trafilatura


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;"
        "q=0.9,image/avif,image/webp,*/*;q=0.8"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


def download_article_html(
    url: str,
    timeout: int = 20,
) -> Optional[str]:
    """
    Download an article webpage.

    Returns the HTML string when successful.
    Returns None when downloading fails.
    """

    if not url:
        return None

    try:
        response = requests.get(
            url,
            headers=DEFAULT_HEADERS,
            timeout=timeout,
            allow_redirects=True,
        )

        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "").lower()

        if "html" not in content_type:
            print(
                f"Skipped non-HTML response: "
                f"{content_type or 'unknown'}"
            )
            return None

        return response.text

    except requests.RequestException as error:
        print(f"Article download failed for {url}")
        print(error)
        return None


def extract_article_text(html: str) -> Optional[str]:
    """
    Extract clean article text from downloaded HTML.
    """

    if not html:
        return None

    text = trafilatura.extract(
        html,
        include_comments=False,
        include_tables=False,
        include_links=False,
        favor_precision=True,
    )

    if not text:
        return None

    text = text.strip()

    if len(text) < 200:
        return None

    return text


def fetch_article(url: str) -> Optional[dict]:
    """
    Download and extract a full article.

    Returns:
        {
            "url": str,
            "content": str
        }

    Returns None when extraction fails.
    """

    html = download_article_html(url)

    if not html:
        return None

    content = extract_article_text(html)

    if not content:
        print(f"Could not extract useful article text from {url}")
        return None

    return {
        "url": url,
        "content": content,
    }