from media.intelligence.router import (
    select_media_providers,
)

from media.intelligence.collector import (
    collect_candidates,
)

brief = {

    "topic": "Space Technology",

    "story_type": "Product Launch",

    "preferred_sources": [

        "Google",

        "Earth Fire Alliance",

    ],
}

providers = select_media_providers(
    brief
)

results = collect_candidates(
    brief,
    providers,
)

print()

for item in results:

    print(item)