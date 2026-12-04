"""Unit tests for Step 2 RAG business context and agent integration (no API key required)."""

import unittest

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from agent import OperationsCopilotAgent
from intent_classifier import IntentClassifier
from rag import (
    BusinessKnowledgeBase,
    LocalKeywordEmbeddings,
    load_business_documents,
    split_documents,
)


class TestRAGBusinessContext(unittest.TestCase):
    """Tests for document loading, splitting, vector retrieval, and agent RAG answers."""

    def setUp(self) -> None:
        self.kb = BusinessKnowledgeBase(
            data_dir="data",
            embeddings=LocalKeywordEmbeddings(),
            chunk_size=350,
            chunk_overlap=50,
            top_k=3,
        )

    def test_load_business_documents(self) -> None:
        docs = load_business_documents("data")
        filenames = [doc.metadata["filename"] for doc in docs]
        self.assertIn("catalog.txt", filenames)
        self.assertIn("store_policies.txt", filenames)

    def test_load_missing_directory_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            load_business_documents("non_existent_data_dir")

    def test_split_documents_respects_chunk_size(self) -> None:
        docs = load_business_documents("data")
        chunks = split_documents(docs, chunk_size=250, chunk_overlap=30)
        self.assertGreater(len(chunks), len(docs))
        for chunk in chunks:
            self.assertLessEqual(len(chunk.page_content), 250)

    def test_retrieve_product_price_and_stock(self) -> None:
        results = self.kb.retrieve("What is the price of India Gate Basmati Rice?")
        self.assertTrue(results)
        combined = "\n".join(doc.page_content for doc in results)
        self.assertIn("620", combined)
        self.assertIn("Basmati Rice", combined)

    def test_retrieve_upi_and_delivery_policy(self) -> None:
        results = self.kb.retrieve("What is your UPI ID and delivery charge?")
        self.assertTrue(results)
        combined = "\n".join(doc.page_content for doc in results)
        self.assertTrue(
            "ganeshkirana@upi" in combined or "delivery" in combined.lower()
        )

    def test_agent_uses_retrieved_context_and_returns_sources(self) -> None:
        captured_prompts = []

        def fake_model(prompt_value):
            prompt_text = prompt_value.to_string()
            captured_prompts.append(prompt_text)
            if "620" in prompt_text:
                return AIMessage(
                    content="India Gate Basmati Rice (5 kg) is ₹620 and currently in stock (18 bags)."
                )
            return AIMessage(content="I do not have that information.")

        agent = OperationsCopilotAgent(
            llm=RunnableLambda(fake_model),
            classifier=IntentClassifier(use_llm=False),
            knowledge_base=self.kb,
        )

        result = agent.respond("Basmati rice ka rate kya hai?")
        self.assertEqual(result["intent"], "enquiry")
        self.assertIn("₹620", result["reply"])
        self.assertIn("catalog.txt", result["sources"])
        self.assertTrue(captured_prompts)
        self.assertIn("Retrieved Business Context:", captured_prompts[0])

    def test_agent_missing_info_does_not_invent_answer(self) -> None:
        captured_prompts = []

        def fake_model(prompt_value):
            prompt_text = prompt_value.to_string()
            captured_prompts.append(prompt_text)
            return AIMessage(
                content="I do not know the price or availability of iPhone 16 as it is not in our store records."
            )

        agent = OperationsCopilotAgent(
            llm=RunnableLambda(fake_model),
            classifier=IntentClassifier(use_llm=False),
            knowledge_base=self.kb,
        )

        result = agent.respond("Do you sell iPhone 16 and what is its price?")
        self.assertEqual(result["intent"], "enquiry")
        self.assertIn("do not know", result["reply"].lower())
        self.assertNotIn("iPhone 16", self.kb.format_context(self.kb.retrieve("iPhone 16")))
        self.assertIn("NEVER invent", captured_prompts[0])

    def test_agent_preserves_history_with_rag(self) -> None:
        captured_prompts = []

        def fake_model(prompt_value):
            captured_prompts.append(prompt_value.to_string())
            return AIMessage(content="Yes, we accept UPI at ganeshkirana@upi.")

        agent = OperationsCopilotAgent(
            llm=RunnableLambda(fake_model),
            classifier=IntentClassifier(use_llm=False),
            knowledge_base=self.kb,
        )

        history = [
            {"role": "user", "content": "Namaste"},
            {"role": "assistant", "content": "Namaste! How can I help you today?"},
        ]
        result = agent.respond("Can I pay by UPI?", history=history)
        self.assertEqual(result["intent"], "payment")
        self.assertIn("ganeshkirana@upi", result["reply"])
        self.assertIn("Namaste! How can I help you today?", captured_prompts[0])


if __name__ == "__main__":
    unittest.main()
