from __future__ import annotations

import os
import time
from typing import Any

import requests
from dotenv import load_dotenv

from publisher.base import Publisher


load_dotenv()

GRAPH_API_BASE_URL = "https://graph.instagram.com"
REQUEST_TIMEOUT = 30
MAX_CAPTION_LENGTH = 2200
MAX_STATUS_CHECKS = 10
STATUS_CHECK_DELAY_SECONDS = 2


class InstagramPublisher(Publisher):
    name = "Instagram"

    def __init__(self) -> None:
        self.access_token = (
            os.getenv("INSTAGRAM_ACCESS_TOKEN") or ""
        ).strip()

        self.instagram_account_id = (
            os.getenv("INSTAGRAM_BUSINESS_ACCOUNT_ID") or ""
        ).strip()

    def _validate_configuration(self) -> None:
        if not self.access_token:
            raise RuntimeError(
                "INSTAGRAM_ACCESS_TOKEN is missing from .env."
            )

        if not self.instagram_account_id:
            raise RuntimeError(
                "INSTAGRAM_BUSINESS_ACCOUNT_ID is missing from .env."
            )

    @staticmethod
    def _build_caption(draft: dict[str, Any]) -> str:
        social = draft.get("social", {})
        caption = str(social.get("instagram") or "").strip()

        if not caption:
            raise ValueError(
                "The draft does not contain an Instagram caption."
            )

        hashtags = draft.get("hashtags", [])

        cleaned_hashtags = []

        if isinstance(hashtags, list):
            for hashtag in hashtags:
                hashtag = str(hashtag).strip().lstrip("#")

                if hashtag and hashtag not in cleaned_hashtags:
                    cleaned_hashtags.append(hashtag)

        if cleaned_hashtags:
            hashtag_text = " ".join(
                f"#{hashtag}"
                for hashtag in cleaned_hashtags[:8]
            )

            caption = f"{caption}\n\n{hashtag_text}"

        if len(caption) > MAX_CAPTION_LENGTH:
            caption = caption[:MAX_CAPTION_LENGTH].rstrip()

        return caption

    @staticmethod
    def _get_image_url(draft: dict[str, Any]) -> str:
        media = draft.get("media", {})

        image_url = str(
            media.get("thumbnail")
            or media.get("image_url")
            or ""
        ).strip()

        if not image_url:
            raise ValueError(
                "The draft does not contain a public image URL."
            )

        if not image_url.startswith(("https://", "http://")):
            raise ValueError(
                "Instagram requires a publicly accessible image URL."
            )

        return image_url

    @staticmethod
    def _raise_for_meta_error(
        response: requests.Response,
        action: str,
    ) -> dict[str, Any]:
        try:
            payload = response.json()
        except ValueError as error:
            raise RuntimeError(
                f"Instagram returned non-JSON data while {action}: "
                f"HTTP {response.status_code}."
            ) from error

        if response.ok and "error" not in payload:
            return payload

        error_data = payload.get("error", {})

        message = error_data.get(
            "message",
            response.text[:500],
        )
        error_type = error_data.get("type", "Unknown")
        error_code = error_data.get("code", "Unknown")
        error_subcode = error_data.get(
            "error_subcode",
            "Unknown",
        )

        raise RuntimeError(
            f"Instagram failed while {action}: "
            f"{message} "
            f"(type={error_type}, code={error_code}, "
            f"subcode={error_subcode})"
        )

    def _create_image_container(
        self,
        image_url: str,
        caption: str,
    ) -> str:
        endpoint = (
            f"{GRAPH_API_BASE_URL}/"
            f"{self.instagram_account_id}/media"
        )

        response = requests.post(
            endpoint,
            data={
                "image_url": image_url,
                "caption": caption,
                "access_token": self.access_token,
            },
            timeout=REQUEST_TIMEOUT,
        )

        payload = self._raise_for_meta_error(
            response,
            "creating the image container",
        )

        creation_id = str(payload.get("id") or "").strip()

        if not creation_id:
            raise RuntimeError(
                "Instagram created no media-container ID."
            )

        return creation_id

    def _wait_until_ready(
        self,
        creation_id: str,
    ) -> None:
        endpoint = (
            f"{GRAPH_API_BASE_URL}/{creation_id}"
        )

        last_status = "UNKNOWN"

        for _ in range(MAX_STATUS_CHECKS):
            response = requests.get(
                endpoint,
                params={
                    "fields": "status_code,status",
                    "access_token": self.access_token,
                },
                timeout=REQUEST_TIMEOUT,
            )

            payload = self._raise_for_meta_error(
                response,
                "checking the media container",
            )

            last_status = str(
                payload.get("status_code")
                or payload.get("status")
                or "UNKNOWN"
            ).upper()

            if last_status in {
                "FINISHED",
                "PUBLISHED",
            }:
                return

            if last_status in {
                "ERROR",
                "EXPIRED",
            }:
                raise RuntimeError(
                    "Instagram media-container processing "
                    f"ended with status {last_status}."
                )

            time.sleep(STATUS_CHECK_DELAY_SECONDS)

        raise RuntimeError(
            "Instagram media container did not become ready. "
            f"Last status: {last_status}."
        )

    def _publish_container(
        self,
        creation_id: str,
    ) -> str:
        endpoint = (
            f"{GRAPH_API_BASE_URL}/"
            f"{self.instagram_account_id}/media_publish"
        )

        response = requests.post(
            endpoint,
            data={
                "creation_id": creation_id,
                "access_token": self.access_token,
            },
            timeout=REQUEST_TIMEOUT,
        )

        payload = self._raise_for_meta_error(
            response,
            "publishing the media container",
        )

        media_id = str(payload.get("id") or "").strip()

        if not media_id:
            raise RuntimeError(
                "Instagram returned no published-media ID."
            )

        return media_id

    def publish(self, draft: dict[str, Any]) -> dict[str, Any]:
        print("\nPublishing to Instagram...")

        try:
            self._validate_configuration()

            image_url = self._get_image_url(draft)
            caption = self._build_caption(draft)

            creation_id = self._create_image_container(
                image_url=image_url,
                caption=caption,
            )

            print(
                "Instagram media container created: "
                f"{creation_id}"
            )

            self._wait_until_ready(creation_id)

            media_id = self._publish_container(
                creation_id
            )

            print(
                "Instagram post published successfully: "
                f"{media_id}"
            )

            return {
                "platform": "Instagram",
                "status": "success",
                "id": media_id,
                "container_id": creation_id,
                "image_url": image_url,
            }

        except Exception as error:
            print(f"Instagram publishing failed: {error}")

            return {
                "platform": "Instagram",
                "status": "failed",
                "error": str(error),
            }