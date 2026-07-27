from __future__ import annotations

from typing import Any


def collect_candidates(
    brief: dict,
    providers: list[str],
) -> list[dict]:
    """
    Collect media candidates from every provider.

    Version 2 (Foundation)

    At this stage we only simulate provider
    collection so the Media Intelligence
    pipeline can be tested independently.
    """

    candidates = []

    print("\n=== Media Collector ===\n")

    for provider in providers:

        print(
            f"Collecting candidates from: {provider}"
        )

        candidates.append(
            {
                "provider": provider,
                "status": "pending",
                "results": [],
            }
        )

    print(
        f"\nProviders contacted: {len(candidates)}"
    )

    return candidates