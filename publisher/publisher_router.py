from publisher.x_publisher import XPublisher
from publisher.instagram_publisher import InstagramPublisher
from publisher.facebook_publisher import FacebookPublisher


class PublisherRouter:

    def __init__(self):

        self.publishers = [

            XPublisher(),

            InstagramPublisher(),

            FacebookPublisher(),

        ]

    def publish(
        self,
        draft,
    ):

        results = []

        for publisher in self.publishers:

            try:

                result = publisher.publish(draft)

                results.append(result)

            except Exception as e:

                print(
                    f"{publisher.name} failed: {e}"
                )

        return results