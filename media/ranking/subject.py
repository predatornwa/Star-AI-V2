from __future__ import annotations

import re


def _normalize(text: str) -> str:
    """
    Normalize text for phrase matching.
    """

    text = str(text).lower()

    text = re.sub(
        r"[^a-z0-9]+",
        " ",
        text,
    )

    return " ".join(
        text.split()
    )


def _tokenize(text: str) -> set[str]:
    return set(
        _normalize(text).split()
    )


def _phrase_exists(
    phrase: str,
    searchable: str,
) -> bool:
    """
    Exact normalized phrase match.
    """

    phrase = _normalize(
        phrase
    )

    searchable = _normalize(
        searchable
    )

    if not phrase:
        return False

    return phrase in searchable


def _get_context_matches(
    searchable: str,
    editorial_focus: dict,
) -> list[str]:
    """
    Return strong editorial entities that appear
    in the candidate.

    Companies, organizations, products, and people
    are useful for disambiguating ambiguous subjects.

    Places are deliberately excluded because a broad
    geographic match is not strong enough to prove
    subject identity.
    """

    entity_roles = editorial_focus.get(
        "entity_roles",
        {},
    )

    strong_context = (
        entity_roles.get(
            "products",
            [],
        )
        + entity_roles.get(
            "people",
            [],
        )
        + entity_roles.get(
            "organizations",
            [],
        )
        + entity_roles.get(
            "companies",
            [],
        )
    )

    matches = []
    seen = set()

    for subject in strong_context:

        subject = str(
            subject
        ).strip()

        if not subject:
            continue

        key = _normalize(
            subject
        )

        if not key:
            continue

        # Don't count the primary subject again.
        primary_key = _normalize(
            editorial_focus.get(
                "primary_subject",
                "",
            )
        )

        if key == primary_key:
            continue

        if key in seen:
            continue

        if _phrase_exists(
            subject,
            searchable,
        ):
            seen.add(key)
            matches.append(
                subject
            )

    return matches


def score_subject_match(
    candidate: dict,
    editorial_focus: dict,
) -> tuple[int, list[str]]:
    """
    Score how well a media candidate matches the
    editorial subject.

    Short one-word primary subjects require additional
    contextual evidence before receiving a strong
    subject score.
    """

    score = 0

    reasons = []

    title = str(
        candidate.get(
            "title",
            "",
        )
    )

    description = str(
        candidate.get(
            "description",
            "",
        )
    )

    query = str(
        candidate.get(
            "query",
            "",
        )
    )

    searchable = (
        title
        + " "
        + description
    )

    searchable_tokens = _tokenize(
        searchable
    )

    # ---------------------------------
    # Primary subject
    # ---------------------------------

    primary = str(
        editorial_focus.get(
            "primary_subject",
            "",
        )
    ).strip()

    primary_matched = False

    primary_tokens = _tokenize(
        primary
    )

    if primary:

        if _phrase_exists(
            primary,
            searchable,
        ):

            primary_matched = True

        else:

            overlap = (
                primary_tokens
                &
                searchable_tokens
            )

            if (
                len(primary_tokens) >= 2
                and
                len(overlap)
                >= len(primary_tokens)
            ):
                score += 20

                reasons.append(
                    "Partial primary subject match"
                )

    # ---------------------------------
    # Context
    # ---------------------------------

    context_matches = (
        _get_context_matches(
            searchable,
            editorial_focus,
        )
    )

    # ---------------------------------
    # Primary scoring
    # ---------------------------------

    if primary_matched:

        # A one-word subject can be ambiguous.
        #
        # Examples:
        # Rangers
        # Giants
        # Heat
        # Alien
        # Bleach
        #
        # It receives only a weak score unless another
        # editorial entity confirms the context.

        if len(primary_tokens) == 1:

            if context_matches:

                score += 40

                reasons.append(
                    "Primary subject matched "
                    "with editorial context"
                )

            else:

                score += 8

                reasons.append(
                    "Ambiguous primary subject "
                    "matched without context"
                )

        else:

            score += 40

            reasons.append(
                "Primary subject matched"
            )

    # ---------------------------------
    # Secondary entities
    # ---------------------------------

    for subject in context_matches:

        score += 8

        reasons.append(
            f"Matched {subject}"
        )

    # ---------------------------------
    # Search-query context
    # ---------------------------------
    #
    # Query matching is deliberately weak.
    # A provider returning a result for a query does
    # not prove that the result itself depicts the
    # requested subject.

    if (
        primary
        and
        _phrase_exists(
            primary,
            query,
        )
    ):
        score += 2

        reasons.append(
            "Returned from subject-focused search"
        )

    return (
        score,
        reasons,
    )