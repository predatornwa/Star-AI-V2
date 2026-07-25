from media.providers.youtube import YouTubeProvider
from media.providers.wikimedia import WikimediaProvider

from media.ranker import choose_best


class MediaRouter:

    def __init__(self):

        self.providers = [

            YouTubeProvider(),

            WikimediaProvider(),

        ]

    def search(
        self,
        article,
        analysis,
    ):

        candidates = []

        for provider in self.providers:

            if provider.can_handle(
                article,
                analysis,
            ):

                print(
                    f"Searching {provider.name}..."
                )

                try:

                    results = provider.search(
                        article,
                        analysis,
                    )

                    if results:

                        candidates.extend(results)

                except Exception as e:

                    print(
                        f"{provider.name} failed: {e}"
                    )

        best = choose_best(candidates)

        if best:

            print(
                f"\nBest media selected:"
            )

            print(
                f"{best['provider']} | {best['title']}"
            )

        else:

            print(
                "\nNo media found."
            )

        return best