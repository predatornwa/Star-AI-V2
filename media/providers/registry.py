from __future__ import annotations

from media.providers.wikimedia import (
    WikimediaProvider,
)

from media.providers.youtube import (
    YouTubeProvider,
)


_PROVIDERS = {
    "Wikimedia": WikimediaProvider(),
    "YouTube": YouTubeProvider(),
}


def get_provider(
    provider_name: str,
):
    """
    Return a registered provider.
    """

    return _PROVIDERS.get(
        provider_name
    )


def all_providers():
    """
    Return every registered provider.
    """

    return list(
        _PROVIDERS.values()
    )
