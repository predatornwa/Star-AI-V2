from __future__ import annotations

from typing import List


def select_media_providers(
    brief: dict,
) -> List[str]:
    """
    Decide which media providers should be
    used for this story.

    This function DOES NOT search.

    It only returns provider names in the
    order they should be queried.
    """

    providers = []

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

    preferred = brief.get(
        "preferred_sources",
        [],
    )

    # Always try official sources first
    providers.extend(preferred)

    # Topic routing
    if "space" in topic:

        providers.append("NASA")

        providers.append("ESA")

    elif "technology" in topic:

        providers.append("Google")

        providers.append("Apple")

        providers.append("Microsoft")

        providers.append("OpenAI")

    elif "sports" in topic:

        providers.append("Official Sports")

    elif "movie" in story_type:

        providers.append("Official Studio")

    # Always keep Wikimedia
    # as the final fallback.
    providers.append("Wikimedia")

    # Remove duplicates while
    # preserving order.
    seen = set()

    ordered = []

    for provider in providers:

        key = provider.lower()

        if key in seen:
            continue

        seen.add(key)

        ordered.append(provider)

    return ordered