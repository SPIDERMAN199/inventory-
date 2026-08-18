from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.user import User
from app.models.alert import Alert
from app.schemas.alert import AlertOut

router = APIRouter(prefix="/api/alerts", tags=["Inventory Alerts"])

@router.get("", response_model=List[AlertOut])
def list_alerts(
    status_filter: Optional[str] = Query(None, alias="status"),
    alert_type: Optional[str] = None,
    product_id: Optional[int] = None,
    warehouse_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Alert).options(
        joinedload(Alert.product),
        joinedload(Alert.warehouse)
    )

    if status_filter:
        query = query.filter(Alert.status == status_filter)
    if alert_type:
        query = query.filter(Alert.alert_type == alert_type)
    if product_id:
        query = query.filter(Alert.product_id == product_id)
    if warehouse_id:
        query = query.filter(Alert.warehouse_id == warehouse_id)

    alerts = query.order_by(Alert.id.desc()).all()

    out_list = []
    for a in alerts:
        out = AlertOut.model_validate(a)
        out.product_name = a.product.name if a.product else None
        out.product_sku = a.product.sku if a.product else None
        out.warehouse_name = a.warehouse.name if a.warehouse else None
        out_list.append(out)

    return out_list


@router.get("/{alert_id}", response_model=AlertOut)
def get_alert(alert_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    a = db.query(Alert).options(
        joinedload(Alert.product),
        joinedload(Alert.warehouse)
    ).filter(Alert.id == alert_id).first()

    if not a:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")

    out = AlertOut.model_validate(a)
    out.product_name = a.product.name if a.product else None
    out.product_sku = a.product.sku if a.product else None
    out.warehouse_name = a.warehouse.name if a.warehouse else None
    return out


@router.put("/{alert_id}/resolve", response_model=AlertOut)
def resolve_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"]))
):
    a = db.query(Alert).options(
        joinedload(Alert.product),
        joinedload(Alert.warehouse)
    ).filter(Alert.id == alert_id).first()

    if not a:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")

    a.status = "RESOLVED"
    a.resolved_at = datetime.utcnow()
    db.add(a)
    db.commit()
    db.refresh(a)

    out = AlertOut.model_validate(a)
    out.product_name = a.product.name if a.product else None
    out.product_sku = a.product.sku if a.product else None
    out.warehouse_name = a.warehouse.name if a.warehouse else None
    return out
