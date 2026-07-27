from __future__ import annotations

from typing import Any


MAX_QUERIES = 12

COMMON_MEDIA_PROVIDERS = {
    "wikimedia",
    "wikimedia commons",
    "youtube",
}


def _clean_text(value: Any) -> str:
    """
    Convert a value into clean, single-spaced text.
    """

    return " ".join(
        str(value or "").strip().split()
    )


def _clean_list(value: Any) -> list[str]:
    """
    Return a clean, ordered, duplicate-free list.
    """

    if not isinstance(value, list):
        return []

    cleaned: list[str] = []
    seen: set[str] = set()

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


def _remove_ignored_entities(
    values: list[str],
    ignored_entities: list[str],
) -> list[str]:
    """
    Remove publishers or other entities that Editorial
    Focus has marked as irrelevant to media search.
    """

    ignored_keys = {
        item.casefold()
        for item in ignored_entities
        if item
    }

    return [
        value
        for value in values
        if value.casefold() not in ignored_keys
    ]


def _add_query(
    plans: list[dict],
    seen: set[str],
    query: str,
    reason: str,
    confidence: int,
) -> bool:
    """
    Add a query if it is non-empty and has not already
    been added.

    Returns True when a query was added.
    """

    cleaned_query = _clean_text(query)

    if not cleaned_query:
        return False

    key = cleaned_query.casefold()

    if key in seen:
        return False

    seen.add(key)

    plans.append(
        {
            "query": cleaned_query,
            "reason": reason,
            "priority": len(plans) + 1,
            "confidence": max(
                0,
                min(int(confidence), 100),
            ),
        }
    )

    return True


def _extract_focus_data(
    brief: dict,
    editorial_focus: dict | None,
) -> dict:
    """
    Produce normalized editorial-focus information.

    When Editorial Focus is supplied, it is the primary
    source of truth. Raw brief entities are retained as a
    backwards-compatible fallback.
    """

    raw_entities = brief.get(
        "entities",
        {},
    )

    focus = (
        editorial_focus
        if isinstance(editorial_focus, dict)
        else {}
    )

    entity_roles = focus.get(
        "entity_roles",
        {},
    )

    if not isinstance(entity_roles, dict):
        entity_roles = {}

    ignored_entities = _clean_list(
        focus.get(
            "ignored_entities",
            brief.get("ignored_entities", []),
        )
    )

    primary_subject = _clean_text(
        focus.get(
            "primary_subject",
            brief.get("subject", ""),
        )
    )

    secondary_subjects = _clean_list(
        focus.get(
            "secondary_subjects",
            [],
        )
    )

    companies = _clean_list(
        entity_roles.get(
            "companies",
            raw_entities.get("companies", []),
        )
    )

    products = _clean_list(
        entity_roles.get(
            "products",
            raw_entities.get("products", []),
        )
    )

    organizations = _clean_list(
        entity_roles.get(
            "organizations",
            raw_entities.get(
                "organizations",
                [],
            ),
        )
    )

    people = _clean_list(
        entity_roles.get(
            "people",
            raw_entities.get("people", []),
        )
    )

    places = _clean_list(
        entity_roles.get(
            "places",
            raw_entities.get("places", []),
        )
    )

    companies = _remove_ignored_entities(
        companies,
        ignored_entities,
    )

    products = _remove_ignored_entities(
        products,
        ignored_entities,
    )

    organizations = _remove_ignored_entities(
        organizations,
        ignored_entities,
    )

    people = _remove_ignored_entities(
        people,
        ignored_entities,
    )

    places = _remove_ignored_entities(
        places,
        ignored_entities,
    )

    secondary_subjects = _remove_ignored_entities(
        secondary_subjects,
        ignored_entities,
    )

    if not secondary_subjects:
        secondary_subjects = _clean_list(
            companies
            + organizations
            + people
            + places
        )

    primary_key = primary_subject.casefold()

    secondary_subjects = [
        item
        for item in secondary_subjects
        if item.casefold() != primary_key
    ]

    return {
        "primary_subject": primary_subject,
        "secondary_subjects": secondary_subjects,
        "ignored_entities": ignored_entities,
        "companies": companies,
        "products": products,
        "organizations": organizations,
        "people": people,
        "places": places,
    }


def build_query_plan(
    brief: dict,
    editorial_focus: dict | None = None,
) -> list[dict]:
    """
    Build an ordered, cross-niche media-search plan.

    The planner performs no API requests. It converts the
    editorial brief and optional Editorial Focus result into
    prioritized search queries for any media provider.

    It supports stories involving:

    - Artificial intelligence and technology
    - Sports
    - Movies, television, music, and games
    - Space and science
    - Politics
    - Health
    - Business
    - Future Star AI newsrooms
    """

    focus_data = _extract_focus_data(
        brief=brief,
        editorial_focus=editorial_focus,
    )

    subject = focus_data[
        "primary_subject"
    ]

    secondary_subjects = focus_data[
        "secondary_subjects"
    ]

    companies = focus_data["companies"]
    products = focus_data["products"]
    organizations = focus_data[
        "organizations"
    ]
    people = focus_data["people"]
    places = focus_data["places"]

    topic = _clean_text(
        brief.get("topic", "")
    )

    topic_lower = topic.casefold()

    story_type = _clean_text(
        brief.get("story_type", "")
    )

    story_type_lower = story_type.casefold()

    asset_type = _clean_text(
        brief.get(
            "asset_type",
            "image",
        )
    ).casefold()

    preferred_sources = _clean_list(
        brief.get(
            "preferred_sources",
            [],
        )
    )

    ignored_keys = {
        item.casefold()
        for item in focus_data[
            "ignored_entities"
        ]
    }

    preferred_sources = [
        source
        for source in preferred_sources
        if source.casefold() not in ignored_keys
        and source.casefold()
        not in COMMON_MEDIA_PROVIDERS
    ]

    plans: list[dict] = []
    seen: set[str] = set()

    def add(
        query: str,
        reason: str,
        confidence: int,
    ) -> None:
        if len(plans) >= MAX_QUERIES:
            return

        _add_query(
            plans=plans,
            seen=seen,
            query=query,
            reason=reason,
            confidence=confidence,
        )

    # -------------------------------------------------
    # Primary subject
    # -------------------------------------------------

    if subject:
        if asset_type == "video":
            add(
                f"{subject} official video",
                (
                    "Primary subject combined with "
                    "official video intent"
                ),
                100,
            )

        else:
            add(
                f"{subject} official",
                (
                    "Primary subject combined with "
                    "official-source intent"
                ),
                100,
            )

        add(
            subject,
            "Exact primary editorial subject",
            98,
        )

    # -------------------------------------------------
    # Subject with supporting entities
    # -------------------------------------------------

    for secondary in secondary_subjects[:5]:
        if not subject:
            break

        add(
            f"{secondary} {subject}",
            (
                "Primary subject combined with a "
                "relevant secondary entity"
            ),
            92,
        )

    # -------------------------------------------------
    # Product and owner combinations
    # -------------------------------------------------

    for product in products[:2]:
        if product.casefold() != subject.casefold():
            add(
                f"{product} official",
                "Official named product or asset",
                94,
            )

        for company in companies[:2]:
            add(
                f"{company} {product}",
                (
                    "Named product combined with "
                    "an associated company"
                ),
                92,
            )

        for organization in organizations[:2]:
            add(
                f"{organization} {product}",
                (
                    "Named product combined with "
                    "an associated organization"
                ),
                90,
            )

    # -------------------------------------------------
    # People
    # -------------------------------------------------

    for person in people[:3]:
        if person.casefold() != subject.casefold():
            add(
                person,
                "Relevant named person",
                86,
            )

        for organization in organizations[:2]:
            add(
                f"{person} {organization}",
                (
                    "Named person combined with an "
                    "associated organization"
                ),
                90,
            )

        for company in companies[:2]:
            add(
                f"{person} {company}",
                (
                    "Named person combined with an "
                    "associated company"
                ),
                90,
            )

    # -------------------------------------------------
    # Sports
    # -------------------------------------------------

    is_sports_story = (
        "sport" in topic_lower
        or "sport" in story_type_lower
        or "match" in story_type_lower
        or "transfer" in story_type_lower
        or "tournament" in story_type_lower
        or "race" in story_type_lower
        or "championship" in story_type_lower
    )

    if is_sports_story:
        if len(organizations) >= 2:
            add(
                (
                    f"{organizations[0]} vs "
                    f"{organizations[1]}"
                ),
                (
                    "Sports opponents or competing "
                    "organizations"
                ),
                95,
            )

        if people and organizations:
            add(
                f"{people[0]} {organizations[0]}",
                "Athlete combined with team or league",
                94,
            )

        if subject:
            add(
                f"{subject} match",
                "Primary sports subject in match context",
                88,
            )

            add(
                f"{subject} official photo",
                "Official sports photograph",
                90,
            )

    # -------------------------------------------------
    # Entertainment
    # -------------------------------------------------

    is_entertainment_story = any(
        term in topic_lower
        or term in story_type_lower
        for term in (
            "movie",
            "film",
            "television",
            "tv",
            "trailer",
            "entertainment",
            "music",
            "album",
            "series",
            "game",
            "gaming",
            "anime",
        )
    )

    if is_entertainment_story and subject:
        if asset_type == "video":
            add(
                f"{subject} official trailer",
                "Official entertainment trailer",
                98,
            )

            add(
                f"{subject} official clip",
                "Official entertainment video clip",
                92,
            )

        else:
            add(
                f"{subject} official poster",
                "Official entertainment artwork",
                96,
            )

            add(
                f"{subject} press photo",
                "Entertainment press photograph",
                90,
            )

    # -------------------------------------------------
    # Space and science
    # -------------------------------------------------

    is_space_story = any(
        term in topic_lower
        or term in story_type_lower
        for term in (
            "space",
            "astronomy",
            "satellite",
            "spacecraft",
            "rocket",
            "mission",
            "launch",
            "planet",
            "moon",
        )
    )

    if is_space_story and subject:
        add(
            f"{subject} satellite",
            "Satellite or spacecraft-specific visual",
            96,
        )

        add(
            f"{subject} mission",
            "Space mission-specific visual",
            92,
        )

        add(
            f"{subject} launch",
            "Launch-related visual",
            90,
        )

    # -------------------------------------------------
    # AI and technology
    # -------------------------------------------------

    is_technology_story = any(
        term in topic_lower
        or term in story_type_lower
        for term in (
            "artificial intelligence",
            "machine learning",
            "technology",
            "software",
            "hardware",
            "robot",
            "startup",
            "app",
            "product launch",
        )
    )

    if is_technology_story and subject:
        add(
            f"{subject} product",
            "Technology product visual",
            88,
        )

        add(
            f"{subject} press image",
            "Official technology press image",
            90,
        )

    # -------------------------------------------------
    # Places and events
    # -------------------------------------------------

    for place in places[:2]:
        if subject:
            add(
                f"{subject} {place}",
                (
                    "Primary subject combined with "
                    "a relevant location"
                ),
                85,
            )

        elif not plans:
            add(
                place,
                "Relevant location fallback",
                65,
            )

    # -------------------------------------------------
    # Preferred official sources
    # -------------------------------------------------

    for source in preferred_sources[:4]:
        if subject:
            add(
                f"{source} {subject}",
                (
                    "Preferred official source combined "
                    "with the primary subject"
                ),
                91,
            )

    # -------------------------------------------------
    # Topic fallback
    # -------------------------------------------------

    if subject and topic:
        add(
            f"{subject} {topic}",
            (
                "Primary subject combined with the "
                "general story topic"
            ),
            75,
        )

    # Avoid weak standalone company/publisher searches
    # whenever a clear primary subject exists.
    if not subject:
        for company in companies[:2]:
            add(
                company,
                "Company fallback when no primary subject exists",
                60,
            )

        for organization in organizations[:2]:
            add(
                organization,
                (
                    "Organization fallback when no primary "
                    "subject exists"
                ),
                60,
            )

    return plans[:MAX_QUERIES]