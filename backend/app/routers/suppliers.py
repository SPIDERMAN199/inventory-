from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.user import User
from app.models.supplier import Supplier
from app.models.product import Product
from app.schemas.supplier import SupplierOut, SupplierCreate, SupplierUpdate

router = APIRouter(prefix="/api/suppliers", tags=["Suppliers"])

@router.get("", response_model=List[SupplierOut])
def list_suppliers(
    search: Optional[str] = None,
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(
        Supplier,
        func.count(Product.id).label("product_count")
    ).outerjoin(Product, Supplier.id == Product.supplier_id)

    if search:
        pattern = f"%{search}%"
        query = query.filter(
            (Supplier.name.ilike(pattern)) |
            (Supplier.contact_person.ilike(pattern)) |
            (Supplier.email.ilike(pattern))
        )
    if status_filter:
        query = query.filter(Supplier.status == status_filter)

    results = query.group_by(Supplier.id).order_by(Supplier.name.asc()).all()

    out_list = []
    for supp, count in results:
        supp_out = SupplierOut.model_validate(supp)
        supp_out.product_count = count
        out_list.append(supp_out)
    return out_list


@router.get("/{supplier_id}", response_model=SupplierOut)
def get_supplier(supplier_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    supp = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
    count = db.query(func.count(Product.id)).filter(Product.supplier_id == supplier_id).scalar() or 0
    out = SupplierOut.model_validate(supp)
    out.product_count = count
    return out


@router.post("", response_model=SupplierOut, status_code=status.HTTP_201_CREATED)
def create_supplier(
    supp_in: SupplierCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"]))
):
    supp = Supplier(**supp_in.model_dump())
    db.add(supp)
    db.commit()
    db.refresh(supp)
    out = SupplierOut.model_validate(supp)
    out.product_count = 0
    return out


@router.put("/{supplier_id}", response_model=SupplierOut)
def update_supplier(
    supplier_id: int,
    supp_in: SupplierUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"]))
):
    supp = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")

    data = supp_in.model_dump(exclude_unset=True)
    for field, val in data.items():
        setattr(supp, field, val)

    db.add(supp)
    db.commit()
    db.refresh(supp)
    count = db.query(func.count(Product.id)).filter(Product.supplier_id == supplier_id).scalar() or 0
    out = SupplierOut.model_validate(supp)
    out.product_count = count
    return out


@router.delete("/{supplier_id}", response_model=SupplierOut)
def deactivate_supplier(
    supplier_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"]))
):
    supp = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")

    supp.status = "INACTIVE"
    db.add(supp)
    db.commit()
    db.refresh(supp)
    count = db.query(func.count(Product.id)).filter(Product.supplier_id == supplier_id).scalar() or 0
    out = SupplierOut.model_validate(supp)
    out.product_count = count
    return out
