from publisher.base import Publisher


class FacebookPublisher(Publisher):

    name = "Facebook"

    def publish(self, draft):

        print("\nPublishing to Facebook...")

        return {

            "platform": "Facebook",

            "status": "success",

        }