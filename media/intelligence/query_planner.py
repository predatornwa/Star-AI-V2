from __future__ import annotations

from typing import Any


MAX_QUERIES = 12


def _clean_text(value: Any) -> str:
    return " ".join(
        str(value or "").strip().split()
    )


def _clean_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []

    cleaned = []
    seen = set()

    for item in value:
        text = _clean_text(item)

        if not text:
            continue

        key = text.casefold()

        if key in seen:
            continue

        seen.add(key)
        cleaned.append(text)

    return cleaned


def _add_query(
    plans: list[dict],
    seen: set[str],
    query: str,
    reason: str,
    priority: int,
) -> None:
    query = _clean_text(query)

    if not query:
        return

    key = query.casefold()

    if key in seen:
        return

    seen.add(key)

    plans.append(
        {
            "query": query,
            "reason": reason,
            "priority": priority,
        }
    )


def build_query_plan(
    brief: dict,
) -> list[dict]:
    """
    Build an ordered, reusable media-search plan.

    The planner does not call APIs and does not know which
    provider will execute the search. It converts an editorial
    brief into prioritized search queries.
    """

    subject = _clean_text(
        brief.get("subject")
    )

    topic = _clean_text(
        brief.get("topic")
    )

    story_type = _clean_text(
        brief.get("story_type")
    ).casefold()

    asset_type = _clean_text(
        brief.get("asset_type", "image")
    ).casefold()

    entities = brief.get("entities", {})

    companies = _clean_list(
        entities.get("companies", [])
    )

    products = _clean_list(
        entities.get("products", [])
    )

    organizations = _clean_list(
        entities.get("organizations", [])
    )

    people = _clean_list(
        entities.get("people", [])
    )

    places = _clean_list(
        entities.get("places", [])
    )

    preferred_sources = _clean_list(
        brief.get("preferred_sources", [])
    )

    plans: list[dict] = []
    seen: set[str] = set()
    priority = 1

    def add(query: str, reason: str) -> None:
        nonlocal priority

        before = len(plans)

        _add_query(
            plans=plans,
            seen=seen,
            query=query,
            reason=reason,
            priority=priority,
        )

        if len(plans) > before:
            priority += 1

    # The exact editorial subject is always the strongest query.
    if subject:
        if asset_type == "video":
            add(
                f"{subject} official video",
                "Exact subject with preferred video type",
            )
        else:
            add(
                f"{subject} official",
                "Exact subject with official-source intent",
            )

        add(
            subject,
            "Exact editorial subject",
        )

    # Product launches, devices, software, games, films, and missions.
    for product in products[:3]:
        add(
            f"{product} official",
            "Official product or named asset",
        )

        for company in companies[:2]:
            add(
                f"{company} {product}",
                "Product combined with owning company",
            )

    # Named people are especially useful for politics, sports,
    # business leadership, entertainment, and interviews.
    for person in people[:3]:
        for organization in organizations[:2]:
            add(
                f"{person} {organization}",
                "Person combined with associated organization",
            )

        for company in companies[:2]:
            add(
                f"{person} {company}",
                "Person combined with associated company",
            )

        add(
            person,
            "Primary named person",
        )

    # Company and organization combinations help when there
    # is no specific product or person.
    for company in companies[:3]:
        add(
            company,
            "Relevant company",
        )

    for organization in organizations[:3]:
        add(
            organization,
            "Relevant organization",
        )

    # Sports-specific combinations.
    if (
        "sport" in topic.casefold()
        or "sport" in story_type
        or "match" in story_type
        or "transfer" in story_type
    ):
        if len(organizations) >= 2:
            add(
                f"{organizations[0]} {organizations[1]}",
                "Sports teams, leagues, or opponents",
            )

        if people and organizations:
            add(
                f"{people[0]} {organizations[0]}",
                "Athlete and team combination",
            )

    # Entertainment-specific combinations.
    if any(
        term in story_type
        for term in (
            "movie",
            "film",
            "television",
            "tv",
            "trailer",
            "entertainment",
            "music",
            "game",
        )
    ):
        for product in products[:2]:
            add(
                f"{product} official poster",
                "Official entertainment artwork",
            )

            add(
                f"{product} official trailer",
                "Official entertainment video",
            )

    # Space and science stories benefit from mission/object terms.
    if any(
        term in topic.casefold()
        for term in (
            "space",
            "astronomy",
            "satellite",
            "science",
        )
    ):
        if subject:
            add(
                f"{subject} satellite",
                "Spacecraft or satellite-specific visual",
            )

            add(
                f"{subject} mission",
                "Mission-specific visual",
            )

    # Locations are useful fallbacks for events, disasters,
    # politics, launches, tournaments, and local stories.
    for place in places[:2]:
        if subject:
            add(
                f"{subject} {place}",
                "Subject combined with location",
            )

        add(
            place,
            "Relevant location fallback",
        )

    # Preferred sources can be combined with the subject,
    # but should not replace the subject itself.
    for source in preferred_sources[:4]:
        if (
            source.casefold()
            in {
                "wikimedia",
                "wikimedia commons",
            }
        ):
            continue

        if subject:
            add(
                f"{source} {subject}",
                "Preferred source combined with subject",
            )

    # General fallback, used only after stronger entity queries.
    if subject and topic:
        add(
            f"{subject} {topic}",
            "Subject combined with topic",
        )

    return plans[:MAX_QUERIES]
