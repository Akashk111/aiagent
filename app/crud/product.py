"""CRUD operations for product catalog and inventory."""

from __future__ import annotations

import uuid

from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.crud.audit import paginate_query, record_audit_log, snapshot_fields
from app.crud.exceptions import ConflictError, EntityNotFoundError
from app.models import AuditAction, Product
from app.schemas.product import ProductCreate, ProductUpdate

_PRODUCT_AUDIT_FIELDS = (
    "name",
    "sku",
    "hsn_code",
    "cost_price",
    "sale_price",
    "stock_qty",
    "reorder_level",
    "is_active",
)


def list_products(
    db: Session,
    *,
    user_id: uuid.UUID,
    low_stock: bool | None = None,
    is_active: bool | None = None,
    search: str | None = None,
    skip: int = 0,
    limit: int = 20,
) -> tuple[list[Product], int]:
    """List products for user_id with optional low-stock, active, and search filters."""
    stmt = select(Product).where(Product.user_id == user_id)
    if low_stock is True:
        stmt = stmt.where(Product.stock_qty <= Product.reorder_level)
    elif low_stock is False:
        stmt = stmt.where(Product.stock_qty > Product.reorder_level)
    if is_active is not None:
        stmt = stmt.where(Product.is_active == is_active)
    if search and search.strip():
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                Product.name.ilike(pattern),
                Product.sku.ilike(pattern),
                Product.hsn_code.ilike(pattern),
            )
        )
    stmt = stmt.order_by(Product.name.asc(), Product.sku.asc())
    return paginate_query(db, stmt, skip=skip, limit=limit)


def get_product(db: Session, *, user_id: uuid.UUID, product_id: uuid.UUID) -> Product:
    """Fetch a product owned by user_id or raise EntityNotFoundError."""
    product = db.scalar(
        select(Product).where(Product.id == product_id, Product.user_id == user_id)
    )
    if product is None:
        raise EntityNotFoundError("Product not found.")
    return product


def create_product(
    db: Session,
    *,
    user_id: uuid.UUID,
    product_in: ProductCreate,
) -> Product:
    """Create a product with unique SKU per user and record an audit log entry."""
    product = Product(
        user_id=user_id,
        name=product_in.name,
        sku=product_in.sku,
        hsn_code=product_in.hsn_code,
        cost_price=product_in.cost_price,
        sale_price=product_in.sale_price,
        stock_qty=product_in.stock_qty,
        reorder_level=product_in.reorder_level,
        is_active=product_in.is_active,
    )
    db.add(product)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError(
            f"A product with SKU '{product_in.sku}' already exists."
        ) from exc

    record_audit_log(
        db,
        table_name="products",
        record_id=product.id,
        action=AuditAction.CREATE,
        changed_by=user_id,
        new_value=snapshot_fields(product, _PRODUCT_AUDIT_FIELDS),
    )
    db.commit()
    db.refresh(product)
    return product


def update_product(
    db: Session,
    *,
    user_id: uuid.UUID,
    product_id: uuid.UUID,
    product_in: ProductUpdate,
) -> Product:
    """Update a product and record changed fields in audit_logs."""
    product = get_product(db, user_id=user_id, product_id=product_id)
    updates = product_in.model_dump(exclude_unset=True, exclude_none=True)
    if not updates:
        return product

    old_value: dict[str, object] = {}
    new_value: dict[str, object] = {}
    for field, value in updates.items():
        current = getattr(product, field)
        if current != value:
            old_value[field] = current
            new_value[field] = value
            setattr(product, field, value)

    if new_value:
        record_audit_log(
            db,
            table_name="products",
            record_id=product.id,
            action=AuditAction.UPDATE,
            changed_by=user_id,
            old_value=old_value,
            new_value=new_value,
        )
        try:
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            raise ConflictError(
                f"A product with SKU '{product.sku}' already exists."
            ) from exc
        db.refresh(product)

    return product


def delete_product(
    db: Session,
    *,
    user_id: uuid.UUID,
    product_id: uuid.UUID,
) -> None:
    """Delete a product unless referenced by existing orders."""
    product = get_product(db, user_id=user_id, product_id=product_id)
    old_snapshot = snapshot_fields(product, _PRODUCT_AUDIT_FIELDS)

    record_audit_log(
        db,
        table_name="products",
        record_id=product.id,
        action=AuditAction.DELETE,
        changed_by=user_id,
        old_value=old_snapshot,
    )
    db.delete(product)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError(
            "Cannot delete product referenced by existing orders; set is_active=false instead."
        ) from exc

