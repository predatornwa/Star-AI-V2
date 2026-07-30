from __future__ import annotations

"""
Star AI Media Judge

Evaluates media candidates returned by every provider
and chooses the best editorial asset.

Version 2

This module is provider-independent.
Every provider (Wikimedia, YouTube, NASA,
ESA, Google, etc.) sends candidates here.
"""


OFFICIAL_CHANNELS = {

    "NASA",

    "ESA",

    "SpaceX",

    "Google",

    "OpenAI",

    "Apple",

    "Microsoft",

    "Netflix",

    "Warner Bros.",

    "Disney",

    "Marvel",

    "PlayStation",

    "Xbox",

    "Premier League",

    "UEFA",

    "Formula 1",

}


LOW_VALUE_WORDS = {

    "logo",

    "icon",

    "diagram",

    "chart",

    "map",

    "flag",

    "symbol",

    "screenshot",

    "thumbnail",

}


HIGH_VALUE_WORDS = {

    "official",

    "press",

    "launch",

    "mission",

    "satellite",

    "portrait",

    "photo",

}


def _contains_any(
    text: str,
    words: set[str],
) -> bool:

    text = text.casefold()

    return any(

        word.casefold() in text

        for word in words

    )


def score_candidate(
    candidate: dict,
) -> int:
    """
    Calculate the final editorial score.
    """

    score = int(
        candidate.get(
            "score",
            0,
        )
    )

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

    combined = (
        title
        + " "
        + description
    )

    channel = str(
        candidate.get(
            "channel",
            "",
        )
    )

    width = int(
        candidate.get(
            "width",
            0,
        )
    )

    height = int(
        candidate.get(
            "height",
            0,
        )
    )

    # ---------------------------------
    # Official publisher bonus
    # ---------------------------------

    if channel in OFFICIAL_CHANNELS:

        score += 20

    # ---------------------------------
    # Good editorial keywords
    # ---------------------------------

    if _contains_any(
        combined,
        HIGH_VALUE_WORDS,
    ):

        score += 10

    # ---------------------------------
    # Bad editorial keywords
    # ---------------------------------

    if _contains_any(
        combined,
        LOW_VALUE_WORDS,
    ):

        score -= 25

    # ---------------------------------
    # Resolution bonus
    # ---------------------------------

    if width >= 2000:

        score += 8

    elif width >= 1200:

        score += 5

    elif width >= 800:

        score += 2

    # ---------------------------------
    # Portrait bonus
    # ---------------------------------

    if height > width:

        score += 3

    return max(
        0,
        min(
            score,
            100,
        ),
    )


def rank_candidates(
    candidates: list[dict],
) -> list[dict]:
    """
    Score every candidate and
    return them sorted.
    """

    ranked = []

    for candidate in candidates:

        candidate = dict(candidate)

        candidate[
            "editorial_score"
        ] = score_candidate(
            candidate
        )

        ranked.append(
            candidate
        )

    ranked.sort(

        key=lambda c: c[
            "editorial_score"
        ],

        reverse=True,

    )

    return ranked


def choose_best(
    candidates: list[dict],
):
    """
    Return the highest ranked
    editorial candidate.
    """

    if not candidates:

        return None

    ranked = rank_candidates(
        candidates
    )

    return ranked[0] 