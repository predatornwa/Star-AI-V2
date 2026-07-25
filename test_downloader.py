from media.downloader import download_image

url = "https://upload.wikimedia.org/wikipedia/commons/0/0c/GoldenGateBridge-001.jpg"

path = download_image(
    url,
    "test_image",
)

print(path)