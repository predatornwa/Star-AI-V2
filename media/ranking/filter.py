from __future__ import annotations


def filter_candidates(
    candidates: list[dict],
) -> list[dict]:
    """
    Remove candidates that are not
    editorially relevant enough.
    """

    filtered = []

    for candidate in candidates:

        subject_score = candidate.get(
            "subject_score",
            0,
        )

        if subject_score <= 0:

            continue

        filtered.append(
            candidate
        )

    return filtered