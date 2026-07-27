from __future__ import annotations

from media.providers.wikimedia import WikimediaProvider


_PROVIDERS = {
    "Wikimedia": WikimediaProvider(),
}


def get_provider(
    name: str,
):
    """
    Return a provider instance by name.
    """

    return _PROVIDERS.get(name)


def get_registered_names():
    """
    Return all registered provider names.
    """

    return list(_PROVIDERS.keys())


def get_all():
    """
    Return every registered provider.
    """

    return list(_PROVIDERS.values())