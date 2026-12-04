"""Multilingual detection, response-language selection, and Bhashini integration (Step 4)."""

from dataclasses import dataclass
import logging
import os
import re
from typing import Any, Callable, Dict, Literal, Optional

from dotenv import load_dotenv
import requests

load_dotenv(override=True)

logger = logging.getLogger("ai_operations_copilot.language")

LanguageCode = Literal["en", "hi", "hinglish"]

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")

_HINGLISH_MARKERS = frozenset(
    {
        "aap",
        "abhi",
        "aur",
        "baaki",
        "baki",
        "bataiye",
        "batao",
        "bhaav",
        "bhaiya",
        "bhav",
        "bhej",
        "bhejo",
        "chahie",
        "chahiye",
        "dahi",
        "dhanyawad",
        "dijiye",
        "diya",
        "doodh",
        "galat",
        "ghatiya",
        "hai",
        "hain",
        "hisaab",
        "hisab",
        "jaldi",
        "ji",
        "kab",
        "kaise",
        "kar",
        "karna",
        "karo",
        "karwa",
        "kharab",
        "khulti",
        "kitna",
        "kitne",
        "kya",
        "lena",
        "maal",
        "maine",
        "mangwana",
        "mein",
        "mera",
        "meri",
        "mila",
        "milega",
        "mujhe",
        "naam",
        "nahi",
        "namaste",
        "nikla",
        "paisa",
        "paise",
        "purana",
        "saman",
        "samaan",
        "shikayat",
        "shukriya",
        "toota",
        "tuta",
        "udhaar",
        "udhar",
        "wapas",
    }
)


def detect_language(message: str) -> LanguageCode:
    """Detect whether `message` is English (`en`), Hindi (`hi`), or Hinglish (`hinglish`)."""
    text = (message or "").strip()
    if not text:
        return "en"

    if _DEVANAGARI_RE.search(text):
        return "hi"

    tokens = set(re.findall(r"[a-z]+", text.lower()))
    if tokens & _HINGLISH_MARKERS:
        return "hinglish"

    return "en"


def select_response_language(
    detected_language: LanguageCode,
    preferred_language: Optional[str] = None,
) -> LanguageCode:
    """Select the target response language (`en`, `hi`, or `hinglish`)."""
    if preferred_language:
        normalized = preferred_language.strip().lower()
        if normalized in ("en", "english"):
            return "en"
        if normalized in ("hi", "hindi"):
            return "hi"
        if normalized == "hinglish":
            return "hinglish"
    return detected_language


@dataclass(frozen=True)
class TranslationResult:
    """Result of a Bhashini translation attempt with safe fallback metadata."""

    text: str
    source_language: str
    target_language: str
    used_bhashini: bool
    fallback_reason: Optional[str] = None


class BhashiniClient:
    """Integration layer for India's Bhashini translation services with safe fallback."""

    def __init__(
        self,
        user_id: Optional[str] = None,
        api_key: Optional[str] = None,
        pipeline_id: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout_seconds: float = 10.0,
        http_post: Optional[Callable[..., Any]] = None,
    ) -> None:
        load_dotenv(override=True)
        self.user_id = (user_id or os.getenv("BHASHINI_USER_ID") or "").strip()
        self.api_key = (
            api_key
            or os.getenv("BHASHINI_API_KEY")
            or os.getenv("BHASHINI_INFERENCE_API_KEY")
            or ""
        ).strip()
        self.pipeline_id = (
            pipeline_id or os.getenv("BHASHINI_PIPELINE_ID") or ""
        ).strip()
        self.base_url = (
            base_url
            or os.getenv("BHASHINI_BASE_URL")
            or "https://dhruva-api.bhashini.gov.in/services/inference/pipeline"
        ).strip()
        self.timeout_seconds = timeout_seconds
        self._http_post = http_post or requests.post

    @property
    def is_configured(self) -> bool:
        """Return True when required Bhashini credentials are available."""
        return bool(self.user_id and self.api_key)

    def translate(
        self,
        text: str,
        source_lang: str,
        target_lang: str,
    ) -> TranslationResult:
        """Translate `text` via Bhashini, falling back safely if unavailable or on error."""
        content = (text or "").strip()
        if not content:
            return TranslationResult(
                text="",
                source_language=source_lang,
                target_language=target_lang,
                used_bhashini=False,
                fallback_reason="empty_text",
            )

        if source_lang == target_lang:
            return TranslationResult(
                text=content,
                source_language=source_lang,
                target_language=target_lang,
                used_bhashini=False,
                fallback_reason="same_language",
            )

        if not self.is_configured:
            logger.info(
                "Bhashini credentials not configured; using safe fallback (%s -> %s).",
                source_lang,
                target_lang,
            )
            return TranslationResult(
                text=content,
                source_language=source_lang,
                target_language=target_lang,
                used_bhashini=False,
                fallback_reason="bhashini_not_configured",
            )

        headers = {
            "userID": self.user_id,
            "ulcaApiKey": self.api_key,
            "Content-Type": "application/json",
        }
        payload: Dict[str, Any] = {
            "pipelineTasks": [
                {
                    "taskType": "translation",
                    "config": {
                        "language": {
                            "sourceLanguage": source_lang,
                            "targetLanguage": target_lang,
                        }
                    },
                }
            ],
            "inputData": {"input": [{"source": content}]},
        }
        if self.pipeline_id:
            payload["pipelineId"] = self.pipeline_id

        try:
            response = self._http_post(
                self.base_url,
                headers=headers,
                json=payload,
                timeout=self.timeout_seconds,
            )
            response.raise_for_status()
            data = response.json()
            translated = (
                data.get("pipelineResponse", [{}])[0]
                .get("output", [{}])[0]
                .get("target", "")
                .strip()
            )
            if not translated:
                raise ValueError("Empty translation returned by Bhashini.")
            return TranslationResult(
                text=translated,
                source_language=source_lang,
                target_language=target_lang,
                used_bhashini=True,
            )
        except Exception as exc:
            logger.warning(
                "Bhashini translation failed (%s); falling back to original text.",
                type(exc).__name__,
            )
            return TranslationResult(
                text=content,
                source_language=source_lang,
                target_language=target_lang,
                used_bhashini=False,
                fallback_reason=f"bhashini_error:{type(exc).__name__}",
            )
