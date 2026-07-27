from abc import ABC, abstractmethod


class MediaProvider(ABC):
    """
    Base class for every media provider.

    Every provider must implement the same
    interface so the Media Intelligence
    Engine can communicate with it.
    """

    name = "Provider"

    @abstractmethod
    def can_handle(
        self,
        article,
        analysis,
    ):
        """
        Return True if this provider
        can handle the current story.
        """
        pass

    @abstractmethod
    def search(
        self,
        assignment,
        article,
        analysis,
    ):
        """
        Execute a media assignment and
        return a list of candidates.

        Example assignment:

        {
            "provider": "Wikimedia",
            "media_type": "image",
            "target": "FireSat",
            "priority": 1,
        }

        Returns:

        [
            {
                "provider": "...",
                "title": "...",
                "image_url": "...",
                "page_url": "...",
                "score": 90,
            }
        ]
        """
        pass