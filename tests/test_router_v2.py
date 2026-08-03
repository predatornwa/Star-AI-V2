from media.intelligence.router import (
    build_media_assignments,
)

brief = {
    "subject": "FireSat",
    "topic": "Space Technology",
    "story_type": "Product Launch",
}

assignments = build_media_assignments(
    brief
)

for assignment in assignments:

    print(assignment)
