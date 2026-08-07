from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any

import feedparser

from collector.article_fetcher import fetch_article
from database.database import (
    initialize_database,
    save_article,
)


SOURCES_PATH = Path("config/news_sources.json")

MAX_ARTICLE_AGE_DAYS = 7


def load_sources() -> list[dict[str, str]]:
    """
    Load publisher RSS feed definitions.
    """

    with SOURCES_PATH.open(
        "r",
        encoding="utf-8",
    ) as file:
        config = json.load(file)

    sources = config.get("sources", [])

    if not isinstance(sources, list):
        raise ValueError(
            "'sources' in news_sources.json must be a list."
        )

    return sources


def get_entry_source(
    entry: Any,
    default_source: str,
) -> str:
    """
    Read the article source from the RSS entry when available.
    """

    source = entry.get("source", {})

    if isinstance(source, dict):
        return source.get(
            "title",
            default_source,
        )

    return default_source


def parse_published_date(
    published: str,
) -> datetime | None:
    """
    Parse a standard RSS/email-style publication date.

    Returns a timezone-aware UTC datetime when successful.
    """

    published = str(
        published or ""
    ).strip()

    if not published:
        return None

    try:
        parsed = parsedate_to_datetime(
            published
        )
    except (
        TypeError,
        ValueError,
        OverflowError,
    ):
        return None

    if parsed is None:
        return None

    if parsed.tzinfo is None:
        parsed = parsed.replace(
            tzinfo=timezone.utc
        )

    return parsed.astimezone(
        timezone.utc
    )


def is_article_fresh(
    published: str,
    max_age_days: int = MAX_ARTICLE_AGE_DAYS,
) -> bool:
    """
    Return True only when an article has a valid
    publication date within the allowed freshness window.

    Unknown dates, future dates, and stale articles
    are rejected.
    """

    published_date = parse_published_date(
        published
    )

    if published_date is None:
        return False

    now = datetime.now(
        timezone.utc
    )

    if published_date > now:
        return False

    oldest_allowed = (
        now
        - timedelta(
            days=max_age_days
        )
    )

    return (
        published_date
        >= oldest_allowed
    )


def get_latest_news(
    source_config: dict[str, str],
    limit: int = 5,
) -> list[dict]:
    """
    Read recent stories from one publisher RSS feed.

    Only articles published within the configured
    freshness window are returned.
    """

    feed_url = source_config["url"]
    source_name = source_config["name"]

    topic = source_config.get(
        "topic",
        "Technology",
    )

    newsroom = source_config.get(
        "newsroom",
        "tech",
    )

    feed = feedparser.parse(
        feed_url
    )

    if feed.bozo:
        print(
            f"Warning: feed parsing issue "
            f"for {source_name}"
        )
        print(feed.bozo_exception)

    news = []

    for entry in feed.entries:

        title = str(
            entry.get(
                "title",
                "",
            )
        ).strip()

        link = str(
            entry.get(
                "link",
                "",
            )
        ).strip()

        published = str(
            entry.get(
                "published",
                entry.get(
                    "updated",
                    "",
                ),
            )
        ).strip()

        if not title or not link:
            continue

        if not is_article_fresh(
            published
        ):
            print(
                f"Skipping stale/invalid article: "
                f"{title}"
            )
            continue

        news.append(
            {
                "title": title,
                "link": link,
                "published": published,
                "source": get_entry_source(
                    entry,
                    source_name,
                ),
                "topic": topic,
                "newsroom": newsroom,
                "rss_summary": entry.get(
                    "summary",
                    "",
                ),
            }
        )

        if len(news) >= limit:
            break

    return news


def collect_articles(
    limit_per_source: int = 5,
    newsroom: str | None = None,
) -> None:
    """
    Collect fresh articles, extract their full text,
    and save them.

    When a newsroom is supplied, only RSS sources
    assigned to that newsroom are collected.
    """

    initialize_database()

    sources = load_sources()

    if newsroom:

        newsroom = (
            newsroom
            .strip()
            .lower()
        )

        sources = [
            source
            for source in sources
            if str(
                source.get(
                    "newsroom",
                    "",
                )
            ).strip().lower()
            == newsroom
        ]

        if not sources:

            print(
                f"No RSS sources configured "
                f"for newsroom: {newsroom}"
            )

            return

        print(
            f"\nCollecting newsroom: "
            f"{newsroom.upper()}"
        )

    else:

        print(
            "\nCollecting all configured "
            "newsrooms."
        )

    for source_config in sources:

        source_name = source_config[
            "name"
        ]

        source_newsroom = (
            source_config.get(
                "newsroom",
                "unknown",
            )
        )

        print(
            f"\n{'=' * 80}"
        )

        print(
            f"SOURCE: {source_name}"
        )

        print(
            f"NEWSROOM: "
            f"{str(source_newsroom).upper()}"
        )

        print(
            f"{'=' * 80}"
        )

        articles = get_latest_news(
            source_config,
            limit=limit_per_source,
        )

        if not articles:

            print(
                "No fresh articles found."
            )

            continue

        for index, article in enumerate(
            articles,
            start=1,
        ):

            print(
                f"\n{index}. "
                f"{article['title']}"
            )

            print(
                f"URL: "
                f"{article['link']}"
            )

            print(
                f"Published: "
                f"{article['published']}"
            )

            extracted = fetch_article(
                article["link"]
            )

            if extracted:

                article["content"] = (
                    extracted["content"]
                )

                print(
                    "Full article extracted: "
                    f"{len(article['content'])} "
                    "characters"
                )

            else:

                article["content"] = (
                    article.get(
                        "rss_summary",
                        "",
                    )
                )

                print(
                    "Full extraction failed; "
                    "using RSS summary."
                )

            was_saved = save_article(
                article,
                article["topic"],
            )

            if was_saved:

                print(
                    "Saved to database: Yes"
                )

            else:

                print(
                    "Saved to database: "
                    "No — duplicate"
                )


def main() -> None:
    """
    Command-line entry point.

    Examples:

        python -m collector.rss_collector

        python -m collector.rss_collector tech

        python -m collector.rss_collector sports
    """

    newsroom = None

    if len(sys.argv) > 1:
        newsroom = sys.argv[1]

    collect_articles(
        limit_per_source=5,
        newsroom=newsroom,
    )


if __name__ == "__main__":
    main()