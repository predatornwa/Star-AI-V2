from media.query_builder import build_media_query

analysis = {

    "article": {
        "story_type": "Technology"
    },

    "entities": {

        "companies": [
            "Netflix"
        ],

        "products": [
            "AI Studio"
        ],

        "organizations": [],

        "people": [
            "Ben Affleck"
        ]

    },

    "media": {

        "query": "Netflix Ben Affleck AI"

    }

}

query = build_media_query({}, analysis)

print(query)