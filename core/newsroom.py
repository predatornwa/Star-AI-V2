from database.database import (
    initialize_database,
    get_unprocessed_articles,
    mark_article_processed,
)

from ai.gemini_engine import analyze_article
from data.draft_manager import save_draft
from media.media_router import MediaRouter
from publisher.publisher_router import PublisherRouter


class Newsroom:

    MINIMUM_IMPORTANCE = 60

    def __init__(self):
        self.media_router = MediaRouter()
        self.publisher_router = PublisherRouter()

    def run(self):

        initialize_database()

        articles = get_unprocessed_articles(limit=1)

        if not articles:
            print("No unprocessed articles found.")
            return

        article = articles[0]

        print("\n" + "=" * 80)
        print("PROCESSING ARTICLE")
        print("=" * 80)
        print(article["title"])

        try:
            result = analyze_article(article)

        except Exception as e:
            print("\nGemini analysis failed:")
            print(e)
            return

        importance = result["article"]["importance"]

        print("\nImportance:", importance)

        if importance < self.MINIMUM_IMPORTANCE:

            print(
                f"Article skipped because importance "
                f"is below {self.MINIMUM_IMPORTANCE}."
            )

            mark_article_processed(article["id"])
            return

        print("\nSearching for media...")

        media_result = self.media_router.search(
            article,
            result,
        )

        if media_result:

            print(
                f"Media provider selected: "
                f"{media_result['provider']}"
            )

        else:

            print("No media provider found.")

            media_result = {
                "provider": None,
                "query": result["media"]["query"],
                "preferred_type": result["media"]["preferred_type"],
                "priority": result["media"]["priority"],
                "status": "not_found",
            }

        draft = {

            "status": {

                "analysis": "completed",

                "media": media_result["status"],

                "publishing": "pending",

            },

            "article": {

                "id": article["id"],

                "title": article["title"],

                "source": article["source"],

                "published": article["published"],

                "url": article["link"],

            },

            "analysis": result["article"],

            "entities": result["entities"],

            "social": result["social"],

            "hashtags": result["hashtags"],

            "media": media_result,

        }

        save_draft(draft)

        print("\nDraft saved successfully.")

        print("\nPublishing...")

        results = self.publisher_router.publish(draft)

        print("\nPublishing Results")
        print("=" * 80)

        for result in results:

            print(
                f"{result['platform']}: "
                f"{result['status']}"
            )

        mark_article_processed(article["id"])

        print("\nArticle marked as processed.")

        print("\nNewsroom finished successfully.")