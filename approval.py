"""Human approval gate for sensitive business actions (Step 3)."""

from dataclasses import dataclass, field
import logging
from typing import Any, Callable, Dict, Optional

logger = logging.getLogger("ai_operations_copilot.approval")

SENSITIVE_ACTIONS = frozenset({"create_order", "process_refund"})


@dataclass
class PendingAction:
    """Represents a sensitive action awaiting explicit human approval."""

    action_id: str
    action_type: str
    tool_name: str
    arguments: Dict[str, Any]
    summary: str
    status: str = "pending"
    metadata: Dict[str, Any] = field(default_factory=dict)


class ApprovalGate:
    """Manages human-in-the-loop approval before sensitive operations execute."""

    def __init__(
        self,
        approval_callback: Optional[Callable[[PendingAction], bool]] = None,
    ) -> None:
        self._counter = 1000
        self.pending_actions: Dict[str, PendingAction] = {}
        self.approval_callback = approval_callback

    def requires_approval(self, action_type: str) -> bool:
        """Return True if `action_type` must be approved by a human first."""
        return action_type in SENSITIVE_ACTIONS

    def request_approval(
        self,
        action_type: str,
        tool_name: str,
        arguments: Dict[str, Any],
        summary: str,
    ) -> PendingAction:
        """Create and store a pending approval request."""
        self._counter += 1
        action_id = f"APR-{self._counter}"
        action = PendingAction(
            action_id=action_id,
            action_type=action_type,
            tool_name=tool_name,
            arguments=dict(arguments),
            summary=summary,
        )
        self.pending_actions[action_id] = action
        logger.info(
            "Approval requested: action_id=%s type=%s tool=%s",
            action_id,
            action_type,
            tool_name,
        )
        return action

    def get_action(self, action_id: str) -> Optional[PendingAction]:
        """Look up a pending or decided action by ID."""
        return self.pending_actions.get(action_id)

    def approve(self, action_id: str) -> PendingAction:
        """Mark `action_id` as approved."""
        action = self.pending_actions.get(action_id)
        if action is None:
            raise KeyError(f"Approval request '{action_id}' not found.")
        if action.status != "pending":
            raise ValueError(
                f"Approval request '{action_id}' is already '{action.status}'."
            )
        action.status = "approved"
        logger.info("Approval granted: action_id=%s", action_id)
        return action

    def reject(self, action_id: str) -> PendingAction:
        """Mark `action_id` as rejected."""
        action = self.pending_actions.get(action_id)
        if action is None:
            raise KeyError(f"Approval request '{action_id}' not found.")
        if action.status != "pending":
            raise ValueError(
                f"Approval request '{action_id}' is already '{action.status}'."
            )
        action.status = "rejected"
        logger.info("Approval rejected: action_id=%s", action_id)
        return action
