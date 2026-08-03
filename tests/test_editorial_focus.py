from media.intelligence.brief import (
    create_editorial_brief,
)

from media.intelligence.editorial_focus import (
    build_editorial_focus,
)

article = {
    "title": (
        "Google launches FireSat to improve wildfire detection"
    ),
    "source": "TechCrunch",
}

analysis = {
    "article": {
        "topic": "Space Technology",
        "story_type": "Product Launch",
    },
    "entities": {
        "companies": [
            "TechCrunch",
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
}

brief = create_editorial_brief(
    article,
    analysis,
)

focus = build_editorial_focus(
    article,
    analysis,
    brief,
)

print("\n=== Editorial Focus ===\n")

for key, value in focus.items():

    print(f"{key}: {value}")