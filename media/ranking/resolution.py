from __future__ import annotations


def score_resolution(
    candidate: dict,
) -> tuple[int, list[str]]:
    """
    Score an image based on its resolution
    and orientation.
    """

    score = 0

    reasons = []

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

    # -------------------------
    # Resolution
    # -------------------------

    if width >= 2500:

        score += 10

        reasons.append(
            "Very high resolution"
        )

    elif width >= 1800:

        score += 8

        reasons.append(
            "High resolution"
        )

    elif width >= 1200:

        score += 5

        reasons.append(
            "Good resolution"
        )

    elif width >= 800:

        score += 2

        reasons.append(
            "Acceptable resolution"
        )

    else:

        score -= 5

        reasons.append(
            "Low resolution"
        )

    # -------------------------
    # Orientation
    # -------------------------

    if height > width:

        score += 3

        reasons.append(
            "Portrait orientation"
        )

    return (
        score,
        reasons,
    )