OFFICIAL_CHANNELS = [

    "NASA",

    "Netflix",

    "Warner Bros.",

    "Apple",

    "OpenAI",

    "Google",

    "Microsoft",

    "PlayStation",

    "Xbox",

    "Premier League",

    "UEFA",

    "Formula 1",

]


def choose_best(candidates):

    if not candidates:
        return None

    for candidate in candidates:

        channel = candidate.get(
            "channel",
            ""
        )

        if channel in OFFICIAL_CHANNELS:

            candidate["score"] += 20

    candidates.sort(
        key=lambda x: x["score"],
        reverse=True,
    )

    return candidates[0]