"""Business action tools and local sample data store (Step 3)."""

import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional, Union

from langchain_core.tools import StructuredTool, tool

logger = logging.getLogger("ai_operations_copilot.tools")

DEFAULT_OPERATIONS_DATA_PATH = Path("data/operations_data.json")


class LocalBusinessStore:
    """In-memory business operations store seeded from local JSON sample data."""

    def __init__(
        self,
        data_path: Union[str, Path] = DEFAULT_OPERATIONS_DATA_PATH,
        persist: bool = False,
    ) -> None:
        self.data_path = Path(data_path)
        self.persist = persist
        self.orders: Dict[str, Dict[str, Any]] = {}
        self.payments: Dict[str, Dict[str, Any]] = {}
        self.complaints: Dict[str, Dict[str, Any]] = {}
        self._order_seq = 1002
        self._payment_seq = 5002
        self._complaint_seq = 3001
        self._load_seed_data()

    def _load_seed_data(self) -> None:
        if not self.data_path.exists():
            logger.warning("Operations seed file not found: %s", self.data_path)
            return

        try:
            raw = json.loads(self.data_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            logger.error("Failed to load operations seed data: %s", exc)
            raise RuntimeError(f"Failed to load operations data: {exc}") from exc

        self.orders = dict(raw.get("orders", {}))
        self.payments = dict(raw.get("payments", {}))
        self.complaints = dict(raw.get("complaints", {}))
        self._order_seq = self._max_suffix(self.orders.keys(), 1000)
        self._payment_seq = self._max_suffix(self.payments.keys(), 5000)
        self._complaint_seq = self._max_suffix(self.complaints.keys(), 3000)

    @staticmethod
    def _max_suffix(keys: Any, base: int) -> int:
        highest = base
        for key in keys:
            parts = str(key).split("-")
            if len(parts) == 2 and parts[1].isdigit():
                highest = max(highest, int(parts[1]))
        return highest

    def _save_if_enabled(self) -> None:
        if not self.persist:
            return
        payload = {
            "orders": self.orders,
            "payments": self.payments,
            "complaints": self.complaints,
        }
        self.data_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def check_order_status(self, order_id: str) -> Dict[str, Any]:
        """Look up the status of an existing order by ID."""
        cleaned_id = (order_id or "").strip().upper()
        if not cleaned_id:
            return {"success": False, "error": "Order ID is required."}

        order = self.orders.get(cleaned_id)
        if order is None:
            logger.warning("Order lookup failed: %s not found", cleaned_id)
            return {"success": False, "error": f"Order '{cleaned_id}' was not found."}

        logger.info("Order lookup succeeded: %s status=%s", cleaned_id, order["status"])
        return {"success": True, "order": dict(order)}

    def create_order(
        self,
        customer_name: str,
        item: str,
        quantity: int,
        delivery_address: str = "",
    ) -> Dict[str, Any]:
        """Create a new customer order after validation."""
        name = (customer_name or "").strip()
        product = (item or "").strip()
        address = (delivery_address or "").strip()

        if not name:
            return {"success": False, "error": "Customer name is required."}
        if not product:
            return {"success": False, "error": "Item name is required."}
        if not isinstance(quantity, int) or quantity <= 0:
            return {
                "success": False,
                "error": "Quantity must be a positive whole number.",
            }

        self._order_seq += 1
        order_id = f"ORD-{self._order_seq}"
        order = {
            "order_id": order_id,
            "customer_name": name,
            "item": product,
            "quantity": quantity,
            "status": "confirmed",
            "delivery_address": address or "Store pickup / to be confirmed",
        }
        self.orders[order_id] = order
        self._save_if_enabled()
        logger.info("Order created: %s item=%s qty=%s", order_id, product, quantity)
        return {"success": True, "order": dict(order)}

    def check_payment_status(
        self,
        payment_id: Optional[str] = None,
        order_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Check payment status by payment ID or associated order ID."""
        pid = (payment_id or "").strip().upper()
        oid = (order_id or "").strip().upper()

        if not pid and not oid:
            return {
                "success": False,
                "error": "Please provide a payment ID (e.g. PAY-5001) or order ID (e.g. ORD-1001).",
            }

        if pid:
            payment = self.payments.get(pid)
            if payment is None:
                logger.warning("Payment lookup failed: %s not found", pid)
                return {"success": False, "error": f"Payment '{pid}' was not found."}
            logger.info("Payment lookup succeeded: %s status=%s", pid, payment["status"])
            return {"success": True, "payment": dict(payment)}

        for payment in self.payments.values():
            if payment.get("order_id", "").upper() == oid:
                logger.info(
                    "Payment lookup by order succeeded: order=%s status=%s",
                    oid,
                    payment["status"],
                )
                return {"success": True, "payment": dict(payment)}

        logger.warning("Payment lookup failed for order: %s", oid)
        return {
            "success": False,
            "error": f"No payment record found for order '{oid}'.",
        }

    def register_complaint(
        self,
        customer_name: str,
        issue: str,
        order_id: Optional[str] = None,
        request_refund: bool = False,
    ) -> Dict[str, Any]:
        """Register a customer complaint and optional refund request."""
        name = (customer_name or "").strip()
        problem = (issue or "").strip()
        oid = (order_id or "").strip().upper() or None

        if not name:
            return {"success": False, "error": "Customer name is required."}
        if not problem:
            return {"success": False, "error": "Complaint issue description is required."}
        if oid and oid not in self.orders:
            return {
                "success": False,
                "error": f"Referenced order '{oid}' was not found.",
            }

        self._complaint_seq += 1
        complaint_id = f"CMP-{self._complaint_seq}"
        complaint = {
            "complaint_id": complaint_id,
            "customer_name": name,
            "order_id": oid,
            "issue": problem,
            "refund_requested": bool(request_refund),
            "status": "refund_approved_open" if request_refund else "open",
        }
        self.complaints[complaint_id] = complaint
        self._save_if_enabled()
        logger.info(
            "Complaint registered: %s order_id=%s refund=%s",
            complaint_id,
            oid,
            request_refund,
        )
        return {"success": True, "complaint": dict(complaint)}


def build_langchain_tools(store: LocalBusinessStore) -> Dict[str, StructuredTool]:
    """Build LangChain StructuredTool wrappers bound to `store`."""

    @tool("check_order_status")
    def check_order_status_tool(order_id: str) -> Dict[str, Any]:
        """Check the status of an existing customer order using its order ID (e.g., ORD-1001)."""
        return store.check_order_status(order_id=order_id)

    @tool("create_order")
    def create_order_tool(
        customer_name: str,
        item: str,
        quantity: int,
        delivery_address: str = "",
    ) -> Dict[str, Any]:
        """Create a new customer order with customer name, item, quantity, and optional delivery address."""
        return store.create_order(
            customer_name=customer_name,
            item=item,
            quantity=quantity,
            delivery_address=delivery_address,
        )

    @tool("check_payment_status")
    def check_payment_status_tool(
        payment_id: Optional[str] = None,
        order_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Check the payment status using a payment ID (PAY-5001) or order ID (ORD-1001)."""
        return store.check_payment_status(payment_id=payment_id, order_id=order_id)

    @tool("register_complaint")
    def register_complaint_tool(
        customer_name: str,
        issue: str,
        order_id: Optional[str] = None,
        request_refund: bool = False,
    ) -> Dict[str, Any]:
        """Register a customer complaint with customer name, issue description, optional order ID, and refund flag."""
        return store.register_complaint(
            customer_name=customer_name,
            issue=issue,
            order_id=order_id,
            request_refund=request_refund,
        )

    return {
        "check_order_status": check_order_status_tool,
        "create_order": create_order_tool,
        "check_payment_status": check_payment_status_tool,
        "register_complaint": register_complaint_tool,
    }
