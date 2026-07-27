from __future__ import annotations


def build_media_assignments(
    brief: dict,
) -> list[dict]:
    """
    Build an ordered list of media assignments.

    Each assignment tells the Media Intelligence
    Engine exactly what a provider should fetch.
    """

    assignments = []

    subject = (
        brief.get("subject", "")
        .strip()
    )

    topic = (
        brief.get("topic", "")
        .lower()
        .strip()
    )

    story_type = (
        brief.get("story_type", "")
        .lower()
        .strip()
    )

    priority = 1

    # -------------------------------------------------
    # Image assignment
    # -------------------------------------------------

    assignments.append(
        {
            "provider": "Wikimedia",
            "media_type": "image",
            "target": subject,
            "priority": priority,
        }
    )

    priority += 1

    # -------------------------------------------------
    # Video assignment
    # -------------------------------------------------

    if any(
        keyword in story_type
        for keyword in [
            "movie",
            "film",
            "trailer",
            "sports",
            "match",
            "launch",
            "announcement",
        ]
    ):

        assignments.append(
            {
                "provider": "YouTube",
                "media_type": "video",
                "target": subject,
                "priority": priority,
            }
        )

        priority += 1

    return assignments