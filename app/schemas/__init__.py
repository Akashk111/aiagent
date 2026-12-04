"""Pydantic schema exports."""

from app.schemas.analytics import (
    AnalyticsSummaryResponse,
    PaymentStatusBreakdownResponse,
    PaymentStatusSlice,
    SalesTrendPoint,
    SalesTrendResponse,
    TopProductItem,
    TopProductsResponse,
)
from app.schemas.approval import (
    ApprovalActionRequest,
    ApprovalActionResponse,
    PendingApprovalItem,
)
from app.schemas.audit import AuditLogResponse
from app.schemas.auth import (
    SendOTPRequest,
    SendOTPResponse,
    TokenPayload,
    TokenResponse,
    VerifyOTPRequest,
)
from app.schemas.common import (
    ErrorResponse,
    FieldErrorDetail,
    HealthResponse,
    MessageResponse,
    PaginatedResponse,
    ValidationErrorResponse,
)
from app.schemas.lead import LeadCreate, LeadResponse, LeadUpdate
from app.schemas.order import (
    OrderCreate,
    OrderRejectRequest,
    OrderResponse,
    OrderStatusUpdate,
)
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate
from app.schemas.token import (
    LoginRequest,
    LoginResponse,
    LogoutRequest,
    LogoutResponse,
    Token,
    TokenData,
)
from app.schemas.user import UserCreate, UserRegister, UserResponse, UserUpdateRequest
from app.schemas.webhook import (
    ProcessedWhatsAppMessage,
    RazorpayWebhookPayload,
    RazorpayWebhookResponse,
    WhatsAppWebhookPayload,
    WhatsAppWebhookResponse,
)

__all__ = [
    "AnalyticsSummaryResponse",
    "ApprovalActionRequest",
    "ApprovalActionResponse",
    "AuditLogResponse",
    "ErrorResponse",
    "FieldErrorDetail",
    "HealthResponse",
    "LeadCreate",
    "LeadResponse",
    "LeadUpdate",
    "LoginRequest",
    "LoginResponse",
    "LogoutRequest",
    "LogoutResponse",
    "MessageResponse",
    "OrderCreate",
    "OrderRejectRequest",
    "OrderResponse",
    "OrderStatusUpdate",
    "PaginatedResponse",
    "PaymentStatusBreakdownResponse",
    "PaymentStatusSlice",
    "PendingApprovalItem",
    "ProcessedWhatsAppMessage",
    "ProductCreate",
    "ProductResponse",
    "ProductUpdate",
    "RazorpayWebhookPayload",
    "RazorpayWebhookResponse",
    "SalesTrendPoint",
    "SalesTrendResponse",
    "SendOTPRequest",
    "SendOTPResponse",
    "Token",
    "TokenData",
    "TokenPayload",
    "TokenResponse",
    "TopProductItem",
    "TopProductsResponse",
    "UserCreate",
    "UserRegister",
    "UserResponse",
    "UserUpdateRequest",
    "ValidationErrorResponse",
    "VerifyOTPRequest",
    "WhatsAppWebhookPayload",
    "WhatsAppWebhookResponse",
]
