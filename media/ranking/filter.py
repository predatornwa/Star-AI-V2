from __future__ import annotations


MIN_IMAGE_WIDTH = 1200
MIN_IMAGE_HEIGHT = 675

MIN_SUBJECT_SCORE = 20


def filter_candidates(
    candidates: list[dict],
) -> list[dict]:
    """
    Remove candidates that fail minimum
    editorial requirements.

    Requirements:
    - Candidate must have a meaningful subject match.
    - Image candidates must meet minimum resolution.
    - Video candidates are not rejected based on
      thumbnail resolution.
    """

    filtered = []

    for candidate in candidates:

        # ---------------------------------
        # Subject relevance gate
        # ---------------------------------

        subject_score = candidate.get(
            "subject_score",
            0,
        )

        if subject_score < MIN_SUBJECT_SCORE:
            continue

        # ---------------------------------
        # Determine media type
        # ---------------------------------

        media_type = str(
            candidate.get(
                "media_type",
                candidate.get(
                    "type",
                    "",
                ),
            )
            or ""
        ).strip().lower()

        provider = str(
            candidate.get(
                "provider",
                "",
            )
            or ""
        ).strip().lower()

        # YouTube candidates represent videos.
        if provider == "youtube":
            media_type = "video"

        # ---------------------------------
        # Image resolution gate
        # ---------------------------------

        if media_type != "video":

            try:
                width = int(
                    candidate.get(
                        "width",
                        0,
                    )
                    or 0
                )

                height = int(
                    candidate.get(
                        "height",
                        0,
                    )
                    or 0
                )

            except (TypeError, ValueError):
                width = 0
                height = 0

            if (
                width < MIN_IMAGE_WIDTH
                or height < MIN_IMAGE_HEIGHT
            ):
                continue

        filtered.append(
            candidate
        )

    return filtered