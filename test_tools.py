"""Unit tests for Step 3 tools, intent-based routing, and human approval gate."""

import unittest

from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from agent import OperationsCopilotAgent
from approval import ApprovalGate
from intent_classifier import IntentClassifier
from rag import BusinessKnowledgeBase, LocalKeywordEmbeddings
from tools import LocalBusinessStore


def _make_echo_llm():
    """Create a deterministic mock LLM that reflects verified tool results."""

    def _responder(prompt_value):
        text = prompt_value.to_string()
        if '"success": false' in text:
            return AIMessage(content="Sorry, I could not find that record.")
        if "ORD-1001" in text and "out_for_delivery" in text:
            return AIMessage(content="Order ORD-1001 is currently out_for_delivery.")
        if "PAY-5001" in text and '"status": "paid"' in text:
            return AIMessage(content="Payment PAY-5001 (₹1240 via UPI) is paid.")
        if "CMP-" in text and '"success": true' in text:
            return AIMessage(content="Your complaint has been registered.")
        return AIMessage(content="How can I help you?")

    return RunnableLambda(_responder)


class TestBusinessTools(unittest.TestCase):
    """Tests for LocalBusinessStore tools and failure handling."""

    def setUp(self) -> None:
        self.store = LocalBusinessStore(data_path="data/operations_data.json")

    def test_check_order_status_success_and_not_found(self) -> None:
        ok = self.store.check_order_status("ORD-1001")
        self.assertTrue(ok["success"])
        self.assertEqual(ok["order"]["status"], "out_for_delivery")

        missing = self.store.check_order_status("ORD-9999")
        self.assertFalse(missing["success"])
        self.assertIn("not found", missing["error"].lower())

    def test_create_order_success_and_validation_failure(self) -> None:
        created = self.store.create_order(
            customer_name="Amit Verma",
            item="Tata Salt (1 kg)",
            quantity=3,
            delivery_address="FC Road, Pune",
        )
        self.assertTrue(created["success"])
        self.assertTrue(created["order"]["order_id"].startswith("ORD-"))

        bad_qty = self.store.create_order("Amit Verma", "Tata Salt", 0)
        self.assertFalse(bad_qty["success"])

        bad_name = self.store.create_order("", "Tata Salt", 2)
        self.assertFalse(bad_name["success"])

    def test_check_payment_status_by_payment_and_order_id(self) -> None:
        by_pay = self.store.check_payment_status(payment_id="PAY-5001")
        self.assertTrue(by_pay["success"])
        self.assertEqual(by_pay["payment"]["status"], "paid")

        by_order = self.store.check_payment_status(order_id="ORD-1002")
        self.assertTrue(by_order["success"])
        self.assertEqual(by_order["payment"]["status"], "pending")

        missing = self.store.check_payment_status(payment_id="PAY-9999")
        self.assertFalse(missing["success"])

    def test_register_complaint_success_and_invalid_order(self) -> None:
        ok = self.store.register_complaint(
            customer_name="Priya Nair",
            issue="Milk packet was leaking",
            order_id="ORD-1002",
            request_refund=False,
        )
        self.assertTrue(ok["success"])
        self.assertTrue(ok["complaint"]["complaint_id"].startswith("CMP-"))

        bad = self.store.register_complaint(
            customer_name="Priya Nair",
            issue="Milk packet was leaking",
            order_id="ORD-9999",
        )
        self.assertFalse(bad["success"])


class TestApprovalGate(unittest.TestCase):
    """Tests for ApprovalGate state transitions and error cases."""

    def test_approval_gate_approve_reject_and_errors(self) -> None:
        gate = ApprovalGate()
        action = gate.request_approval(
            action_type="create_order",
            tool_name="create_order",
            arguments={"customer_name": "Sita", "item": "Sugar", "quantity": 2},
            summary="Create order for Sita",
        )
        self.assertEqual(action.status, "pending")

        approved = gate.approve(action.action_id)
        self.assertEqual(approved.status, "approved")

        with self.assertRaises(ValueError):
            gate.reject(action.action_id)

        with self.assertRaises(KeyError):
            gate.approve("APR-9999")


class TestAgentToolsAndApprovalFlow(unittest.TestCase):
    """Tests for intent-based tool routing, missing info prompts, and approval gate."""

    def setUp(self) -> None:
        self.store = LocalBusinessStore(data_path="data/operations_data.json")
        self.kb = BusinessKnowledgeBase(
            data_dir="data",
            embeddings=LocalKeywordEmbeddings(),
        )
        self.agent = OperationsCopilotAgent(
            llm=_make_echo_llm(),
            classifier=IntentClassifier(use_llm=False),
            knowledge_base=self.kb,
            store=self.store,
        )

    def test_agent_checks_order_status_and_handles_missing_order_id(self) -> None:
        res = self.agent.respond("Please check status of order ORD-1001")
        self.assertEqual(res["intent"], "order")
        self.assertEqual(res["tool_used"], "check_order_status")
        self.assertTrue(res["tool_result"]["success"])
        self.assertIn("ORD-1001", res["reply"])

        missing = self.agent.respond("What is my order status?")
        self.assertEqual(missing["missing_fields"], ["order_id"])
        self.assertIn("order ID", missing["reply"])

    def test_agent_order_failure_never_claims_success(self) -> None:
        res = self.agent.respond("Check status of ORD-9999")
        self.assertEqual(res["tool_used"], "check_order_status")
        self.assertFalse(res["tool_result"]["success"])
        self.assertNotIn("confirmed", res["reply"].lower())

    def test_agent_asks_for_missing_order_fields(self) -> None:
        res = self.agent.respond("Please pack 2 kg sugar.")
        self.assertEqual(res["intent"], "order")
        self.assertIn("customer_name", res["missing_fields"])
        self.assertEqual(len(self.store.orders), 2)

    def test_agent_create_order_requires_approval_then_executes(self) -> None:
        initial_count = len(self.store.orders)
        res = self.agent.respond(
            "My name is Rohan Kulkarni, please order 2 kg Basmati Rice."
        )
        self.assertTrue(res["approval_required"])
        self.assertEqual(len(self.store.orders), initial_count)

        action_id = res["pending_action"].action_id
        approved = self.agent.approve_action(action_id)
        self.assertEqual(approved["status"], "approved")
        self.assertTrue(approved["tool_result"]["success"])
        self.assertEqual(len(self.store.orders), initial_count + 1)

    def test_agent_reject_order_does_not_execute(self) -> None:
        initial_count = len(self.store.orders)
        res = self.agent.respond(
            "My name is Meera Joshi, please order 3 packs Tata Salt."
        )
        action_id = res["pending_action"].action_id
        rejected = self.agent.reject_action(action_id)
        self.assertEqual(rejected["status"], "rejected")
        self.assertEqual(len(self.store.orders), initial_count)

    def test_agent_payment_status_and_missing_id(self) -> None:
        res = self.agent.respond("Check payment status for PAY-5001")
        self.assertEqual(res["intent"], "payment")
        self.assertEqual(res["tool_used"], "check_payment_status")
        self.assertTrue(res["tool_result"]["success"])
        self.assertIn("PAY-5001", res["reply"])

        missing = self.agent.respond("Please check my payment status")
        self.assertEqual(missing["missing_fields"], ["payment_id_or_order_id"])

    def test_agent_complaint_and_refund_approval_gate(self) -> None:
        # Non-refund complaint registers directly
        res = self.agent.respond(
            "My name is Ramesh Sharma, the rice bag arrived slightly damaged for ORD-1001."
        )
        self.assertEqual(res["intent"], "complaint")
        self.assertEqual(res["tool_used"], "register_complaint")
        self.assertTrue(res["tool_result"]["success"])

        # Refund-requested complaint requires human approval
        refund_res = self.agent.respond(
            "My name is Priya Nair, the milk packet was spoiled, I want a refund."
        )
        self.assertEqual(refund_res["intent"], "complaint")
        self.assertTrue(refund_res["approval_required"])
        self.assertEqual(refund_res["pending_action"].action_type, "process_refund")


if __name__ == "__main__":
    unittest.main()
