from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.dashboard import (
    DashboardSummary, CategoryDistribution, StockMovementPoint,
    WarehouseStat, LowStockProductItem
)
from app.services.dashboard_service import (
    get_dashboard_summary, get_inventory_by_category,
    get_stock_movement_stats, get_warehouse_statistics,
    get_low_stock_products_list
)

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard Statistics"])

@router.get("/summary", response_model=DashboardSummary)
def read_dashboard_summary(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_dashboard_summary(db)


@router.get("/inventory-by-category", response_model=List[CategoryDistribution])
def read_inventory_by_category(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_inventory_by_category(db)


@router.get("/stock-movement", response_model=List[StockMovementPoint])
def read_stock_movement(
    days: int = Query(7, ge=1, le=90),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_stock_movement_stats(db, days=days)


@router.get("/warehouse-statistics", response_model=List[WarehouseStat])
def read_warehouse_statistics(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_warehouse_statistics(db)


@router.get("/low-stock", response_model=List[LowStockProductItem])
def read_low_stock_products(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_low_stock_products_list(db)
