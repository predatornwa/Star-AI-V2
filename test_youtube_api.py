import os

from dotenv import load_dotenv
from googleapiclient.discovery import build

load_dotenv()

youtube = build(
    "youtube",
    "v3",
    developerKey=os.getenv("YOUTUBE_API_KEY"),
)

request = youtube.search().list(
    part="snippet",
    q="NASA Artemis",
    maxResults=3,
    type="video",
)

response = request.execute()

for item in response["items"]:
    print(item["snippet"]["title"])
    print(item["snippet"]["channelTitle"])
    print(
        "https://www.youtube.com/watch?v="
        + item["id"]["videoId"]
    )
    print("-" * 50)