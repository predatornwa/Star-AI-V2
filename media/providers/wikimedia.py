from __future__ import annotations

import html
import re
from typing import Any

import requests

from media.providers.base import MediaProvider
from media.query_builder import build_media_queries

WIKIMEDIA_API_URL = "https://commons.wikimedia.org/w/api.php"

REQUEST_HEADERS = {
    "User-Agent": (
        "StarAI/1.0 "
        "(Automated Newsroom)"
    )
}

ALLOWED_MIME_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
}

BLOCKED_WORDS = {
    "logo",
    "icon",
    "symbol",
    "map",
    "diagram",
    "chart",
    "flag",
    "signature",
    "coat of arms",
}


def _strip_html(value: Any) -> str:

    if not value:
        return ""

    if isinstance(value, dict):
        value = value.get("value", "")

    value = str(value)

    value = re.sub(
        r"<[^>]+>",
        "",
        value,
    )

    return html.unescape(value).strip()


def _metadata_value(metadata, key):

    return _strip_html(
        metadata.get(key, {})
    )


def _candidate_score(
    title,
    mime,
    width,
    height,
    query,
):

    score = 60

    title_lower = title.lower()

    query_words = {

        word.lower()

        for word in re.findall(
            r"[A-Za-z0-9]+",
            query,
        )

        if len(word) >= 3

    }

    title_words = set(

        re.findall(
            r"[A-Za-z0-9]+",
            title_lower,
        )

    )

    score += min(
        len(query_words & title_words) * 5,
        20,
    )

    if mime == "image/jpeg":
        score += 8

    if width >= 1200:
        score += 8

    elif width >= 800:
        score += 5

    if height >= 600:
        score += 5

    if width > height:
        score += 4

    if any(

        word in title_lower

        for word in BLOCKED_WORDS

    ):

        score -= 18

    return max(
        0,
        min(score, 100),
    )


class WikimediaProvider(MediaProvider):

    name = "Wikimedia"

    def can_handle(
        self,
        article,
        analysis,
    ):

        return (

            analysis["media"]["preferred_type"]

            == "image"

        )

    def _search_query(
        self,
        query,
    ):

        params = {

            "action": "query",

            "format": "json",

            "generator": "search",

            "gsrnamespace": 6,

            "gsrsearch": query,

            "gsrlimit": 10,

            "prop": "imageinfo|info",

            "iiprop": (
                "url|mime|size|mediatype|extmetadata"
            ),

            "iiurlwidth": 1600,

            "inprop": "url",

            "origin": "*",

        }

        response = requests.get(

            WIKIMEDIA_API_URL,

            headers=REQUEST_HEADERS,

            params=params,

            timeout=30,

        )

        response.raise_for_status()

        return response.json()

    def search(
        self,
        article,
        analysis,
    ):

        queries = build_media_queries(
            article,
            analysis,
        )

        for query in queries:

            print(
                f"Trying Wikimedia query: {query}"
            )

            try:

                payload = self._search_query(
                    query
                )

            except Exception as error:

                print(error)

                continue

            pages = payload.get(
                "query",
                {},
            ).get(
                "pages",
                {},
            )

            if not pages:
                continue

            candidates = []

            for page in pages.values():

                imageinfo = page.get(
                    "imageinfo",
                    [],
                )

                if not imageinfo:
                    continue

                info = imageinfo[0]

                if (

                    info.get("mediatype")

                    != "BITMAP"

                ):

                    continue

                if (

                    info.get("mime")

                    not in ALLOWED_MIME_TYPES

                ):

                    continue

                image_url = info.get("url")

                if not image_url:
                    continue

                width = int(
                    info.get("width") or 0
                )

                height = int(
                    info.get("height") or 0
                )

                if width < 600 or height < 400:
                    continue

                metadata = info.get(
                    "extmetadata",
                    {},
                )

                title = (

                    page.get(
                        "title",
                        "",
                    )

                    .replace(
                        "File:",
                        "",
                    )

                    .strip()

                )

                candidates.append(

                    {

                        "provider": self.name,

                        "type": "image",

                        "query": query,

                        "title": title,

                        "description": _metadata_value(
                            metadata,
                            "ImageDescription",
                        )
                        or title,

                        "image_url": image_url,

                        "thumbnail": info.get(
                            "thumburl",
                            image_url,
                        ),

                        "page_url": page.get(
                            "fullurl",
                            "",
                        ),

                        "mime_type": info.get(
                            "mime"
                        ),

                        "width": width,

                        "height": height,

                        "license": (

                            _metadata_value(
                                metadata,
                                "LicenseShortName",
                            )

                            or "Unknown"

                        ),

                        "license_url": _metadata_value(
                            metadata,
                            "LicenseUrl",
                        ),

                        "usage_terms": _metadata_value(
                            metadata,
                            "UsageTerms",
                        ),

                        "credit": (

                            _metadata_value(
                                metadata,
                                "Artist",
                            )

                            or "Wikimedia Commons"

                        ),

                        "score": _candidate_score(

                            title,

                            info.get("mime"),

                            width,

                            height,

                            query,

                        ),

                        "status": "found",

                    }

                )

            if candidates:

                candidates.sort(

                    key=lambda x: x["score"],

                    reverse=True,

                )

                print(

                    f"Found {len(candidates)} candidates."

                )

                return candidates

        print(
            "No Wikimedia image found."
        )

        return []