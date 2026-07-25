import os

from dotenv import load_dotenv
from googleapiclient.discovery import build

from media.providers.base import MediaProvider
from media.query_builder import build_media_query

load_dotenv()


class YouTubeProvider(MediaProvider):

    name = "YouTube"

    def __init__(self):

        self.youtube = build(
            "youtube",
            "v3",
            developerKey=os.getenv("YOUTUBE_API_KEY"),
        )

    def can_handle(
        self,
        article,
        analysis,
    ):

        media = analysis["media"]

        return media["preferred_type"] == "video"

    def search(
        self,
        article,
        analysis,
    ):

        query = build_media_query(
            article,
            analysis,
        )

        print(f"YouTube query: {query}")

        request = self.youtube.search().list(
            part="snippet",
            q=query,
            type="video",
            maxResults=5,
        )

        response = request.execute()

        candidates = []

        for item in response["items"]:

            snippet = item["snippet"]

            candidates.append({

                "provider": self.name,

                "type": "video",

                "title": snippet["title"],

                "channel": snippet["channelTitle"],

                "thumbnail": snippet["thumbnails"]["high"]["url"],

                "url": (
                    "https://www.youtube.com/watch?v="
                    + item["id"]["videoId"]
                ),

                "score": 80,

                "status": "candidate",

            })

        return candidates