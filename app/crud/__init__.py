"""CRUD package exports."""

from app.crud.audit import (
    get_record_audit_logs,
    list_audit_logs,
    normalize_record_type,
    record_audit_log,
)
from app.crud.exceptions import (
    BusinessRuleError,
    ConflictError,
    CRUDError,
    EntityNotFoundError,
)
from app.crud.lead import create_lead, delete_lead, get_lead, list_leads, update_lead
from app.crud.order import (
    approve_order,
    create_order,
    get_order,
    list_orders,
    reject_order,
    update_order_status,
)
from app.crud.product import (
    create_product,
    delete_product,
    get_product,
    list_products,
    update_product,
)
from app.crud.user import (
    create_user,
    get_or_create_user,
    get_user_by_id,
    get_user_by_whatsapp_id,
    update_user,
)

__all__ = [
    "BusinessRuleError",
    "CRUDError",
    "ConflictError",
    "EntityNotFoundError",
    "approve_order",
    "create_lead",
    "create_order",
    "create_product",
    "create_user",
    "delete_lead",
    "delete_product",
    "get_lead",
    "get_or_create_user",
    "get_order",
    "get_product",
    "get_record_audit_logs",
    "get_user_by_id",
    "get_user_by_whatsapp_id",
    "list_audit_logs",
    "list_leads",
    "list_orders",
    "list_products",
    "normalize_record_type",
    "record_audit_log",
    "reject_order",
    "update_lead",
    "update_order_status",
    "update_product",
    "update_user",
]
