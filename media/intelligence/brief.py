from __future__ import annotations

from typing import Any


DEFAULT_AVOID_TERMS = [
    "unrelated objects",
    "generic stock photos",
    "maps",
    "charts",
    "diagrams",
    "screenshots",
    "low-resolution images",
]


def _clean_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []

    cleaned = []
    seen = set()

    for item in value:
        text = str(item).strip()

        if not text:
            continue

        key = text.casefold()

        if key in seen:
            continue

        seen.add(key)
        cleaned.append(text)

    return cleaned


def _remove_source(
    values: list[str],
    article_source: str,
) -> list[str]:
    source_key = article_source.strip().casefold()

    if not source_key:
        return values

    return [
        value
        for value in values
        if value.casefold() != source_key
    ]


def _select_subject(
    article: dict,
    companies: list[str],
    products: list[str],
    organizations: list[str],
    people: list[str],
) -> str:
    """
    Select the editorial subject.

    Preference order:

    1. Entity mentioned in the article title.
    2. Product
    3. Company
    4. Organization
    5. Person
    6. Article title
    """

    title = str(
        article.get(
            "title",
            "",
        )
    ).casefold()

    candidates = (
        products
        + companies
        + organizations
        + people
    )

    # Prefer entities that actually
    # appear in the headline.

    for entity in candidates:

        if entity.casefold() in title:

            return entity

    # Fallback order.

    if products:
        return products[0]

    if companies:
        return companies[0]

    if organizations:
        return organizations[0]

    if people:
        return people[0]

    return str(
        article.get(
            "title",
            "",
        )
    ).strip()


def _preferred_sources(
    companies: list[str],
    organizations: list[str],
) -> list[str]:
    sources = []

    sources.extend(companies[:3])
    sources.extend(organizations[:3])
    sources.append("Wikimedia Commons")

    return _clean_list(sources)


def create_editorial_brief(
    article: dict,
    analysis: dict,
) -> dict:
    """
    Describe the ideal visual asset for a news article.

    This function does not search for, rank, download,
    or publish media. It only creates the editorial
    instructions that later media components will use.
    """

    article_data = analysis.get("article", {})
    entities = analysis.get("entities", {})
    media = analysis.get("media", {})

    source = str(article.get("source", "")).strip()

    companies = _remove_source(
        _clean_list(entities.get("companies", [])),
        source,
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

    subject = _select_subject(
        article=article,
        companies=companies,
        products=products,
        organizations=organizations,
        people=people,
    )

    story_type = str(
        article_data.get("story_type", "")
    ).strip()

    topic = str(
        article_data.get("topic", "")
    ).strip()

    asset_type = str(
        media.get("preferred_type", "image")
    ).strip().lower()

    if asset_type not in {"image", "video"}:
        asset_type = "image"

    visual_target = (
        f"An accurate, editorially relevant {asset_type} "
        f"showing {subject}"
    )

    if places:
        visual_target += f" in or associated with {places[0]}"

    return {
        "subject": subject,
        "topic": topic,
        "story_type": story_type,
        "visual_target": visual_target,
        "preferred_sources": _preferred_sources(
            companies=companies,
            organizations=organizations,
        ),
        "avoid": list(DEFAULT_AVOID_TERMS),
        "asset_type": asset_type,
        "orientation": "portrait",
        "entities": {
            "companies": companies,
            "products": products,
            "organizations": organizations,
            "people": people,
            "places": places,
        },
    }