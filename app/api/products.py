"""Products and inventory API endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.deps import PaginationParams, get_pagination_params
from app.core.database import get_db
from app.core.security import get_current_user, require_auth
from app.crud.product import (
    create_product,
    delete_product,
    get_product,
    list_products,
    update_product,
)
from app.models import User
from app.schemas.common import PaginatedResponse
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate

router = APIRouter(prefix="/products", tags=["Products"])


@router.get(
    "",
    response_model=PaginatedResponse[ProductResponse],
    summary="List products",
    description="Return a paginated product catalog for the authenticated business, supporting low-stock (`stock_qty <= reorder_level`), active-status, and keyword filters.",
)
@require_auth
def list_my_products(
    low_stock: bool | None = Query(default=None, description="When true, return only items at or below reorder_level."),
    is_active: bool | None = Query(default=None, description="Filter by active catalog status."),
    search: str | None = Query(default=None, max_length=100, description="Search product name, SKU, or HSN code."),
    pagination: PaginationParams = Depends(get_pagination_params),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse[ProductResponse]:
    items, total = list_products(
        db,
        user_id=current_user.id,
        low_stock=low_stock,
        is_active=is_active,
        search=search,
        skip=pagination.skip,
        limit=pagination.limit,
    )
    return PaginatedResponse.create(
        items=[ProductResponse.model_validate(item) for item in items],
        total=total,
        skip=pagination.skip,
        limit=pagination.limit,
    )


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Get product details",
    description="Retrieve a single catalog product owned by the authenticated business.",
    responses={404: {"description": "Product not found."}},
)
@require_auth
def get_my_product(
    product_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProductResponse:
    product = get_product(db, user_id=current_user.id, product_id=product_id)
    return ProductResponse.model_validate(product)


@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a product",
    description="Add a new product with GST HSN code, pricing, and stock thresholds.",
    responses={409: {"description": "Duplicate SKU for this business."}},
)
@require_auth
def create_my_product(
    payload: ProductCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProductResponse:
    product = create_product(db, user_id=current_user.id, product_in=payload)
    return ProductResponse.model_validate(product)


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Update a product",
    description="Update product metadata, GST HSN code, pricing, or stock quantities.",
    responses={
        404: {"description": "Product not found."},
        409: {"description": "Duplicate SKU for this business."},
    },
)
@require_auth
def update_my_product(
    product_id: uuid.UUID,
    payload: ProductUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProductResponse:
    product = update_product(
        db,
        user_id=current_user.id,
        product_id=product_id,
        product_in=payload,
    )
    return ProductResponse.model_validate(product)


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a product",
    description="Delete a product if it is not referenced by any order.",
    responses={
        404: {"description": "Product not found."},
        409: {"description": "Product is referenced by existing orders."},
    },
)
@require_auth
def delete_my_product(
    product_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    delete_product(db, user_id=current_user.id, product_id=product_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

