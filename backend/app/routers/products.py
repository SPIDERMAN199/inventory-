from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.user import User
from app.models.product import Product
from app.models.category import Category
from app.models.supplier import Supplier
from app.models.inventory import Inventory
from app.schemas.product import ProductOut, ProductCreate, ProductUpdate

router = APIRouter(prefix="/api/products", tags=["Products"])

@router.get("", response_model=List[ProductOut])
def list_products(
    search: Optional[str] = None,
    category_id: Optional[int] = None,
    supplier_id: Optional[int] = None,
    warehouse_id: Optional[int] = None,
    stock_status: Optional[str] = None, # IN_STOCK, LOW_STOCK, OUT_OF_STOCK
    status_filter: Optional[str] = Query(None, alias="status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Product).options(
        joinedload(Product.category),
        joinedload(Product.supplier)
    )

    if search:
        pattern = f"%{search}%"
        query = query.filter(
            (Product.name.ilike(pattern)) |
            (Product.sku.ilike(pattern)) |
            (Product.description.ilike(pattern))
        )

    if category_id:
        query = query.filter(Product.category_id == category_id)

    if supplier_id:
        query = query.filter(Product.supplier_id == supplier_id)

    if status_filter:
        query = query.filter(Product.status == status_filter)

    products = query.order_by(Product.id.desc()).offset(skip).limit(limit).all()

    out_list = []
    for prod in products:
        # Calculate stock quantities
        inv_query = db.query(Inventory).filter(Inventory.product_id == prod.id)
        if warehouse_id:
            inv_query = inv_query.filter(Inventory.warehouse_id == warehouse_id)
        
        inv_records = inv_query.all()
        tot_qty = sum(i.quantity for i in inv_records)
        avail_qty = sum(i.available_quantity for i in inv_records)

        if avail_qty <= 0:
            stk_status = "OUT_OF_STOCK"
        elif avail_qty <= prod.reorder_level:
            stk_status = "LOW_STOCK"
        else:
            stk_status = "IN_STOCK"

        if stock_status and stk_status != stock_status:
            continue

        p_out = ProductOut.model_validate(prod)
        p_out.total_quantity = tot_qty
        p_out.available_quantity = avail_qty
        p_out.stock_status = stk_status
        out_list.append(p_out)

    return out_list


@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    prod = db.query(Product).options(
        joinedload(Product.category),
        joinedload(Product.supplier)
    ).filter(Product.id == product_id).first()

    if not prod:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    inv_records = db.query(Inventory).filter(Inventory.product_id == prod.id).all()
    tot_qty = sum(i.quantity for i in inv_records)
    avail_qty = sum(i.available_quantity for i in inv_records)

    if avail_qty <= 0:
        stk_status = "OUT_OF_STOCK"
    elif avail_qty <= prod.reorder_level:
        stk_status = "LOW_STOCK"
    else:
        stk_status = "IN_STOCK"

    p_out = ProductOut.model_validate(prod)
    p_out.total_quantity = tot_qty
    p_out.available_quantity = avail_qty
    p_out.stock_status = stk_status
    return p_out


@router.post("", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(
    prod_in: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"]))
):
    existing_sku = db.query(Product).filter(Product.sku == prod_in.sku).first()
    if existing_sku:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Product with SKU '{prod_in.sku}' already exists")

    cat = db.query(Category).filter(Category.id == prod_in.category_id).first()
    if not cat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    supp = db.query(Supplier).filter(Supplier.id == prod_in.supplier_id).first()
    if not supp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")

    prod = Product(**prod_in.model_dump())
    db.add(prod)
    db.commit()
    db.refresh(prod)

    p_out = ProductOut.model_validate(prod)
    p_out.total_quantity = 0
    p_out.available_quantity = 0
    p_out.stock_status = "OUT_OF_STOCK"
    return p_out


@router.put("/{product_id}", response_model=ProductOut)
def update_product(
    product_id: int,
    prod_in: ProductUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"]))
):
    prod = db.query(Product).filter(Product.id == product_id).first()
    if not prod:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    if prod_in.sku and prod_in.sku != prod.sku:
        dup = db.query(Product).filter(Product.sku == prod_in.sku).first()
        if dup:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Product SKU '{prod_in.sku}' is already in use")

    if prod_in.category_id:
        cat = db.query(Category).filter(Category.id == prod_in.category_id).first()
        if not cat:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    if prod_in.supplier_id:
        supp = db.query(Supplier).filter(Supplier.id == prod_in.supplier_id).first()
        if not supp:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")

    data = prod_in.model_dump(exclude_unset=True)
    for field, val in data.items():
        setattr(prod, field, val)

    db.add(prod)
    db.commit()
    db.refresh(prod)

    inv_records = db.query(Inventory).filter(Inventory.product_id == prod.id).all()
    tot_qty = sum(i.quantity for i in inv_records)
    avail_qty = sum(i.available_quantity for i in inv_records)

    if avail_qty <= 0:
        stk_status = "OUT_OF_STOCK"
    elif avail_qty <= prod.reorder_level:
        stk_status = "LOW_STOCK"
    else:
        stk_status = "IN_STOCK"

    p_out = ProductOut.model_validate(prod)
    p_out.total_quantity = tot_qty
    p_out.available_quantity = avail_qty
    p_out.stock_status = stk_status
    return p_out


@router.delete("/{product_id}", response_model=ProductOut)
def deactivate_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"]))
):
    prod = db.query(Product).filter(Product.id == product_id).first()
    if not prod:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    prod.status = "INACTIVE"
    db.add(prod)
    db.commit()
    db.refresh(prod)

    inv_records = db.query(Inventory).filter(Inventory.product_id == prod.id).all()
    tot_qty = sum(i.quantity for i in inv_records)
    avail_qty = sum(i.available_quantity for i in inv_records)

    p_out = ProductOut.model_validate(prod)
    p_out.total_quantity = tot_qty
    p_out.available_quantity = avail_qty
    p_out.stock_status = "INACTIVE"
    return p_out
