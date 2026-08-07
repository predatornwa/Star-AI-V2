from database.database import (
    initialize_database,
    get_unprocessed_articles,
    mark_article_processed,
)

from ai.gemini_engine import analyze_article
from data.draft_manager import save_draft
from media.intelligence.pipeline import (
    run_media_pipeline,
)
from publisher.publisher_router import PublisherRouter


class Newsroom:

    MINIMUM_IMPORTANCE = 60

    def __init__(
        self,
        newsroom: str | None = None,
    ):
        self.publisher_router = PublisherRouter()

        self.newsroom = (
            newsroom.strip().lower()
            if newsroom
            else None
        )

    def run(self):

        initialize_database()

        # ---------------------------------
        # Select article by newsroom
        # ---------------------------------

        articles = get_unprocessed_articles(
            limit=1,
            newsroom=self.newsroom,
        )

        if not articles:

            if self.newsroom:
                print(
                    f"No unprocessed articles found "
                    f"for newsroom: "
                    f"{self.newsroom.upper()}"
                )
            else:
                print(
                    "No unprocessed articles found."
                )

            return

        article = articles[0]

        print("\n" + "=" * 80)
        print("PROCESSING ARTICLE")
        print("=" * 80)

        if self.newsroom:
            print(
                f"Newsroom: "
                f"{self.newsroom.upper()}"
            )

        print(
            f"Topic: "
            f"{article.get('topic', 'Unknown')}"
        )

        print(
            f"Title: "
            f"{article['title']}"
        )

        try:
            result = analyze_article(
                article
            )

        except Exception as e:

            print(
                "\nGemini analysis failed:"
            )

            print(e)

            return

        importance = result[
            "article"
        ]["importance"]

        print(
            "\nImportance:",
            importance,
        )

        if (
            importance
            < self.MINIMUM_IMPORTANCE
        ):

            print(
                f"Article skipped because "
                f"importance is below "
                f"{self.MINIMUM_IMPORTANCE}."
            )

            mark_article_processed(
                article["id"]
            )

            return

        print(
            "\nSearching for media..."
        )

        media_result = run_media_pipeline(
            article=article,
            analysis=result,
        )

        if media_result:

            print(
                f"Media provider selected: "
                f"{media_result['provider']}"
            )

        else:

            print(
                "No media provider found."
            )

            media_result = {
                "provider": None,
                "query": result[
                    "media"
                ]["query"],
                "preferred_type": result[
                    "media"
                ]["preferred_type"],
                "priority": result[
                    "media"
                ]["priority"],
                "status": "not_found",
            }

        draft = {

            "status": {

                "analysis": "completed",

                "media": media_result[
                    "status"
                ],

                "publishing": "pending",

            },

            "article": {

                "id": article["id"],

                "title": article["title"],

                "source": article["source"],

                "published": article[
                    "published"
                ],

                "url": article["link"],

                "topic": article.get(
                    "topic",
                    "",
                ),

                "newsroom": article.get(
                    "newsroom",
                    "",
                ),

            },

            "analysis": result["article"],

            "entities": result["entities"],

            "social": result["social"],

            "hashtags": result["hashtags"],

            "media": media_result,

        }

        save_draft(
            draft
        )

        print(
            "\nDraft saved successfully."
        )

        print(
            "\nPublishing..."
        )

        results = (
            self.publisher_router.publish(
                draft
            )
        )

        print(
            "\nPublishing Results"
        )

        print(
            "=" * 80
        )

        for publish_result in results:

            print(
                f"{publish_result['platform']}: "
                f"{publish_result['status']}"
            )

        mark_article_processed(
            article["id"]
        )

        print(
            "\nArticle marked as processed."
        )

        print(
            "\nNewsroom finished successfully."
        )