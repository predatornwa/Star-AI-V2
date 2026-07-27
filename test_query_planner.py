from media.intelligence.query_planner import (
    build_query_plan,
)


TEST_BRIEFS = {
    "space": {
        "subject": "FireSat",
        "topic": "Space Technology",
        "story_type": "Product Launch",
        "asset_type": "image",
        "preferred_sources": [
            "Google",
            "Muon Space",
            "Earth Fire Alliance",
            "Wikimedia Commons",
        ],
        "entities": {
            "companies": [
                "Google",
                "Muon Space",
            ],
            "products": [
                "FireSat",
            ],
            "organizations": [
                "Earth Fire Alliance",
            ],
            "people": [],
            "places": [],
        },
    },
    "sports": {
        "subject": "Kylian Mbappe",
        "topic": "Sports",
        "story_type": "Transfer News",
        "asset_type": "image",
        "preferred_sources": [
            "Real Madrid",
            "UEFA",
        ],
        "entities": {
            "companies": [],
            "products": [],
            "organizations": [
                "Real Madrid",
                "Paris Saint-Germain",
            ],
            "people": [
                "Kylian Mbappe",
            ],
            "places": [
                "Madrid",
            ],
        },
    },
    "entertainment": {
        "subject": "Avatar 4",
        "topic": "Entertainment",
        "story_type": "Movie Trailer",
        "asset_type": "video",
        "preferred_sources": [
            "20th Century Studios",
            "Disney",
        ],
        "entities": {
            "companies": [
                "Disney",
                "20th Century Studios",
            ],
            "products": [
                "Avatar 4",
            ],
            "organizations": [],
            "people": [
                "James Cameron",
            ],
            "places": [],
        },
    },
    "ai": {
        "subject": "GPT-6",
        "topic": "Artificial Intelligence",
        "story_type": "Product Launch",
        "asset_type": "image",
        "preferred_sources": [
            "OpenAI",
        ],
        "entities": {
            "companies": [
                "OpenAI",
            ],
            "products": [
                "GPT-6",
            ],
            "organizations": [],
            "people": [
                "Sam Altman",
            ],
            "places": [],
        },
    },
}


for niche, brief in TEST_BRIEFS.items():
    print("\n" + "=" * 80)
    print(niche.upper())
    print("=" * 80)

    plan = build_query_plan(brief)

    for item in plan:
        print(
            f"{item['priority']:>2}. "
            f"{item['query']} "
            f"— {item['reason']}"
        )
