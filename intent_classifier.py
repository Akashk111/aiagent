"""Intent classifier for Indian micro-business English and Hinglish messages.

Supports:
- LangChain + Google Gemini classification when an LLM or API key is available.
- Deterministic rule-based classification when running offline or in tests without an API key.
"""

from dataclasses import dataclass
import os
import re
from typing import Any, Dict, Iterable, Literal, Optional, Tuple

from dotenv import load_dotenv

from prompts import INTENT_CLASSIFICATION_PROMPT, VALID_INTENTS

load_dotenv(override=True)

Intent = Literal["enquiry", "order", "payment", "complaint", "general"]

# Ordered by priority so complaints and payment queries take precedence
# over generic order/enquiry words (e.g., "wrong item in my order" -> complaint).
_INTENT_PATTERNS: Tuple[Tuple[Intent, Tuple[str, ...]], ...] = (
    (
        "complaint",
        (
            r"\bcomplaint\b",
            r"\bshikayat\b",
            r"\bdamaged?\b",
            r"\bbroken\b",
            r"\bdefective\b",
            r"\bspoiled\b",
            r"\bexpired\b",
            r"\bwrong item\b",
            r"\bmissing\b",
            r"\bnot received\b",
            r"\bnever arrived\b",
            r"\blate\b",
            r"\bdelay(?:ed)?\b",
            r"\brefund\b",
            r"\breplacement\b",
            r"\breturn\b",
            r"\bkharab\b",
            r"\btoota\b",
            r"\btuta\b",
            r"\bgalat\b",
            r"\bghatiya\b",
            r"\bnahi aaya\b",
            r"\bnahi mila\b",
            r"\babhi tak nahi\b",
            r"\bissue\b",
            r"\bproblem\b",
            r"शिकायत",
            r"खराब",
            r"टूटा",
            r"गलत",
            r"रिफंड",
            r"वापस",
        ),
    ),
    (
        "payment",
        (
            r"\bpay(?:ment|ing|ed)?\b",
            r"\bpay-\d+\b",
            r"\bpaid\b",
            r"\bupi\b",
            r"\bgpay\b",
            r"\bgoogle pay\b",
            r"\bphonepe\b",
            r"\bpaytm\b",
            r"\bqr(?:\s*code)?\b",
            r"\bneft\b",
            r"\bimps\b",
            r"\bcash\b",
            r"\bcod\b",
            r"\bbill\b",
            r"\binvoice\b",
            r"\breceipt\b",
            r"\budhaa?r\b",
            r"\bba?ki\b",
            r"\bdue\b",
            r"\btransaction\b",
            r"\bpais[ae]\b",
            r"\bhisaa?b\b",
            r"\bbhej diya\b",
            r"\bkar diya\b",
            r"\btransfer\b",
            r"पेमेंट",
            r"यूपीआई",
            r"बिल",
            r"उधार",
            r"बाकी",
            r"पैसे",
        ),
    ),
    (
        "enquiry",
        (
            r"\bprice\b",
            r"\bcost\b",
            r"\brate\b",
            r"\bmrp\b",
            r"\bdiscount\b",
            r"\boffer\b",
            r"\bavailable\b",
            r"\bavailability\b",
            r"\bin stock\b",
            r"\bstock\b",
            r"\bcatalog(?:ue)?\b",
            r"\bmenu\b",
            r"\btimings?\b",
            r"\bopen\b",
            r"\bclose\b",
            r"\bdo you have\b",
            r"\bhow much\b",
            r"\bkitne ka\b",
            r"\bkitna\b",
            r"\bkitne\b",
            r"\bbhaav\b",
            r"\bbhav\b",
            r"\bkb khul",
            r"\bkab khul",
            r"\bhai kya\b",
            r"\bmilega kya\b",
            r"\bmil jayega\b",
            r"\bbatao\b",
            r"\bbataiye\b",
            r"\bdetails?\b",
            r"\binfo\b",
            r"भाव",
            r"दाम",
            r"कीमत",
            r"स्टॉक",
            r"उपलब्ध",
            r"कितने का",
            r"कितना",
            r"समय",
        ),
    ),
    (
        "order",
        (
            r"\border\b",
            r"\bord-\d+\b",
            r"\bbook\b",
            r"\bbuy\b",
            r"\bpurchase\b",
            r"\bpack\b",
            r"\bdeliver\b",
            r"\bdispatch\b",
            r"\bsend\b",
            r"\bcancel\b",
            r"\bmangwana\b",
            r"\bchahiye\b",
            r"\bchahie\b",
            r"\blena hai\b",
            r"\bbhej do\b",
            r"\bbhejo\b",
            r"\bpack kar\b",
            r"\bkarwa do\b",
            r"\bkar do\b",
            r"ऑर्डर",
            r"मंगवाना",
            r"चाहिए",
            r"भेज दो",
            r"पैक कर",
        ),
    ),
)

_COMPILED_PATTERNS: Tuple[Tuple[Intent, Tuple[re.Pattern, ...]], ...] = tuple(
    (intent, tuple(re.compile(pattern, re.IGNORECASE) for pattern in patterns))
    for intent, patterns in _INTENT_PATTERNS
)


@dataclass(frozen=True)
class IntentClassificationResult:
    """Structured result returned by `IntentClassifier.classify_with_details`."""

    intent: Intent
    method: str
    raw_response: Optional[str] = None


def normalize_intent(raw_text: str) -> Intent:
    """Normalize a raw model or string output into one of the five valid intents."""
    cleaned = re.sub(r"[^a-z]", " ", (raw_text or "").lower()).strip()
    if cleaned in VALID_INTENTS:
        return cleaned  # type: ignore[return-value]

    for token in cleaned.split():
        if token in VALID_INTENTS:
            return token  # type: ignore[return-value]

    return "general"


def classify_intent_rule_based(message: str) -> Intent:
    """Classify an English or Hinglish message without calling an external API."""
    text = (message or "").strip()
    if not text:
        return "general"

    for intent, patterns in _COMPILED_PATTERNS:
        if any(pattern.search(text) for pattern in patterns):
            return intent

    return "general"


class IntentClassifier:
    """Classifies user messages into enquiry, order, payment, complaint, or general."""

    def __init__(
        self,
        llm: Optional[Any] = None,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        use_llm: bool = True,
    ) -> None:
        load_dotenv(override=True)
        self.model = (
            model or os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite"
        ).strip()
        self.llm = llm

        if self.llm is None and use_llm:
            resolved_key = api_key or os.getenv("GOOGLE_API_KEY")
            if resolved_key:
                from langchain_google_genai import ChatGoogleGenerativeAI

                self.llm = ChatGoogleGenerativeAI(
                    model=self.model,
                    google_api_key=resolved_key,
                    temperature=0,
                    max_output_tokens=16,
                )

    def classify(self, message: str) -> Intent:
        """Return the classified intent label for `message`."""
        return self.classify_with_details(message).intent

    def classify_with_details(self, message: str) -> IntentClassificationResult:
        """Classify `message` and return the intent along with the classification method."""
        text = (message or "").strip()
        if not text:
            return IntentClassificationResult(intent="general", method="rule_based")

        if self.llm is not None:
            try:
                chain = INTENT_CLASSIFICATION_PROMPT | self.llm
                response = chain.invoke({"message": text})
                raw_text = response.content if hasattr(response, "content") else str(response)
                if isinstance(raw_text, list):
                    raw_text = " ".join(
                        part.get("text", "") if isinstance(part, dict) else str(part)
                        for part in raw_text
                    )
                return IntentClassificationResult(
                    intent=normalize_intent(str(raw_text)),
                    method="llm",
                    raw_response=str(raw_text),
                )
            except Exception:
                # Gracefully fall back to rule-based classification on API/network errors.
                return IntentClassificationResult(
                    intent=classify_intent_rule_based(text),
                    method="rule_based",
                )

        return IntentClassificationResult(
            intent=classify_intent_rule_based(text),
            method="rule_based",
        )
