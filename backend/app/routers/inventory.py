from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.user import User
from app.models.inventory import Inventory
from app.schemas.inventory import (
    InventoryOut, StockOperation, StockAdjustment, StockTransfer
)
from app.services.inventory_service import (
    stock_in, stock_out, adjust_stock, transfer_stock
)

router = APIRouter(prefix="/api/inventory", tags=["Inventory Operations"])

@router.get("", response_model=List[InventoryOut])
def list_inventory(
    product_id: Optional[int] = None,
    warehouse_id: Optional[int] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Inventory).options(
        joinedload(Inventory.product),
        joinedload(Inventory.warehouse)
    )

    if product_id:
        query = query.filter(Inventory.product_id == product_id)
    if warehouse_id:
        query = query.filter(Inventory.warehouse_id == warehouse_id)

    records = query.all()
    out_list = []

    for inv in records:
        if search:
            pattern = search.lower()
            p_name = (inv.product.name if inv.product else "").lower()
            p_sku = (inv.product.sku if inv.product else "").lower()
            w_name = (inv.warehouse.name if inv.warehouse else "").lower()
            if pattern not in p_name and pattern not in p_sku and pattern not in w_name:
                continue

        out = InventoryOut.model_validate(inv)
        out.product_name = inv.product.name if inv.product else None
        out.product_sku = inv.product.sku if inv.product else None
        out.warehouse_name = inv.warehouse.name if inv.warehouse else None
        out_list.append(out)

    return out_list


@router.get("/{inventory_id}", response_model=InventoryOut)
def get_inventory_item(
    inventory_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    inv = db.query(Inventory).options(
        joinedload(Inventory.product),
        joinedload(Inventory.warehouse)
    ).filter(Inventory.id == inventory_id).first()

    if not inv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inventory record not found")

    out = InventoryOut.model_validate(inv)
    out.product_name = inv.product.name if inv.product else None
    out.product_sku = inv.product.sku if inv.product else None
    out.warehouse_name = inv.warehouse.name if inv.warehouse else None
    return out


@router.post("/stock-in", response_model=InventoryOut, status_code=status.HTTP_200_OK)
def perform_stock_in(
    op: StockOperation,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager", "staff"]))
):
    inv = stock_in(db, op, user_id=current_user.id)
    out = InventoryOut.model_validate(inv)
    out.product_name = inv.product.name if inv.product else None
    out.product_sku = inv.product.sku if inv.product else None
    out.warehouse_name = inv.warehouse.name if inv.warehouse else None
    return out


@router.post("/stock-out", response_model=InventoryOut, status_code=status.HTTP_200_OK)
def perform_stock_out(
    op: StockOperation,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager", "staff"]))
):
    inv = stock_out(db, op, user_id=current_user.id)
    out = InventoryOut.model_validate(inv)
    out.product_name = inv.product.name if inv.product else None
    out.product_sku = inv.product.sku if inv.product else None
    out.warehouse_name = inv.warehouse.name if inv.warehouse else None
    return out


@router.post("/adjust", response_model=InventoryOut, status_code=status.HTTP_200_OK)
def perform_stock_adjustment(
    adj: StockAdjustment,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"]))
):
    inv = adjust_stock(db, adj, user_id=current_user.id)
    out = InventoryOut.model_validate(inv)
    out.product_name = inv.product.name if inv.product else None
    out.product_sku = inv.product.sku if inv.product else None
    out.warehouse_name = inv.warehouse.name if inv.warehouse else None
    return out


@router.post("/transfer", status_code=status.HTTP_200_OK)
def perform_stock_transfer(
    tr: StockTransfer,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager", "staff"]))
):
    return transfer_stock(db, tr, user_id=current_user.id)
