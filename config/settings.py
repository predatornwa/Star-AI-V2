import os

from dotenv import load_dotenv

load_dotenv()


# ======================================================
# APIs
# ======================================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")


# ======================================================
# APPLICATION
# ======================================================

MINIMUM_IMPORTANCE = 60

MAX_ARTICLES_PER_RUN = 5

AUTO_PUBLISH = False

REVIEW_MODE = True


# ======================================================
# NEWSROOMS
# ======================================================

ACTIVE_NEWSROOMS = [

    "AI",

    "Sports",

    "Entertainment",

]