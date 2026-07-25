import json
import os
import time

from dotenv import load_dotenv
from google import genai

from ai.prompts import ARTICLE_ANALYSIS_PROMPT

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = "models/gemini-3.6-flash"

MAX_RETRIES = 5


def analyze_article(article):

    prompt = ARTICLE_ANALYSIS_PROMPT.format(
        title=article["title"],
        source=article["source"],
        published=article["published"],
        existing_topic=article["topic"],
        content=article["content"],
    )

    last_error = None

    for attempt in range(MAX_RETRIES):

        try:

            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
            )

            text = response.text.strip()

            if text.startswith("```"):

                text = (
                    text.replace("```json", "")
                    .replace("```", "")
                    .strip()
                )

            return json.loads(text)

        except Exception as e:

            last_error = e

            wait = 2 ** attempt

            print(
                f"Gemini busy. Retrying in {wait} seconds..."
            )

            time.sleep(wait)

    raise last_error