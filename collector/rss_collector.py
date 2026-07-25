from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import feedparser

from collector.article_fetcher import fetch_article
from database.database import initialize_database, save_article


SOURCES_PATH = Path("config/news_sources.json")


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
        return source.get("title", default_source)

    return default_source


def get_latest_news(
    source_config: dict[str, str],
    limit: int = 5,
) -> list[dict]:
    """
    Read recent stories from one publisher RSS feed.
    """

    feed_url = source_config["url"]
    source_name = source_config["name"]
    topic = source_config.get("topic", "Technology")

    feed = feedparser.parse(feed_url)

    if feed.bozo:
        print(f"Warning: feed parsing issue for {source_name}")
        print(feed.bozo_exception)

    news = []

    for entry in feed.entries[:limit]:
        title = entry.get("title", "").strip()
        link = entry.get("link", "").strip()

        if not title or not link:
            continue

        news.append(
            {
                "title": title,
                "link": link,
                "published": entry.get(
                    "published",
                    entry.get("updated", "Unknown"),
                ),
                "source": get_entry_source(
                    entry,
                    source_name,
                ),
                "topic": topic,
                "rss_summary": entry.get("summary", ""),
            }
        )

    return news


def collect_articles(limit_per_source: int = 5) -> None:
    """
    Collect articles, extract their full text, and save them.
    """

    initialize_database()

    sources = load_sources()

    for source_config in sources:
        source_name = source_config["name"]

        print(f"\n{'=' * 80}")
        print(f"SOURCE: {source_name}")
        print(f"{'=' * 80}")

        articles = get_latest_news(
            source_config,
            limit=limit_per_source,
        )

        if not articles:
            print("No articles found.")
            continue

        for index, article in enumerate(
            articles,
            start=1,
        ):
            print(f"\n{index}. {article['title']}")
            print(f"URL: {article['link']}")
            print(f"Published: {article['published']}")

            extracted = fetch_article(article["link"])

            if extracted:
                article["content"] = extracted["content"]

                print(
                    "Full article extracted: "
                    f"{len(article['content'])} characters"
                )
            else:
                # Safe fallback so the story can still enter the pipeline.
                article["content"] = article.get(
                    "rss_summary",
                    "",
                )

                print("Full extraction failed; using RSS summary.")

            was_saved = save_article(
                article,
                article["topic"],
            )

            if was_saved:
                print("Saved to database: Yes")
            else:
                print("Saved to database: No — duplicate")


if __name__ == "__main__":
    collect_articles(limit_per_source=5)