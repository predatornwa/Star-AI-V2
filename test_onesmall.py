from media.providers.youtube import YouTubeProvider

provider = YouTubeProvider()

analysis = {
    "article": {
        "story_type": "Space"
    },
    "entities": {
        "companies": [],
        "organizations": ["NASA"],
        "products": ["Artemis II"],
        "people": []
    },
    "media": {
        "preferred_type": "video",
        "query": "NASA Artemis"
    }
}

best = provider.search({}, analysis)[0]

print(best)