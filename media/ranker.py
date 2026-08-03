from __future__ import annotations

"""
Star AI Editorial Judge

Coordinates all ranking modules and produces
the final editorial decision.
"""

from media.ranking.subject import (
    score_subject_match,
)

from media.ranking.quality import (
    score_editorial_quality,
)

from media.ranking.resolution import (
    score_resolution,
)

from media.ranking.source import (
    score_source,
)

from media.ranking.filter import (
    filter_candidates,
)


def score_candidate(
    candidate: dict,
    editorial_focus: dict,
) -> dict:
    """
    Calculate the complete editorial score
    for one candidate.
    """

    candidate = dict(candidate)

    base_score = 0

    subject_score, subject_reasons = (
        score_subject_match(
            candidate,
            editorial_focus,
        )
    )

    quality_score, quality_reasons = (
        score_editorial_quality(
            candidate,
        )
    )

    resolution_score, resolution_reasons = (
        score_resolution(
            candidate,
        )
    )

    source_score, source_reasons = (
        score_source(
            candidate,
        )
    )

    editorial_score = (
        base_score
        + subject_score
        + quality_score
        + resolution_score
        + source_score
    )

    candidate["base_score"] = base_score

    candidate["subject_score"] = (
        subject_score
    )

    candidate["quality_score"] = (
        quality_score
    )

    candidate["resolution_score"] = (
        resolution_score
    )

    candidate["source_score"] = (
        source_score
    )

    candidate["editorial_score"] = min(
        editorial_score,
        100,
    )

    candidate["score_breakdown"] = {
        "base": base_score,
        "subject": subject_score,
        "quality": quality_score,
        "resolution": resolution_score,
        "source": source_score,
    }

    candidate["reasons"] = (
        subject_reasons
        + quality_reasons
        + resolution_reasons
        + source_reasons
    )

    return candidate


def rank_candidates(
    candidates: list[dict],
    editorial_focus: dict,
) -> list[dict]:
    """
    Rank every candidate using all
    editorial judges.
    """

    ranked = []

    for candidate in candidates:

        ranked.append(
            score_candidate(
                candidate,
                editorial_focus,
            )
        )

    ranked.sort(
        key=lambda c: c[
            "editorial_score"
        ],
        reverse=True,
    )

    filtered = filter_candidates(
        ranked
    )

    return filtered


def choose_best(
    candidates: list[dict],
    editorial_focus: dict,
):
    """
    Return the highest ranked candidate.
    """

    ranked = rank_candidates(
        candidates,
        editorial_focus,
    )

    if not ranked:
        return None

    return ranked[0]