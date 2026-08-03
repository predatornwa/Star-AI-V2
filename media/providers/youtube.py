from __future__ import annotations

import os

from dotenv import load_dotenv
from googleapiclient.discovery import build

from media.providers.base import MediaProvider
from media.intelligence.brief import (
    create_editorial_brief,
)
from media.intelligence.editorial_focus import (
    build_editorial_focus,
)
from media.intelligence.query_planner import (
    build_query_plan,
)

load_dotenv()


class YouTubeProvider(MediaProvider):

    name = "YouTube"

    def __init__(self):

        self.youtube = build(
            "youtube",
            "v3",
            developerKey=os.getenv(
                "YOUTUBE_API_KEY",
            ),
        )

    def can_handle(
        self,
        article,
        analysis,
    ):
        """
        The Media Router already decided to
        assign this request to YouTube.

        Therefore the provider can always
        handle the assignment.
        """

        return True

    def search(
        self,
        assignment: dict,
        article: dict,
        analysis: dict,
    ) -> list[dict]:
        """
        Search YouTube using the Version 2
        editorial query planner.
        """

        media_type = str(
            assignment.get(
                "media_type",
                "",
            )
        ).casefold()

        if media_type != "video":

            print(
                "YouTube skipped: "
                "assignment is not video."
            )

            return []

        brief = create_editorial_brief(
            article,
            analysis,
        )

        editorial_focus = (
            build_editorial_focus(
                article=article,
                analysis=analysis,
                brief=brief,
            )
        )

        query_plan = build_query_plan(
            brief,
            editorial_focus,
        )

        if not query_plan:

            print(
                "YouTube query planner "
                "returned no queries."
            )

            return []

        print("\nYouTube Search")
        print("-" * 40)

        candidates: list[dict] = []

        seen: set[str] = set()

        for plan in query_plan:

            query = plan["query"]
            reason = plan["reason"]

            print(
                f"Trying YouTube query: {query}"
            )

            print(
                f"Reason: {reason}"
            )

            try:

                request = (
                    self.youtube.search()
                    .list(
                        part="snippet",
                        q=query,
                        type="video",
                        maxResults=5,
                    )
                )

                response = request.execute()

            except Exception as error:

                print(
                    "YouTube request failed: "
                    f"{error}"
                )

                continue

            for item in response.get(
                "items",
                [],
            ):

                video_id = (
                    item.get("id", {})
                    .get("videoId")
                )

                if (
                    not video_id
                    or video_id in seen
                ):
                    continue

                seen.add(video_id)

                snippet = item.get(
                    "snippet",
                    {},
                )

                thumbnails = snippet.get(
                    "thumbnails",
                    {},
                )

                thumbnail = ""

                if "high" in thumbnails:

                    thumbnail = thumbnails[
                        "high"
                    ]["url"]

                elif "medium" in thumbnails:

                    thumbnail = thumbnails[
                        "medium"
                    ]["url"]

                elif "default" in thumbnails:

                    thumbnail = thumbnails[
                        "default"
                    ]["url"]

                candidates.append(

                    {

                        "provider": self.name,

                        "type": "video",

                        "target": editorial_focus[
                            "primary_subject"
                        ],

                        "query": query,

                        "reason": reason,

                        "title": snippet.get(
                            "title",
                            "",
                        ),

                        "description": snippet.get(
                            "description",
                            "",
                        ),

                        "channel": snippet.get(
                            "channelTitle",
                            "",
                        ),

                        "thumbnail": thumbnail,

                        "page_url": (
                            "https://www.youtube.com/watch?v="
                            f"{video_id}"
                        ),

                        "published_at": snippet.get(
                            "publishedAt",
                            "",
                        ),

                        "score": 80,

                        "status": "candidate",

                    }

                )

        print(
            f"YouTube returned "
            f"{len(candidates)} "
            "unique candidates."
        )

        return candidates