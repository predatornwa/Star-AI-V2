import sys

from core.newsroom import Newsroom


VALID_NEWSROOMS = {
    "tech",
    "ai",
    "space",
    "sports",
    "gaming",
    "anime",
    "movies",
}


def main():

    newsroom = None

    if len(sys.argv) > 1:

        newsroom = (
            sys.argv[1]
            .strip()
            .lower()
        )

        if newsroom not in VALID_NEWSROOMS:

            print(
                f"Unknown newsroom: "
                f"{newsroom}"
            )

            print(
                "\nAvailable newsrooms:"
            )

            for name in sorted(
                VALID_NEWSROOMS
            ):
                print(
                    f"  - {name}"
                )

            return

    newsroom_engine = Newsroom(
        newsroom=newsroom
    )

    newsroom_engine.run()


if __name__ == "__main__":
    main()