from __future__ import annotations

from media.providers.registry import get_provider


def collect_candidates(
    article: dict,
    analysis: dict,
    brief: dict,
    assignments: list[dict],
) -> list[dict]:
    """
    Collect real media candidates from registered providers.

    Each assignment tells a provider exactly
    what media it should retrieve.
    """

    candidates: list[dict] = []

    providers_contacted = 0
    providers_skipped = 0
    providers_failed = 0

    print("\n=== Media Intelligence Collector ===\n")

    for assignment in assignments:

        provider_name = assignment.get(
            "provider",
            "",
        )

        provider = get_provider(
            provider_name
        )

        if provider is None:

            print(
                f"Skipping {provider_name}: "
                "provider is not registered."
            )

            providers_skipped += 1
            continue

        try:

            if not provider.can_handle(
                article,
                analysis,
            ):

                print(
                    f"Skipping {provider_name}: "
                    "provider cannot handle this story."
                )

                providers_skipped += 1
                continue

            print(
                f"Collecting candidates from: "
                f"{provider_name}"
            )

            print(
                f"Target: "
                f"{assignment.get('target')}"
            )

            print(
                f"Media Type: "
                f"{assignment.get('media_type')}"
            )

            providers_contacted += 1

            results = provider.search(
                assignment,
                article,
                analysis,
            )

            if not isinstance(
                results,
                list,
            ):

                print(
                    f"{provider_name} returned "
                    "an invalid result."
                )

                providers_failed += 1
                continue

            valid_results = [
                result
                for result in results
                if isinstance(result, dict)
            ]

            candidates.extend(
                valid_results
            )

            print(
                f"{provider_name} returned "
                f"{len(valid_results)} candidates."
            )

        except Exception as error:

            providers_failed += 1

            print(
                f"{provider_name} failed: "
                f"{error}"
            )

    print("\nCollector Summary")
    print("-" * 40)
    print(
        f"Providers contacted: "
        f"{providers_contacted}"
    )
    print(
        f"Providers skipped: "
        f"{providers_skipped}"
    )
    print(
        f"Providers failed: "
        f"{providers_failed}"
    )
    print(
        f"Total candidates: "
        f"{len(candidates)}"
    )

    return candidates