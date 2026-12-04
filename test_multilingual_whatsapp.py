"""Unit tests for Step 4: Multilingual support, Bhashini fallback, WhatsApp formatting, and error handling."""

import unittest

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from agent import OperationsCopilotAgent
from formatter import (
    format_complaint_whatsapp,
    format_order_whatsapp,
    format_payment_whatsapp,
    format_whatsapp_message,
)
from intent_classifier import IntentClassifier
from language import BhashiniClient, detect_language, select_response_language
from rag import BusinessKnowledgeBase, LocalKeywordEmbeddings
from tools import LocalBusinessStore


class _FakeResponse:
    def __init__(self, payload, status_error=None):
        self._payload = payload
        self._status_error = status_error

    def raise_for_status(self):
        if self._status_error:
            raise self._status_error

    def json(self):
        return self._payload


class TestMultilingualAndBhashini(unittest.TestCase):
    """Tests for English, Hindi, Hinglish detection and Bhashini safe fallback."""

    def test_detect_language_english_hindi_hinglish(self) -> None:
        self.assertEqual(detect_language("What is the price of basmati rice?"), "en")
        self.assertEqual(detect_language("बासमती चावल का भाव क्या है?"), "hi")
        self.assertEqual(detect_language("Bhaiya, basmati rice ka rate kya hai?"), "hinglish")

    def test_select_response_language(self) -> None:
        self.assertEqual(select_response_language("hi"), "hi")
        self.assertEqual(select_response_language("hi", preferred_language="en"), "en")
        self.assertEqual(select_response_language("en", preferred_language="hinglish"), "hinglish")

    def test_hindi_intent_classification_offline(self) -> None:
        classifier = IntentClassifier(use_llm=False)
        self.assertEqual(classifier.classify("बासमती चावल का भाव क्या है?"), "enquiry")
        self.assertEqual(classifier.classify("2 किलो आटा ऑर्डर भेज दो"), "order")
        self.assertEqual(classifier.classify("पेमेंट PAY-5001 का स्टेटस बताइए"), "payment")
        self.assertEqual(classifier.classify("सामान खराब निकला है, रिफंड चाहिए"), "complaint")

    def test_bhashini_unconfigured_safe_fallback(self) -> None:
        client = BhashiniClient(user_id="", api_key="")
        self.assertFalse(client.is_configured)
        result = client.translate("नमस्ते", source_lang="hi", target_lang="en")
        self.assertFalse(result.used_bhashini)
        self.assertEqual(result.text, "नमस्ते")
        self.assertEqual(result.fallback_reason, "bhashini_not_configured")

    def test_bhashini_mock_success_and_error_fallback(self) -> None:
        def ok_post(url, headers=None, json=None, timeout=10.0):
            return _FakeResponse(
                {"pipelineResponse": [{"output": [{"target": "What is the price of rice?"}]}]}
            )

        ok_client = BhashiniClient(user_id="u1", api_key="secret_key", http_post=ok_post)
        res = ok_client.translate("चावल का दाम क्या है?", "hi", "en")
        self.assertTrue(res.used_bhashini)
        self.assertEqual(res.text, "What is the price of rice?")

        def failing_post(url, headers=None, json=None, timeout=10.0):
            raise ConnectionError("Service unavailable")

        err_client = BhashiniClient(user_id="u1", api_key="secret_key", http_post=failing_post)
        fallback = err_client.translate("चावल का दाम क्या है?", "hi", "en")
        self.assertFalse(fallback.used_bhashini)
        self.assertEqual(fallback.text, "चावल का दाम क्या है?")
        self.assertIn("bhashini_error", fallback.fallback_reason)


class TestWhatsAppFormatting(unittest.TestCase):
    """Tests for WhatsApp-friendly message, order, payment, and complaint formatting."""

    def test_format_whatsapp_message_bullets_greeting_and_length(self) -> None:
        raw = "- Basmati Rice: ₹620\n* Tata Salt: ₹28"
        formatted = format_whatsapp_message(raw, language="hinglish")
        self.assertTrue(formatted.startswith("Namaste ji!"))
        self.assertIn("• Basmati Rice: ₹620", formatted)
        self.assertIn("• Tata Salt: ₹28", formatted)

        long_msg = "A" * 1200
        truncated = format_whatsapp_message(long_msg, language="en", max_chars=200)
        self.assertLessEqual(len(truncated), 200)
        self.assertTrue(truncated.endswith("..."))

    def test_format_order_payment_and_complaint_whatsapp(self) -> None:
        order_msg = format_order_whatsapp(
            {"order_id": "ORD-1001", "item": "Rice", "quantity": 2, "status": "confirmed"},
            language="en",
        )
        self.assertIn("*Order Details:*", order_msg)
        self.assertIn("• Order ID: ORD-1001", order_msg)

        pay_msg = format_payment_whatsapp(
            {"payment_id": "PAY-5001", "order_id": "ORD-1001", "amount_inr": 1240, "method": "UPI", "status": "paid"},
            language="hi",
        )
        self.assertTrue(pay_msg.startswith("नमस्ते!"))
        self.assertIn("*Payment Details:*", pay_msg)

        cmp_msg = format_complaint_whatsapp(
            {"complaint_id": "CMP-3001", "status": "open", "order_id": "ORD-1002"},
            language="hinglish",
        )
        self.assertIn("*Complaint Registered:*", cmp_msg)


class TestAgentStep4IntegrationAndErrors(unittest.TestCase):
    """Tests for multilingual agent responses and error handling without leaking secrets."""

    def setUp(self) -> None:
        self.store = LocalBusinessStore(data_path="data/operations_data.json")
        self.kb = BusinessKnowledgeBase(
            data_dir="data",
            embeddings=LocalKeywordEmbeddings(),
        )

    def test_agent_handles_hindi_and_hinglish_with_bhashini_fallback(self) -> None:
        agent = OperationsCopilotAgent(
            llm=RunnableLambda(lambda _: AIMessage(content="• बासमती चावल (5 kg): ₹620")),
            classifier=IntentClassifier(use_llm=False),
            knowledge_base=self.kb,
            store=self.store,
            bhashini_client=BhashiniClient(user_id="", api_key=""),
        )
        hi_res = agent.respond("बासमती चावल का भाव क्या है?")
        self.assertEqual(hi_res["language"], "hi")
        self.assertEqual(hi_res["response_language"], "hi")
        self.assertFalse(hi_res["bhashini_used"])
        self.assertTrue(hi_res["reply"].startswith("नमस्ते!"))
        self.assertNotIn("whatsapp message sent", hi_res["reply"].lower())

        hinglish_res = agent.respond("Bhaiya, Tata salt ka rate kya hai?")
        self.assertEqual(hinglish_res["language"], "hinglish")
        self.assertTrue(hinglish_res["reply"].startswith("Namaste ji!"))

    def test_agent_handles_empty_message_and_api_error_without_exposing_key(self) -> None:
        secret_key = "SUPER_SECRET_TEST_KEY_DO_NOT_LEAK"

        def broken_llm(_):
            raise RuntimeError(f"Upstream error with key {secret_key}")

        agent = OperationsCopilotAgent(
            api_key=secret_key,
            llm=RunnableLambda(broken_llm),
            classifier=IntentClassifier(use_llm=False),
            knowledge_base=self.kb,
            store=self.store,
        )

        empty_res = agent.respond("   ")
        self.assertEqual(empty_res["intent"], "general")
        self.assertIn("Please send a message", empty_res["reply"])

        with self.assertRaises(RuntimeError) as ctx:
            agent.respond("Hello")
        self.assertNotIn(secret_key, str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
