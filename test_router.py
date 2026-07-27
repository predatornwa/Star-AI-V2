from media.intelligence.router import (
    select_media_providers,
)

brief = {
    "topic": "Space Technology",
    "story_type": "Product Launch",
    "preferred_sources": [
        "Google",
        "Earth Fire Alliance",
    ],
}

print(select_media_providers(brief))
