from media.intelligence.brief import (
    create_editorial_brief,
)

from media.intelligence.router import (
    build_media_assignments,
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

assignments = build_media_assignments(
    brief
)

print("\n=== Editorial Brief ===\n")
print(brief)

print("\n=== Media Assignments ===\n")

for assignment in assignments:
    print(assignment)

candidates = collect_candidates(
    article=article,
    analysis=analysis,
    brief=brief,
    assignments=assignments,
)

print("\n=== Top Candidates ===\n")

for candidate in candidates[:5]:

    print("-" * 80)
    print(
        f"Provider : {candidate.get('provider')}"
    )
    print(
        f"Target   : {candidate.get('target')}"
    )
    print(
        f"Query    : {candidate.get('query')}"
    )
    print(
        f"Score    : {candidate.get('score')}"
    )
    print(
        f"Title    : {candidate.get('title')}"
    )
    print(
        f"Reason   : {candidate.get('query_reason')}"
    )