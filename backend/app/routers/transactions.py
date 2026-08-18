from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.transaction import Transaction
from app.schemas.transaction import TransactionOut

router = APIRouter(prefix="/api/transactions", tags=["Transactions History"])

@router.get("", response_model=List[TransactionOut])
def list_transactions(
    product_id: Optional[int] = None,
    warehouse_id: Optional[int] = None,
    user_id: Optional[int] = None,
    transaction_type: Optional[str] = None, # STOCK_IN, STOCK_OUT, ADJUSTMENT, TRANSFER
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Transaction).options(
        joinedload(Transaction.product),
        joinedload(Transaction.warehouse),
        joinedload(Transaction.user)
    )

    if product_id:
        query = query.filter(Transaction.product_id == product_id)
    if warehouse_id:
        query = query.filter(Transaction.warehouse_id == warehouse_id)
    if user_id:
        query = query.filter(Transaction.user_id == user_id)
    if transaction_type:
        query = query.filter(Transaction.transaction_type == transaction_type)

    if start_date:
        try:
            s_dt = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(Transaction.transaction_date >= s_dt)
        except ValueError:
            pass

    if end_date:
        try:
            e_dt = datetime.strptime(end_date, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
            query = query.filter(Transaction.transaction_date <= e_dt)
        except ValueError:
            pass

    records = query.order_by(Transaction.transaction_date.desc()).offset(skip).limit(limit).all()

    out_list = []
    for tx in records:
        out = TransactionOut.model_validate(tx)
        out.product_name = tx.product.name if tx.product else None
        out.product_sku = tx.product.sku if tx.product else None
        out.warehouse_name = tx.warehouse.name if tx.warehouse else None
        out.user_name = tx.user.name if tx.user else None
        out_list.append(out)

    return out_list


@router.get("/{transaction_id}", response_model=TransactionOut)
def get_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tx = db.query(Transaction).options(
        joinedload(Transaction.product),
        joinedload(Transaction.warehouse),
        joinedload(Transaction.user)
    ).filter(Transaction.id == transaction_id).first()

    if not tx:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")

    out = TransactionOut.model_validate(tx)
    out.product_name = tx.product.name if tx.product else None
    out.product_sku = tx.product.sku if tx.product else None
    out.warehouse_name = tx.warehouse.name if tx.warehouse else None
    out.user_name = tx.user.name if tx.user else None
    return out
