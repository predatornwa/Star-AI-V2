from __future__ import annotations

from typing import Any


def _clean_text(value: Any) -> str:
    return " ".join(
        str(value or "").strip().split()
    )


def _clean_list(value: Any) -> list[str]:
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


def _remove_entity(
    entities: list[str],
    entity_to_remove: str,
) -> list[str]:
    remove_key = entity_to_remove.casefold()

    if not remove_key:
        return entities

    return [
        entity
        for entity in entities
        if entity.casefold() != remove_key
    ]


def build_editorial_focus(
    article: dict,
    analysis: dict,
    brief: dict,
) -> dict:
    """
    Determine which entities are editorially important.

    The publisher is normally excluded because the news
    source is not necessarily the subject of the story.
    """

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

    publisher = _clean_text(
        article.get("source", "")
    )

    brief_subject = _clean_text(
        brief.get("subject", "")
    )

    ignored_entities: list[str] = []

    # The article publisher should not influence media
    # searches unless it is genuinely the primary subject.
    publisher_is_subject = (
        publisher
        and brief_subject
        and publisher.casefold()
        == brief_subject.casefold()
    )

    if publisher and not publisher_is_subject:
        ignored_entities.append(publisher)

        companies = _remove_entity(
            companies,
            publisher,
        )

        organizations = _remove_entity(
            organizations,
            publisher,
        )

    # Prefer a named product or asset, followed by a person,
    # organization, company, and finally the brief subject.
    if products:
        primary_subject = products[0]

    elif people:
        primary_subject = people[0]

    elif organizations:
        primary_subject = organizations[0]

    elif companies:
        primary_subject = companies[0]

    else:
        primary_subject = brief_subject

    secondary_candidates = (
        companies
        + organizations
        + people
        + places
    )

    secondary_subjects: list[str] = []
    seen_secondary: set[str] = set()

    primary_key = primary_subject.casefold()

    for entity in secondary_candidates:
        entity_key = entity.casefold()

        if entity_key == primary_key:
            continue

        if entity_key in seen_secondary:
            continue

        seen_secondary.add(entity_key)
        secondary_subjects.append(entity)

    return {
        "primary_subject": primary_subject,
        "secondary_subjects": secondary_subjects,
        "publisher": publisher,
        "ignored_entities": ignored_entities,
        "entity_roles": {
            "products": products,
            "people": people,
            "organizations": organizations,
            "companies": companies,
            "places": places,
        },
    }