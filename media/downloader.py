import os
import requests


IMAGE_DIR = "media/images"


def download_image(url, filename):

    os.makedirs(IMAGE_DIR, exist_ok=True)

    extension = ".jpg"

    if ".png" in url.lower():
        extension = ".png"

    path = os.path.join(
        IMAGE_DIR,
        filename + extension,
    )

    response = requests.get(
        url,
        timeout=30,
    )

    response.raise_for_status()

    with open(path, "wb") as file:
        file.write(response.content)

    return path