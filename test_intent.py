"""Unit tests for intent_classifier.py (20 tests, no API key required)."""

import unittest

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from intent_classifier import IntentClassifier, classify_intent_rule_based, normalize_intent


class TestIntentClassifier(unittest.TestCase):
    """Test suite for English and Hinglish intent classification without an API key."""

    def setUp(self) -> None:
        self.classifier = IntentClassifier(use_llm=False)

    # --- Enquiry (1-4) ---
    def test_enquiry_english_price(self) -> None:
        self.assertEqual(
            self.classifier.classify("What is the price of 5 kg basmati rice?"),
            "enquiry",
        )

    def test_enquiry_english_availability(self) -> None:
        self.assertEqual(
            self.classifier.classify("Do you have cotton kurtis in stock?"),
            "enquiry",
        )

    def test_enquiry_hinglish_rate(self) -> None:
        self.assertEqual(
            self.classifier.classify("Bhaiya, Tata salt ka rate kya hai?"),
            "enquiry",
        )

    def test_enquiry_hinglish_availability(self) -> None:
        self.assertEqual(
            self.classifier.classify("Aaj shop kab khulti hai, stock mein atta hai kya?"),
            "enquiry",
        )

    # --- Order (5-8) ---
    def test_order_english_place(self) -> None:
        self.assertEqual(
            self.classifier.classify("Please pack 2 kg sugar and 1 litre mustard oil."),
            "order",
        )

    def test_order_english_book(self) -> None:
        self.assertEqual(
            self.classifier.classify("I want to order 10 boxes of sweets for tomorrow."),
            "order",
        )

    def test_order_hinglish_send(self) -> None:
        self.assertEqual(
            self.classifier.classify("2 packet paneer aur 1 kg dahi bhej do."),
            "order",
        )

    def test_order_hinglish_lena_hai(self) -> None:
        self.assertEqual(
            self.classifier.classify("Mujhe 3 blue kurtas lena hai, pack kar do."),
            "order",
        )

    # --- Payment (9-12) ---
    def test_payment_english_upi(self) -> None:
        self.assertEqual(
            self.classifier.classify("Please share your UPI ID or QR code."),
            "payment",
        )

    def test_payment_english_invoice(self) -> None:
        self.assertEqual(
            self.classifier.classify("Can you send the invoice for my pending bill?"),
            "payment",
        )

    def test_payment_hinglish_done(self) -> None:
        self.assertEqual(
            self.classifier.classify("Maine GPay se 500 bhej diya hai, check kar lo."),
            "payment",
        )

    def test_payment_hinglish_udhaar(self) -> None:
        self.assertEqual(
            self.classifier.classify("Mera purana udhaar aur baaki hisaab kitna hai?"),
            "payment",
        )

    # --- Complaint (13-16) ---
    def test_complaint_english_damaged(self) -> None:
        self.assertEqual(
            self.classifier.classify("The oil bottle arrived damaged and leaking."),
            "complaint",
        )

    def test_complaint_english_late(self) -> None:
        self.assertEqual(
            self.classifier.classify("My delivery is very late and one item is missing."),
            "complaint",
        )

    def test_complaint_hinglish_wrong_item(self) -> None:
        self.assertEqual(
            self.classifier.classify("Aapne galat saman bheja hai, packet bhi toota hai."),
            "complaint",
        )

    def test_complaint_hinglish_spoiled(self) -> None:
        self.assertEqual(
            self.classifier.classify("Doodh kharab nikla, refund chahiye."),
            "complaint",
        )

    # --- General & Edge Cases (17-20) ---
    def test_general_english_greeting(self) -> None:
        self.assertEqual(
            self.classifier.classify("Good morning, hope you are doing well!"),
            "general",
        )

    def test_general_hinglish_greeting(self) -> None:
        self.assertEqual(
            self.classifier.classify("Namaste ji, kaise hain aap?"),
            "general",
        )

    def test_empty_message_defaults_to_general(self) -> None:
        self.assertEqual(classify_intent_rule_based("   "), "general")

    def test_classifier_with_mock_llm_without_api_key(self) -> None:
        fake_llm = RunnableLambda(lambda _: AIMessage(content="  Enquiry.\n"))
        llm_classifier = IntentClassifier(llm=fake_llm)
        result = llm_classifier.classify_with_details("Rate batao?")
        self.assertEqual(result.intent, "enquiry")
        self.assertEqual(result.method, "llm")
        self.assertEqual(normalize_intent("unknown_label"), "general")


if __name__ == "__main__":
    unittest.main()
