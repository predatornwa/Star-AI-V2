from media.intelligence.brief import (
    create_editorial_brief,
)
from media.intelligence.router import (
    select_media_providers,
)
from media.intelligence.collector import (
    collect_candidates,
)


article = {
    "title": (
        "Google launches FireSat to improve "
        "wildfire detection"
    ),
    "source": "TechCrunch",
    "topic": "Space Technology",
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
    "media": {
        "query": "FireSat satellite",
        "preferred_type": "image",
        "priority": "official",
    },
}

brief = create_editorial_brief(
    article,
    analysis,
)

provider_names = select_media_providers(
    brief
)

print("Editorial brief:")
print(brief)

print("\nSelected provider names:")
print(provider_names)

candidates = collect_candidates(
    article=article,
    analysis=analysis,
    brief=brief,
    provider_names=provider_names,
)

print("\nFirst three candidates:")

for candidate in candidates[:3]:
    print("-" * 80)
    print("Provider:", candidate.get("provider"))
    print("Title:", candidate.get("title"))
    print("Image URL:", candidate.get("image_url"))
    print("Score:", candidate.get("score"))