from __future__ import annotations

from media.intelligence.brief import (
    create_editorial_brief,
)

from media.intelligence.editorial_focus import (
    build_editorial_focus,
)

from media.intelligence.router import (
    build_media_assignments,
)

from media.intelligence.collector import (
    collect_candidates,
)

from media.ranker import (
    rank_candidates,
)


def run_media_pipeline(
    article: dict,
    analysis: dict,
) -> dict | None:
    """
    Execute the complete Version 2
    Media Intelligence pipeline.
    """

    print("\n" + "=" * 70)
    print("STAR AI MEDIA INTELLIGENCE V2")
    print("=" * 70)

    # ---------------------------------
    # Editorial Brief
    # ---------------------------------

    brief = create_editorial_brief(
        article,
        analysis,
    )

    print("\n✓ Editorial Brief created")

    # ---------------------------------
    # Editorial Focus
    # ---------------------------------

    editorial_focus = build_editorial_focus(
        article=article,
        analysis=analysis,
        brief=brief,
    )

    print("✓ Editorial Focus created")

    # ---------------------------------
    # Provider Assignments
    # ---------------------------------

    assignments = build_media_assignments(
    brief
)

    print(
        f"✓ {len(assignments)} media assignments"
    )

    # ---------------------------------
    # Candidate Collection
    # ---------------------------------

    candidates = collect_candidates(
        article=article,
        analysis=analysis,
        brief=brief,
        assignments=assignments,
    )

    if not candidates:

        print(
            "\nNo candidates collected."
        )

        return None

    # ---------------------------------
    # Editorial Judge
    # ---------------------------------

    ranked = rank_candidates(
        candidates,
        editorial_focus,
    )

    if not ranked:

        return None

    best = ranked[0]

    print("\n" + "=" * 70)
    print("EDITORIAL DECISION")
    print("=" * 70)

    print(
        f"Title : {best.get('title')}"
    )

    print(
        f"Provider : {best.get('provider')}"
    )

    print(
        f"Editorial Score : "
        f"{best.get('editorial_score')}"
    )

    print("\nReasons:")

    for reason in best.get(
        "reasons",
        [],
    ):
        print(
            f" • {reason}"
        )

    return best