import os

import tweepy
from dotenv import load_dotenv

from publisher.base import Publisher

load_dotenv()


class XPublisher(Publisher):
    name = "X"

    def __init__(self):
        self.client = tweepy.Client(
            consumer_key=os.getenv("X_API_KEY"),
            consumer_secret=os.getenv("X_API_SECRET"),
            access_token=os.getenv("X_ACCESS_TOKEN"),
            access_token_secret=os.getenv("X_ACCESS_TOKEN_SECRET"),
        )

    def publish(self, draft):
        try:
            text = str(draft["social"]["x"]).strip()

            if not text:
                raise ValueError("The X post text is empty.")

            if len(text) > 280:
                text = text[:277].rstrip() + "..."

            response = self.client.create_tweet(text=text)

            tweet_id = response.data["id"]

            print(f"Tweet published successfully: {tweet_id}")

            return {
                "platform": "X",
                "status": "success",
                "id": str(tweet_id),
            }

        except Exception as error:
            print(f"X publishing failed: {error}")

            return {
                "platform": "X",
                "status": "failed",
                "error": str(error),
            }