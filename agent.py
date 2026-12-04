"""AI Operations Copilot agent (Step 4: Multilingual, WhatsApp Formatting & Error Handling)."""

import json
import logging
import os
from pathlib import Path
import re
from typing import Any, Dict, List, Optional, Tuple, Union

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from approval import ApprovalGate, PendingAction
from formatter import format_whatsapp_message
from intent_classifier import Intent, IntentClassifier
from language import (
    BhashiniClient,
    LanguageCode,
    detect_language,
    select_response_language,
)
from prompts import RESPONSE_PROMPT
from rag import BusinessKnowledgeBase
from tools import (
    DEFAULT_OPERATIONS_DATA_PATH,
    LocalBusinessStore,
    build_langchain_tools,
)

load_dotenv(override=True)

logger = logging.getLogger("ai_operations_copilot.agent")

_ORDER_ID_RE = re.compile(r"\b(ORD-\d+)\b", re.IGNORECASE)
_PAYMENT_ID_RE = re.compile(r"\b(PAY-\d+)\b", re.IGNORECASE)
_ORDER_STATUS_RE = re.compile(
    r"\b(status|track|where is|kahan|kab aayega|check order|order update)\b",
    re.IGNORECASE,
)
_PAYMENT_STATUS_RE = re.compile(
    r"\b(payment status|check payment|check my payment|transaction status|"
    r"payment received|paisa mila|paise mile|payment check|check kar lo)\b",
    re.IGNORECASE,
)
_REFUND_RE = re.compile(
    r"\b(refund|paisa wapas|paise wapas|money back)\b",
    re.IGNORECASE,
)
_GENERIC_COMPLAINT_RE = re.compile(
    r"^(i have a complaint|want to complain|complaint hai|shikayat hai|i want to file a complaint)[.!\s]*$",
    re.IGNORECASE,
)


def _extract_text(content: Any) -> str:
    """Extract plain text from a LangChain message content payload."""
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and "text" in item:
                parts.append(str(item["text"]))
            else:
                parts.append(str(item))
        return "\n".join(parts).strip()
    return str(content).strip()


def _to_langchain_history(history: Optional[List[Dict[str, str]]]) -> List[BaseMessage]:
    """Convert simple role/content dicts into LangChain message objects."""
    if not history:
        return []

    messages: List[BaseMessage] = []
    for entry in history:
        role = entry.get("role", "").lower()
        content = entry.get("content", "")
        if role in ("user", "human"):
            messages.append(HumanMessage(content=content))
        elif role in ("assistant", "ai"):
            messages.append(AIMessage(content=content))
    return messages


def _extract_customer_name(message: str) -> Optional[str]:
    """Extract customer name if explicitly provided in the message."""
    patterns = (
        r"(?:my name is|name is|customer(?: name)? is|naam)\s+([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)?)",
        r"(?:name|customer)\s*:\s*([A-Za-z][a-zA-Z]+(?:\s+[A-Za-z][a-zA-Z]+)?)",
        r"\bfor\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b",
    )
    for pattern in patterns:
        match = re.search(pattern, message)
        if match:
            candidate = match.group(1).strip(" .,!?")
            if candidate.lower() not in ("tomorrow", "today", "delivery", "pickup"):
                return candidate
    return None


def _extract_order_details(message: str) -> Tuple[Optional[str], Optional[int], str]:
    """Extract (item, quantity, delivery_address) from an order message."""
    qty_item_match = re.search(
        r"\b(\d+)\s*(?:kg|g|l|litre|litres|packet|packets|pack|packs|bag|bags|"
        r"box|boxes|bottle|bottles|piece|pieces|pcs)?\s*(?:of\s+)?"
        r"([a-zA-Z][a-zA-Z0-9\s\-]{1,45})",
        message,
        re.IGNORECASE,
    )
    quantity: Optional[int] = None
    item: Optional[str] = None
    if qty_item_match:
        quantity = int(qty_item_match.group(1))
        raw_item = qty_item_match.group(2)
        raw_item = re.split(
            r"\b(?:for|to|at|address|please|bhej do|bhejo|kar do|pack kar|my name|name)\b",
            raw_item,
            maxsplit=1,
            flags=re.IGNORECASE,
        )[0]
        item = raw_item.strip(" .,!?") or None

    addr_match = re.search(
        r"(?:address\s*:\s*|deliver(?:y)?\s+(?:to|at)\s+)([^.\n]+)",
        message,
        re.IGNORECASE,
    )
    delivery_address = addr_match.group(1).strip() if addr_match else ""
    return item, quantity, delivery_address


class OperationsCopilotAgent:
    """AI Operations Copilot with Gemini, Intent Classification, RAG, Tools, and Approval Gate."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.2,
        llm: Optional[Any] = None,
        classifier: Optional[IntentClassifier] = None,
        knowledge_base: Optional[BusinessKnowledgeBase] = None,
        data_dir: Union[str, Path] = "data",
        use_rag: bool = True,
        top_k: int = 3,
        store: Optional[LocalBusinessStore] = None,
        operations_data_path: Union[str, Path] = DEFAULT_OPERATIONS_DATA_PATH,
        approval_gate: Optional[ApprovalGate] = None,
        enable_tools: bool = True,
        bhashini_client: Optional[BhashiniClient] = None,
        whatsapp_formatting: bool = True,
        preferred_language: Optional[str] = None,
    ) -> None:
        load_dotenv(override=True)
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        self.model = (
            model or os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite"
        ).strip()
        self.temperature = temperature
        self.llm = llm

        if self.llm is None and self.api_key:
            self.llm = ChatGoogleGenerativeAI(
                model=self.model,
                google_api_key=self.api_key,
                temperature=self.temperature,
                max_output_tokens=512,
            )

        self.classifier = classifier or IntentClassifier(
            llm=self.llm,
            api_key=self.api_key,
            model=self.model,
            use_llm=self.llm is not None,
        )

        self.knowledge_base: Optional[BusinessKnowledgeBase] = knowledge_base
        if self.knowledge_base is None and use_rag and Path(data_dir).exists():
            self.knowledge_base = BusinessKnowledgeBase(
                data_dir=data_dir,
                api_key=self.api_key,
                top_k=top_k,
            )

        self.enable_tools = enable_tools
        self.store = store or LocalBusinessStore(data_path=operations_data_path)
        self.tools_map = build_langchain_tools(self.store)
        self.tools = list(self.tools_map.values())
        self.approval_gate = approval_gate or ApprovalGate()
        self.bhashini_client = bhashini_client or BhashiniClient()
        self.whatsapp_formatting = whatsapp_formatting
        self.preferred_language = preferred_language

    def classify_intent(self, message: str) -> Intent:
        """Classify a message into enquiry, order, payment, complaint, or general."""
        return self.classifier.classify(message)

    def _invoke_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Safely invoke a registered LangChain tool and return its structured result."""
        tool_fn = self.tools_map.get(tool_name)
        if tool_fn is None:
            logger.error("Requested unknown tool: %s", tool_name)
            return {"success": False, "error": f"Tool '{tool_name}' is not available."}
        try:
            result = tool_fn.invoke(arguments)
            if isinstance(result, dict):
                return result
            return {"success": True, "result": result}
        except Exception as exc:
            logger.exception("Tool '%s' raised an error: %s", tool_name, exc)
            return {"success": False, "error": f"Tool execution failed: {exc}"}

    def approve_action(self, action_id: str) -> Dict[str, Any]:
        """Approve a pending sensitive action and execute its underlying tool."""
        action = self.approval_gate.approve(action_id)
        tool_result = self._invoke_tool(action.tool_name, action.arguments)
        if not tool_result.get("success"):
            error_msg = tool_result.get("error", "Unknown error")
            return {
                "status": "failed",
                "action_id": action_id,
                "tool_used": action.tool_name,
                "tool_result": tool_result,
                "reply": f"Approved {action_id}, but the action failed: {error_msg}",
            }

        if action.tool_name == "create_order":
            order = tool_result["order"]
            reply = (
                f"Order {order['order_id']} confirmed for {order['customer_name']}: "
                f"{order['quantity']} x {order['item']} (status: {order['status']})."
            )
        elif action.tool_name == "register_complaint":
            complaint = tool_result["complaint"]
            reply = (
                f"Refund-linked complaint {complaint['complaint_id']} registered for "
                f"{complaint['customer_name']} (status: {complaint['status']})."
            )
        else:
            reply = f"Action {action_id} approved and completed."

        return {
            "status": "approved",
            "action_id": action_id,
            "tool_used": action.tool_name,
            "tool_result": tool_result,
            "reply": reply,
        }

    def reject_action(self, action_id: str) -> Dict[str, Any]:
        """Reject a pending sensitive action without executing any tool."""
        self.approval_gate.reject(action_id)
        return {
            "status": "rejected",
            "action_id": action_id,
            "reply": (
                f"Action {action_id} was rejected by the owner and was not executed."
            ),
        }

    def _handle_pending_approval(
        self,
        intent: Intent,
        action: PendingAction,
        sources: List[str],
    ) -> Dict[str, Any]:
        """Handle an approval-gated action via callback or return pending status."""
        if self.approval_gate.approval_callback is not None:
            approved = self.approval_gate.approval_callback(action)
            decision = (
                self.approve_action(action.action_id)
                if approved
                else self.reject_action(action.action_id)
            )
            decision["intent"] = intent
            decision["sources"] = sources
            decision["approval_required"] = False
            return decision

        return {
            "intent": intent,
            "reply": (
                f"Owner approval required ({action.action_id}): {action.summary}. "
                "This action has NOT been executed yet."
            ),
            "approval_required": True,
            "pending_action": action,
            "sources": sources,
        }

    def _maybe_run_intent_workflow(
        self,
        intent: Intent,
        message: str,
        sources: List[str],
    ) -> Tuple[Optional[Dict[str, Any]], Optional[str], Optional[Dict[str, Any]]]:
        """Select a tool or approval gate based on `intent`.

        Returns:
            (early_response, tool_name_used, tool_result)
        """
        if not self.enable_tools:
            return None, None, None

        order_match = _ORDER_ID_RE.search(message)
        payment_match = _PAYMENT_ID_RE.search(message)
        order_id = order_match.group(1).upper() if order_match else None
        payment_id = payment_match.group(1).upper() if payment_match else None

        if intent == "order":
            if order_id or _ORDER_STATUS_RE.search(message):
                if not order_id:
                    return (
                        {
                            "intent": intent,
                            "reply": "Please share your order ID (for example, ORD-1001) so I can check your order status.",
                            "missing_fields": ["order_id"],
                            "sources": sources,
                        },
                        None,
                        None,
                    )
                result = self._invoke_tool("check_order_status", {"order_id": order_id})
                return None, "check_order_status", result

            customer_name = _extract_customer_name(message)
            item, quantity, delivery_address = _extract_order_details(message)
            missing = []
            if not customer_name:
                missing.append("customer_name")
            if not item:
                missing.append("item")
            if not quantity:
                missing.append("quantity")

            if missing:
                readable = ", ".join(field.replace("_", " ") for field in missing)
                return (
                    {
                        "intent": intent,
                        "reply": f"To prepare your order, please share your {readable}.",
                        "missing_fields": missing,
                        "sources": sources,
                    },
                    None,
                    None,
                )

            args = {
                "customer_name": customer_name,
                "item": item,
                "quantity": quantity,
                "delivery_address": delivery_address,
            }
            action = self.approval_gate.request_approval(
                action_type="create_order",
                tool_name="create_order",
                arguments=args,
                summary=f"Create order for {customer_name}: {quantity} x {item}",
            )
            return self._handle_pending_approval(intent, action, sources), None, None

        if intent == "payment":
            if payment_id or order_id or _PAYMENT_STATUS_RE.search(message):
                if not payment_id and not order_id:
                    return (
                        {
                            "intent": intent,
                            "reply": "Please share your payment ID (for example, PAY-5001) or order ID (for example, ORD-1001) so I can check your payment status.",
                            "missing_fields": ["payment_id_or_order_id"],
                            "sources": sources,
                        },
                        None,
                        None,
                    )
                result = self._invoke_tool(
                    "check_payment_status",
                    {"payment_id": payment_id, "order_id": order_id},
                )
                return None, "check_payment_status", result

        if intent == "complaint":
            customer_name = _extract_customer_name(message)
            has_issue = not _GENERIC_COMPLAINT_RE.match(message.strip())
            missing = []
            if not customer_name:
                missing.append("customer_name")
            if not has_issue:
                missing.append("issue")

            if missing:
                readable = ", ".join(field.replace("_", " ") for field in missing)
                return (
                    {
                        "intent": intent,
                        "reply": f"I'm sorry to hear that. To register your complaint, please share your {readable}.",
                        "missing_fields": missing,
                        "sources": sources,
                    },
                    None,
                    None,
                )

            request_refund = bool(_REFUND_RE.search(message))
            args = {
                "customer_name": customer_name,
                "issue": message.strip(),
                "order_id": order_id,
                "request_refund": request_refund,
            }
            if request_refund:
                action = self.approval_gate.request_approval(
                    action_type="process_refund",
                    tool_name="register_complaint",
                    arguments=args,
                    summary=f"Register refund-requested complaint for {customer_name}",
                )
                return self._handle_pending_approval(intent, action, sources), None, None

            result = self._invoke_tool("register_complaint", args)
            return None, "register_complaint", result

        return None, None, None

    def respond(
        self,
        message: str,
        history: Optional[List[Dict[str, str]]] = None,
        preferred_language: Optional[str] = None,
        whatsapp_format: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Classify intent, detect language, retrieve RAG context, run tools, and format reply."""
        if self.llm is None:
            raise ValueError(
                "GOOGLE_API_KEY is required to generate responses. "
                "Add it to .env or pass api_key to OperationsCopilotAgent."
            )

        text = (message or "").strip()
        if not text:
            return {
                "intent": "general",
                "language": "en",
                "response_language": "en",
                "bhashini_used": False,
                "reply": format_whatsapp_message(
                    "Please send a message so I can help you.",
                    language="en",
                ),
                "sources": [],
            }

        detected_lang: LanguageCode = detect_language(text)
        response_lang: LanguageCode = select_response_language(
            detected_lang,
            preferred_language or self.preferred_language,
        )
        use_whatsapp = (
            self.whatsapp_formatting if whatsapp_format is None else whatsapp_format
        )

        working_text = text
        bhashini_used = False
        if detected_lang == "hi" and self.bhashini_client.is_configured:
            translation = self.bhashini_client.translate(
                text, source_lang="hi", target_lang="en"
            )
            working_text = translation.text
            bhashini_used = translation.used_bhashini

        intent = self.classify_intent(text)
        if intent == "general" and working_text != text:
            intent = self.classify_intent(working_text)

        retrieved_docs = []
        if self.knowledge_base is not None:
            try:
                retrieved_docs = self.knowledge_base.retrieve(working_text)
            except Exception as exc:
                logger.warning("RAG retrieval failed (%s); continuing without RAG.", type(exc).__name__)
                retrieved_docs = []

        sources = sorted(
            {
                str(doc.metadata.get("filename"))
                for doc in retrieved_docs
                if doc.metadata.get("filename")
            }
        )
        context = (
            self.knowledge_base.format_context(retrieved_docs)
            if self.knowledge_base is not None
            else "No business knowledge base loaded."
        )

        early_response, tool_used, tool_result = self._maybe_run_intent_workflow(
            intent=intent,
            message=working_text,
            sources=sources,
        )
        if early_response is not None:
            if use_whatsapp:
                early_response["reply"] = format_whatsapp_message(
                    early_response["reply"],
                    language=response_lang,
                )
            early_response["language"] = detected_lang
            early_response["response_language"] = response_lang
            early_response["bhashini_used"] = bhashini_used
            return early_response

        context = f"Response Language: {response_lang}\n\n{context}"
        if tool_result is not None:
            context = (
                f"{context}\n\nTool Execution Result ({tool_used}):\n"
                f"{json.dumps(tool_result, ensure_ascii=False)}"
            )

        try:
            chain = RESPONSE_PROMPT | self.llm
            response = chain.invoke(
                {
                    "intent": intent,
                    "context": context,
                    "history": _to_langchain_history(history),
                    "message": text,
                }
            )
        except Exception as exc:
            logger.error("Gemini API error: %s", type(exc).__name__)
            raise RuntimeError(
                f"Failed to generate response from Gemini API ({type(exc).__name__})."
            ) from exc

        reply = _extract_text(
            response.content if hasattr(response, "content") else response
        )
        if use_whatsapp:
            reply = format_whatsapp_message(reply, language=response_lang)

        payload: Dict[str, Any] = {
            "intent": intent,
            "language": detected_lang,
            "response_language": response_lang,
            "bhashini_used": bhashini_used,
            "reply": reply,
            "sources": sources,
        }
        if tool_used is not None:
            payload["tool_used"] = tool_used
            payload["tool_result"] = tool_result
        return payload


def main() -> None:
    """Run a simple interactive CLI session with human approval prompts."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    agent = OperationsCopilotAgent()
    history: List[Dict[str, str]] = []

    print(f"Using Gemini model: {agent.model}")
    if agent.knowledge_base is not None:
        print(
            f"RAG knowledge base loaded: {len(agent.knowledge_base.documents)} files, "
            f"{len(agent.knowledge_base.chunks)} chunks"
        )
    print("AI Operations Copilot (Step 4: Multilingual & WhatsApp) - Type 'exit' to quit.\n")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit"):
            print("Namaste! Have a great day.")
            break

        try:
            result = agent.respond(user_input, history=history)
        except ValueError as exc:
            print(f"Configuration error: {exc}")
            break
        except RuntimeError as exc:
            print(f"API error: {exc}\n")
            continue

        print(f"[intent: {result['intent']}]")
        print(f"Copilot: {result['reply']}\n")

        if result.get("approval_required") and result.get("pending_action") is not None:
            action: PendingAction = result["pending_action"]
            choice = input(f"Owner approval for {action.action_id}? (yes/no): ").strip().lower()
            decision = (
                agent.approve_action(action.action_id)
                if choice in ("y", "yes")
                else agent.reject_action(action.action_id)
            )
            print(f"Owner Decision: {decision['reply']}\n")

        history.append({"role": "user", "content": user_input})
        history.append({"role": "assistant", "content": result["reply"]})


if __name__ == "__main__":
    main()
