from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.user import User
from app.models.warehouse import Warehouse
from app.models.inventory import Inventory
from app.schemas.warehouse import WarehouseOut, WarehouseCreate, WarehouseUpdate

router = APIRouter(prefix="/api/warehouses", tags=["Warehouses"])

@router.get("", response_model=List[WarehouseOut])
def list_warehouses(
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Warehouse)

    if search:
        pattern = f"%{search}%"
        query = query.filter(
            (Warehouse.name.ilike(pattern)) |
            (Warehouse.location.ilike(pattern)) |
            (Warehouse.manager_name.ilike(pattern))
        )

    warehouses = query.order_by(Warehouse.name.asc()).all()

    out_list = []
    for wh in warehouses:
        prod_count = db.query(func.count(func.distinct(Inventory.product_id))).filter(Inventory.warehouse_id == wh.id).scalar() or 0
        total_stock = db.query(func.coalesce(func.sum(Inventory.quantity), 0)).filter(Inventory.warehouse_id == wh.id).scalar() or 0

        out = WarehouseOut.model_validate(wh)
        out.product_count = prod_count
        out.total_stock = total_stock
        out_list.append(out)

    return out_list


@router.get("/{warehouse_id}", response_model=WarehouseOut)
def get_warehouse(warehouse_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    wh = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not wh:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")

    prod_count = db.query(func.count(func.distinct(Inventory.product_id))).filter(Inventory.warehouse_id == wh.id).scalar() or 0
    total_stock = db.query(func.coalesce(func.sum(Inventory.quantity), 0)).filter(Inventory.warehouse_id == wh.id).scalar() or 0

    out = WarehouseOut.model_validate(wh)
    out.product_count = prod_count
    out.total_stock = total_stock
    return out


@router.post("", response_model=WarehouseOut, status_code=status.HTTP_201_CREATED)
def create_warehouse(
    wh_in: WarehouseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"]))
):
    wh = Warehouse(**wh_in.model_dump())
    db.add(wh)
    db.commit()
    db.refresh(wh)

    out = WarehouseOut.model_validate(wh)
    out.product_count = 0
    out.total_stock = 0
    return out


@router.put("/{warehouse_id}", response_model=WarehouseOut)
def update_warehouse(
    warehouse_id: int,
    wh_in: WarehouseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"]))
):
    wh = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not wh:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")

    data = wh_in.model_dump(exclude_unset=True)
    for field, val in data.items():
        setattr(wh, field, val)

    db.add(wh)
    db.commit()
    db.refresh(wh)

    prod_count = db.query(func.count(func.distinct(Inventory.product_id))).filter(Inventory.warehouse_id == wh.id).scalar() or 0
    total_stock = db.query(func.coalesce(func.sum(Inventory.quantity), 0)).filter(Inventory.warehouse_id == wh.id).scalar() or 0

    out = WarehouseOut.model_validate(wh)
    out.product_count = prod_count
    out.total_stock = total_stock
    return out


@router.delete("/{warehouse_id}", response_model=WarehouseOut)
def deactivate_warehouse(
    warehouse_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"]))
):
    wh = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not wh:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")

    wh.status = "INACTIVE"
    db.add(wh)
    db.commit()
    db.refresh(wh)

    prod_count = db.query(func.count(func.distinct(Inventory.product_id))).filter(Inventory.warehouse_id == wh.id).scalar() or 0
    total_stock = db.query(func.coalesce(func.sum(Inventory.quantity), 0)).filter(Inventory.warehouse_id == wh.id).scalar() or 0

    out = WarehouseOut.model_validate(wh)
    out.product_count = prod_count
    out.total_stock = total_stock
    return out
