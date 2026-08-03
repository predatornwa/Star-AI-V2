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


def score_subject_match(
    candidate: dict,
    editorial_focus: dict,
) -> tuple[int, list[str]]:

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

    if primary:

        if _phrase_exists(
            primary,
            searchable,
        ):

            score += 40

            reasons.append(
                "Primary subject matched"
            )

        else:

            primary_tokens = _tokenize(
                primary
            )

            overlap = (
                primary_tokens
                &
                searchable_tokens
            )

            if len(overlap) >= max(
                2,
                len(primary_tokens),
            ):

                score += 20

                reasons.append(
                    "Partial primary subject match"
                )

    # ---------------------------------
    # Secondary entities
    # ---------------------------------

    for subject in editorial_focus.get(
        "secondary_subjects",
        [],
    ):

        if _phrase_exists(
            subject,
            searchable,
        ):

            score += 8

            reasons.append(
                f"Matched {subject}"
            )

    return (
        score,
        reasons,
    )