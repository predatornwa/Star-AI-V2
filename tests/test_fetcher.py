import feedparser

from collector.article_fetcher import fetch_article


feed_url = "https://feeds.bbci.co.uk/news/technology/rss.xml"

feed = feedparser.parse(feed_url)

if not feed.entries:
    raise RuntimeError("The RSS feed returned no articles.")

entry = feed.entries[0]

print("=" * 80)
print("TITLE")
print("=" * 80)
print(entry.get("title"))

print("\nURL")
print("=" * 80)
print(entry.get("link"))

result = fetch_article(entry.get("link"))

if not result:
    print("\nExtraction failed.")
else:
    print("\nEXTRACTED CONTENT")
    print("=" * 80)
    print(result["content"][:3000])

    print("\nCHARACTER COUNT")
    print("=" * 80)
    print(len(result["content"]))