from abc import ABC, abstractmethod


class MediaProvider(ABC):

    name = "Provider"

    @abstractmethod
    def can_handle(
        self,
        article,
        analysis,
    ):
        pass

    @abstractmethod
    def search(
        self,
        article,
        analysis,
    ):
        """
        Returns a list of candidates.

        [
            {
                "provider": "...",
                "title": "...",
                "image_url": "...",
                "page_url": "...",
                "score": 90
            }
        ]
        """
        pass