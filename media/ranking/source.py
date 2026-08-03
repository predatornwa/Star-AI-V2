from __future__ import annotations

OFFICIAL_SOURCES = {

    "NASA": 15,

    "ESA": 15,

    "Google": 12,

    "OpenAI": 12,

    "Apple": 12,

    "Microsoft": 12,

    "Netflix": 12,

    "Disney": 12,

    "Marvel": 12,

    "Warner Bros.": 12,

    "Premier League": 12,

    "UEFA": 12,

    "Formula 1": 12,

    "Wikimedia": 5,

}


def score_source(
    candidate: dict,
) -> tuple[int, list[str]]:
    """
    Score the trustworthiness of the media source.
    """

    reasons = []

    score = 0

    provider = str(
        candidate.get(
            "provider",
            "",
        )
    )

    channel = str(
        candidate.get(
            "channel",
            "",
        )
    )

    source = channel or provider

    bonus = OFFICIAL_SOURCES.get(
        source,
        0,
    )

    if bonus:

        score += bonus

        reasons.append(
            f"Trusted source ({source})"
        )

    return (
        score,
        reasons,
    )