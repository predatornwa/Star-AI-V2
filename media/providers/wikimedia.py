from __future__ import annotations

import html
import re
from typing import Any

import requests

from media.intelligence.query_planner import build_query_plan
from media.providers.base import MediaProvider
from media.ranker import rank_candidates
from media.intelligence.editorial_focus import (
    build_editorial_focus,
)


WIKIMEDIA_API_URL = "https://commons.wikimedia.org/w/api.php"

REQUEST_HEADERS = {
    "User-Agent": (
        "StarAI/2.0 "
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
    "autograph",
    "coat of arms",
}


def _strip_html(value: Any) -> str:
    """
    Remove HTML tags and decode HTML entities
    from Wikimedia metadata values.
    """

    if not value:
        return ""

    if isinstance(value, dict):
        value = value.get("value", "")

    text = str(value)

    text = re.sub(
        r"<[^>]+>",
        "",
        text,
    )

    return html.unescape(text).strip()


def _metadata_value(
    metadata: dict,
    key: str,
) -> str:
    return _strip_html(
        metadata.get(key, {})
    )


def _candidate_score(
    title: str,
    description: str,
    mime_type: str,
    width: int,
    height: int,
    query: str,
    target: str,
) -> int:
    """
    Calculate a basic relevance and quality score
    for a Wikimedia image candidate.
    """

    score = 50

    title_lower = title.casefold()
    description_lower = description.casefold()
    query_lower = query.casefold()
    target_lower = target.casefold()

    query_words = {
        word.casefold()
        for word in re.findall(
            r"[A-Za-z0-9]+",
            query,
        )
        if len(word) >= 3
    }

    target_words = {
        word.casefold()
        for word in re.findall(
            r"[A-Za-z0-9]+",
            target,
        )
        if len(word) >= 3
    }

    title_words = set(
        re.findall(
            r"[A-Za-z0-9]+",
            title_lower,
        )
    )

    description_words = set(
        re.findall(
            r"[A-Za-z0-9]+",
            description_lower,
        )
    )

    title_query_overlap = len(
        query_words.intersection(title_words)
    )

    title_target_overlap = len(
        target_words.intersection(title_words)
    )

    description_target_overlap = len(
        target_words.intersection(description_words)
    )

    score += min(
        title_query_overlap * 5,
        20,
    )

    score += min(
        title_target_overlap * 8,
        24,
    )

    score += min(
        description_target_overlap * 3,
        12,
    )

    if target_lower and target_lower in title_lower:
        score += 20

    elif target_lower and target_lower in description_lower:
        score += 10

    if query_lower and query_lower in title_lower:
        score += 10

    if mime_type == "image/jpeg":
        score += 6

    if width >= 2000:
        score += 10
    elif width >= 1200:
        score += 7
    elif width >= 800:
        score += 4

    if height >= 1000:
        score += 6
    elif height >= 600:
        score += 3

    if height >= width:
        score += 4

    if any(
        blocked_word in title_lower
        for blocked_word in BLOCKED_WORDS
    ):
        score -= 30

    return max(
        0,
        min(score, 100),
    )


class WikimediaProvider(MediaProvider):
    name = "Wikimedia"

    def can_handle(
        self,
        article: dict,
        analysis: dict,
    ) -> bool:
        media = analysis.get(
            "media",
            {},
        )

        preferred_type = str(
            media.get(
                "preferred_type",
                "image",
            )
        ).strip().casefold()

        return preferred_type == "image"

    def _search_query(
        self,
        query: str,
    ) -> dict:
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

    def _build_brief(
        self,
        assignment: dict,
        article: dict,
        analysis: dict,
    ) -> dict:
        article_analysis = analysis.get(
            "article",
            {},
        )

        target = str(
            assignment.get(
                "target",
                "",
            )
        ).strip()

        if not target:
            target = str(
                article.get(
                    "title",
                    "",
                )
            ).strip()

        return {
            "subject": target,
            "topic": str(
                article_analysis.get(
                    "topic",
                    "",
                )
            ).strip(),
            "story_type": str(
                article_analysis.get(
                    "story_type",
                    "",
                )
            ).strip(),
            "asset_type": str(
                assignment.get(
                    "media_type",
                    "image",
                )
            ).strip().casefold(),
            "preferred_sources": [],
            "entities": analysis.get(
                "entities",
                {},
            ),
        }

    def _build_candidate(
        self,
        page: dict,
        info: dict,
        query: str,
        target: str,
        plan: dict,
        assignment: dict,
    ) -> dict | None:
        if info.get("mediatype") != "BITMAP":
            return None

        mime_type = str(
            info.get("mime", "")
        )

        if mime_type not in ALLOWED_MIME_TYPES:
            return None

        image_url = str(
            info.get("url", "")
        ).strip()

        if not image_url:
            return None

        width = int(
            info.get("width") or 0
        )

        height = int(
            info.get("height") or 0
        )

        if width < 600 or height < 400:
            return None

        metadata = info.get(
            "extmetadata",
            {},
        )

        title = str(
            page.get(
                "title",
                "",
            )
        ).removeprefix("File:").strip()

        description = (
            _metadata_value(
                metadata,
                "ImageDescription",
            )
            or title
        )

        license_name = (
            _metadata_value(
                metadata,
                "LicenseShortName",
            )
            or _metadata_value(
                metadata,
                "License",
            )
            or "Unknown"
        )

        credit = (
            _metadata_value(
                metadata,
                "Artist",
            )
            or _metadata_value(
                metadata,
                "Credit",
            )
            or "Wikimedia Commons contributor"
        )

        score = _candidate_score(
            title=title,
            description=description,
            mime_type=mime_type,
            width=width,
            height=height,
            query=query,
            target=target,
        )

        return {
            "provider": self.name,
            "type": "image",
            "media_type": assignment.get(
                "media_type",
                "image",
            ),
            "target": target,
            "assignment_priority": assignment.get(
                "priority",
            ),
            "query": query,
            "query_priority": plan.get(
                "priority",
            ),
            "query_reason": plan.get(
                "reason",
                "",
            ),
            "title": title,
            "description": description,
            "image_url": image_url,
            "thumbnail": info.get(
                "thumburl",
                image_url,
            ),
            "page_url": page.get(
                "fullurl",
                "",
            ),
            "mime_type": mime_type,
            "width": width,
            "height": height,
            "license": license_name,
            "license_url": _metadata_value(
                metadata,
                "LicenseUrl",
            ),
            "usage_terms": _metadata_value(
                metadata,
                "UsageTerms",
            ),
            "credit": credit,
            "score": score,
            "status": "found",
        }

    def search(
        self,
        assignment: dict,
        article: dict,
        analysis: dict,
    ) -> list[dict]:
        """
        Execute a Wikimedia image assignment using
        the Version 2 editorial query planner.
        """

        media_type = str(
            assignment.get(
                "media_type",
                "image",
            )
        ).strip().casefold()

        if media_type != "image":
            print(
                "Wikimedia skipped: "
                f"unsupported media type '{media_type}'."
            )
            return []

        brief = self._build_brief(
            assignment=assignment,
            article=article,
            analysis=analysis,
        )

        editorial_focus = build_editorial_focus(
            article=article,
            analysis=analysis,
            brief=brief,
        )

        target = editorial_focus[
            "primary_subject"
        ]

        print("\nEditorial Focus")
        print("-" * 40)

        print(
            f"Primary Subject : "
            f"{editorial_focus['primary_subject']}"
        )

        print(
            f"Publisher : "
            f"{editorial_focus['publisher']}"
        )

        print(
            f"Ignored : "
            f"{editorial_focus['ignored_entities']}"
        )

        query_plan = build_query_plan(
            brief,
            editorial_focus,
        )

        if not query_plan:
            print(
                "Wikimedia skipped: "
                "the query planner returned no queries."
            )
            return []

        print(
            f"Wikimedia assignment target: {target}"
        )

        all_candidates: list[dict] = []

        for plan in query_plan:
            query = str(
                plan.get(
                    "query",
                    "",
                )
            ).strip()

            if not query:
                continue

            print(
                f"Trying Wikimedia query: {query}"
            )

            print(
                f"Reason: "
                f"{plan.get('reason', 'Not specified')}"
            )

            try:
                payload = self._search_query(
                    query
                )

            except requests.RequestException as error:
                print(
                    f"Wikimedia request failed: {error}"
                )
                continue

            except ValueError as error:
                print(
                    "Wikimedia returned invalid JSON: "
                    f"{error}"
                )
                continue

            pages = (
                payload.get(
                    "query",
                    {},
                )
                .get(
                    "pages",
                    {},
                )
            )

            if not pages:
                continue

            query_candidates: list[dict] = []

            for page in pages.values():
                image_info_list = page.get(
                    "imageinfo",
                    [],
                )

                if not image_info_list:
                    continue

                candidate = self._build_candidate(
                    page=page,
                    info=image_info_list[0],
                    query=query,
                    target=target,
                    plan=plan,
                    assignment=assignment,
                )

                if candidate is not None:
                    query_candidates.append(
                        candidate
                    )

            if not query_candidates:
                continue

            query_candidates.sort(
                key=lambda candidate: candidate[
                    "score"
                ],
                reverse=True,
            )

            best_query_score = query_candidates[0][
                "score"
            ]

            print(
                f"Wikimedia found "
                f"{len(query_candidates)} candidates "
                f"for this query."
            )

            all_candidates.extend(
                query_candidates
            )

            if best_query_score >= 85:
                print(
                    "Strong Wikimedia result found. "
                    "Stopping query fallback."
                )
                break

        if not all_candidates:
            print(
                "No Wikimedia image found."
            )
            return []

        deduplicated: dict[str, dict] = {}

        for candidate in all_candidates:
            key = (
                candidate.get("image_url")
                or candidate.get("page_url")
                or candidate.get("title")
            )

            if not key:
                continue

            existing = deduplicated.get(
                key
            )

            if (
                existing is None
                or candidate["score"]
                > existing["score"]
            ):
                deduplicated[key] = candidate

        # -----------------------------------------
        # Convert to list
        # -----------------------------------------

        final_candidates = list(
            deduplicated.values()
        )

        # -----------------------------------------
        # Editorial Judge
        # -----------------------------------------

        print(
            "\nRunning Editorial Judge..."
        )

        final_candidates = rank_candidates(
            final_candidates,
            editorial_focus,
        )

        print(
            f"Editorial Judge ranked "
            f"{len(final_candidates)} candidates."
        )

        if not final_candidates:
            print(
                "\nEditorial Judge rejected every Wikimedia candidate."
            )
            print(
                "Trying another provider..."
            )
            return []

        best = final_candidates[0]

        print("\nBest Candidate")
        print("-" * 50)

        print(
            f"Title : {best.get('title')}"
        )
        print(
            f"Provider : {best.get('provider')}"
        )
        print(
            f"Editorial Score : "
            f"{best.get('editorial_score')}"
        )

        print("\nScore Breakdown")

        breakdown = best.get(
            "score_breakdown",
            {},
        )

        for key, value in breakdown.items():
            print(
                f"  {key:<12}: {value}"
            )

        print("\nReasons")

        for reason in best.get(
            "reasons",
            [],
        ):
            print(
                f"  ✓ {reason}"
            )

        print(
            f"\nWikimedia returned "
            f"{len(final_candidates)} unique candidates."
        )

        return final_candidates