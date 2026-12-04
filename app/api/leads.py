"""Leads management API endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.deps import PaginationParams, get_pagination_params
from app.core.database import get_db
from app.core.security import get_current_user, require_auth
from app.crud.lead import create_lead, delete_lead, get_lead, list_leads, update_lead
from app.models import LeadStage, User
from app.schemas.common import PaginatedResponse
from app.schemas.lead import LeadCreate, LeadResponse, LeadUpdate

router = APIRouter(prefix="/leads", tags=["Leads"])


@router.get(
    "",
    response_model=PaginatedResponse[LeadResponse],
    summary="List leads",
    description="Return a paginated list of WhatsApp customer leads for the authenticated business, with optional stage and keyword filters.",
)
@require_auth
def list_my_leads(
    stage: LeadStage | None = Query(default=None, description="Filter by sales funnel stage."),
    search: str | None = Query(default=None, max_length=100, description="Search customer name, WhatsApp number, or product interest."),
    pagination: PaginationParams = Depends(get_pagination_params),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse[LeadResponse]:
    items, total = list_leads(
        db,
        user_id=current_user.id,
        stage=stage,
        search=search,
        skip=pagination.skip,
        limit=pagination.limit,
    )
    return PaginatedResponse.create(
        items=[LeadResponse.model_validate(item) for item in items],
        total=total,
        skip=pagination.skip,
        limit=pagination.limit,
    )


@router.get(
    "/{lead_id}",
    response_model=LeadResponse,
    summary="Get lead details",
    description="Retrieve a single customer lead owned by the authenticated business.",
    responses={404: {"description": "Lead not found."}},
)
@require_auth
def get_my_lead(
    lead_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> LeadResponse:
    lead = get_lead(db, user_id=current_user.id, lead_id=lead_id)
    return LeadResponse.model_validate(lead)


@router.post(
    "",
    response_model=LeadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a lead",
    description="Create a new WhatsApp customer lead and log the creation in audit_logs.",
)
@require_auth
def create_my_lead(
    payload: LeadCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> LeadResponse:
    lead = create_lead(db, user_id=current_user.id, lead_in=payload)
    return LeadResponse.model_validate(lead)


@router.put(
    "/{lead_id}",
    response_model=LeadResponse,
    summary="Update a lead",
    description="Update an existing lead's contact details, interest, or funnel stage.",
    responses={404: {"description": "Lead not found."}},
)
@require_auth
def update_my_lead(
    lead_id: uuid.UUID,
    payload: LeadUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> LeadResponse:
    lead = update_lead(db, user_id=current_user.id, lead_id=lead_id, lead_in=payload)
    return LeadResponse.model_validate(lead)


@router.delete(
    "/{lead_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a lead",
    description="Delete a lead if it has no associated orders.",
    responses={
        404: {"description": "Lead not found."},
        409: {"description": "Lead has existing orders and cannot be deleted."},
    },
)
@require_auth
def delete_my_lead(
    lead_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    delete_lead(db, user_id=current_user.id, lead_id=lead_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

