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


def _get_media_type(
    candidate: dict,
) -> str:
    """
    Normalize the media type used by different
    providers.
    """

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

    if provider == "youtube":
        return "video"

    return media_type


def _print_decision(
    label: str,
    candidate: dict,
) -> None:
    """
    Print one editorial media decision.
    """

    print("\n" + "-" * 70)

    print(label)

    print("-" * 70)

    print(
        f"Title : "
        f"{candidate.get('title')}"
    )

    print(
        f"Provider : "
        f"{candidate.get('provider')}"
    )

    print(
        f"Editorial Score : "
        f"{candidate.get('editorial_score')}"
    )

    print("\nReasons:")

    for reason in candidate.get(
        "reasons",
        [],
    ):
        print(
            f" • {reason}"
        )


def run_media_pipeline(
    article: dict,
    analysis: dict,
) -> dict | None:
    """
    Execute the complete Version 2
    Media Intelligence pipeline.

    Images and videos are ranked separately.

    The best acceptable image is returned as the
    primary publishing asset because the current
    Instagram/Facebook publishing workflow requires
    an image.

    The best video is preserved as optional secondary
    media for future video publishing.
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

    print(
        "\n✓ Editorial Brief created"
    )

    # ---------------------------------
    # Editorial Focus
    # ---------------------------------

    editorial_focus = build_editorial_focus(
        article=article,
        analysis=analysis,
        brief=brief,
    )

    print(
        "✓ Editorial Focus created"
    )

    # ---------------------------------
    # Provider Assignments
    # ---------------------------------

    assignments = build_media_assignments(
        brief
    )

    print(
        f"✓ {len(assignments)} "
        "media assignments"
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
    # Separate images and videos
    # ---------------------------------

    image_candidates = []

    video_candidates = []

    for candidate in candidates:

        media_type = _get_media_type(
            candidate
        )

        if media_type == "video":

            video_candidates.append(
                candidate
            )

        else:

            image_candidates.append(
                candidate
            )

    print(
        "\nCandidate Types"
    )

    print(
        "-" * 70
    )

    print(
        f"Images : "
        f"{len(image_candidates)}"
    )

    print(
        f"Videos : "
        f"{len(video_candidates)}"
    )

    # ---------------------------------
    # Rank images
    # ---------------------------------

    ranked_images = []

    if image_candidates:

        ranked_images = rank_candidates(
            image_candidates,
            editorial_focus,
        )

    # ---------------------------------
    # Rank videos
    # ---------------------------------

    ranked_videos = []

    if video_candidates:

        ranked_videos = rank_candidates(
            video_candidates,
            editorial_focus,
        )

    best_image = (
        ranked_images[0]
        if ranked_images
        else None
    )

    best_video = (
        ranked_videos[0]
        if ranked_videos
        else None
    )

    # ---------------------------------
    # Editorial Decisions
    # ---------------------------------

    print("\n" + "=" * 70)

    print(
        "EDITORIAL MEDIA DECISIONS"
    )

    print(
        "=" * 70
    )

    if best_image:

        _print_decision(
            "BEST IMAGE",
            best_image,
        )

    else:

        print(
            "\nNo acceptable image found."
        )

    if best_video:

        _print_decision(
            "BEST VIDEO",
            best_video,
        )

    else:

        print(
            "\nNo acceptable video found."
        )

    # ---------------------------------
    # Publishing Asset
    # ---------------------------------

    if not best_image:

        print(
            "\nNo publishable image found."
        )

        return None

    # Keep video information available without
    # allowing a YouTube thumbnail to replace the
    # primary Instagram/Facebook image.

    if best_video:

        best_image = dict(
            best_image
        )

        best_image[
            "secondary_video"
        ] = {
            "provider": best_video.get(
                "provider"
            ),
            "title": best_video.get(
                "title"
            ),
            "page_url": best_video.get(
                "page_url"
            ),
            "thumbnail": best_video.get(
                "thumbnail"
            ),
            "editorial_score": (
                best_video.get(
                    "editorial_score"
                )
            ),
        }

    print(
        "\nPrimary publishing asset: "
        f"{best_image.get('provider')} IMAGE"
    )

    return best_image