from __future__ import annotations


GOOD_WORDS = {

    "official",

    "press",

    "launch",

    "mission",

    "satellite",

    "portrait",

    "photo",

    "high resolution",

}


BAD_WORDS = {

    "logo",

    "icon",

    "diagram",

    "chart",

    "map",

    "flag",

    "symbol",

    "screenshot",

    "thumbnail",

    "drawing",

    "illustration",

    "render",

}


def score_editorial_quality(
    candidate: dict,
) -> tuple[int, list[str]]:
    """
    Evaluate editorial quality based on
    metadata and title.

    Returns

        score
        reasons
    """

    score = 0

    reasons = []

    searchable = (
        str(
            candidate.get(
                "title",
                "",
            )
        )
        + " "
        + str(
            candidate.get(
                "description",
                "",
            )
        )
    ).lower()

    for word in GOOD_WORDS:

        if word in searchable:

            score += 5

            reasons.append(
                f"Contains '{word}'"
            )

    for word in BAD_WORDS:

        if word in searchable:

            score -= 12

            reasons.append(
                f"Contains '{word}'"
            )

    return (
        score,
        reasons,
    )