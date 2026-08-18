from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.inventory import Inventory
from app.models.product import Product
from app.models.warehouse import Warehouse
from app.models.transaction import Transaction
from app.schemas.inventory import StockOperation, StockAdjustment, StockTransfer
from app.services.alert_service import evaluate_inventory_alert

def stock_in(db: Session, op: StockOperation, user_id: int) -> Inventory:
    product = db.query(Product).filter(Product.id == op.product_id).first()
    if not product or product.status != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found or inactive")

    warehouse = db.query(Warehouse).filter(Warehouse.id == op.warehouse_id).first()
    if not warehouse or warehouse.status != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found or inactive")

    inventory = db.query(Inventory).filter(
        Inventory.product_id == op.product_id,
        Inventory.warehouse_id == op.warehouse_id
    ).first()

    if not inventory:
        inventory = Inventory(
            product_id=op.product_id,
            warehouse_id=op.warehouse_id,
            quantity=op.quantity,
            reserved_quantity=0
        )
        db.add(inventory)
    else:
        inventory.quantity += op.quantity

    # Create Transaction record
    tx = Transaction(
        product_id=op.product_id,
        warehouse_id=op.warehouse_id,
        user_id=user_id,
        transaction_type="STOCK_IN",
        quantity=op.quantity,
        reference_number=op.reference_number,
        notes=op.notes or f"Stock-in of {op.quantity} units",
        transaction_date=datetime.utcnow()
    )
    db.add(tx)
    db.commit()
    db.refresh(inventory)

    # Evaluate alerts
    evaluate_inventory_alert(db, op.product_id, op.warehouse_id)
    return inventory


def stock_out(db: Session, op: StockOperation, user_id: int) -> Inventory:
    product = db.query(Product).filter(Product.id == op.product_id).first()
    if not product or product.status != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found or inactive")

    warehouse = db.query(Warehouse).filter(Warehouse.id == op.warehouse_id).first()
    if not warehouse or warehouse.status != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found or inactive")

    inventory = db.query(Inventory).filter(
        Inventory.product_id == op.product_id,
        Inventory.warehouse_id == op.warehouse_id
    ).first()

    if not inventory or inventory.available_quantity < op.quantity:
        avail = inventory.available_quantity if inventory else 0
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient available stock. Requested: {op.quantity}, Available: {avail}"
        )

    inventory.quantity -= op.quantity

    tx = Transaction(
        product_id=op.product_id,
        warehouse_id=op.warehouse_id,
        user_id=user_id,
        transaction_type="STOCK_OUT",
        quantity=op.quantity,
        reference_number=op.reference_number,
        notes=op.notes or f"Stock-out of {op.quantity} units",
        transaction_date=datetime.utcnow()
    )
    db.add(tx)
    db.commit()
    db.refresh(inventory)

    evaluate_inventory_alert(db, op.product_id, op.warehouse_id)
    return inventory


def adjust_stock(db: Session, adj: StockAdjustment, user_id: int) -> Inventory:
    product = db.query(Product).filter(Product.id == adj.product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    warehouse = db.query(Warehouse).filter(Warehouse.id == adj.warehouse_id).first()
    if not warehouse:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")

    inventory = db.query(Inventory).filter(
        Inventory.product_id == adj.product_id,
        Inventory.warehouse_id == adj.warehouse_id
    ).first()

    old_qty = inventory.quantity if inventory else 0
    qty_diff = adj.new_quantity - old_qty

    if not inventory:
        inventory = Inventory(
            product_id=adj.product_id,
            warehouse_id=adj.warehouse_id,
            quantity=adj.new_quantity,
            reserved_quantity=0
        )
        db.add(inventory)
    else:
        inventory.quantity = adj.new_quantity

    tx = Transaction(
        product_id=adj.product_id,
        warehouse_id=adj.warehouse_id,
        user_id=user_id,
        transaction_type="ADJUSTMENT",
        quantity=qty_diff,
        reference_number=adj.reference_number,
        notes=f"Stock adjustment from {old_qty} to {adj.new_quantity}. Reason: {adj.notes}",
        transaction_date=datetime.utcnow()
    )
    db.add(tx)
    db.commit()
    db.refresh(inventory)

    evaluate_inventory_alert(db, adj.product_id, adj.warehouse_id)
    return inventory


def transfer_stock(db: Session, tr: StockTransfer, user_id: int) -> dict:
    if tr.from_warehouse_id == tr.to_warehouse_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Source and destination warehouses must be different"
        )

    product = db.query(Product).filter(Product.id == tr.product_id).first()
    if not product or product.status != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found or inactive")

    from_wh = db.query(Warehouse).filter(Warehouse.id == tr.from_warehouse_id).first()
    to_wh = db.query(Warehouse).filter(Warehouse.id == tr.to_warehouse_id).first()

    if not from_wh or not to_wh or from_wh.status != "ACTIVE" or to_wh.status != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="One or both warehouses are invalid/inactive")

    from_inv = db.query(Inventory).filter(
        Inventory.product_id == tr.product_id,
        Inventory.warehouse_id == tr.from_warehouse_id
    ).first()

    if not from_inv or from_inv.available_quantity < tr.quantity:
        avail = from_inv.available_quantity if from_inv else 0
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient available stock at source warehouse '{from_wh.name}'. Requested: {tr.quantity}, Available: {avail}"
        )

    to_inv = db.query(Inventory).filter(
        Inventory.product_id == tr.product_id,
        Inventory.warehouse_id == tr.to_warehouse_id
    ).first()

    if not to_inv:
        to_inv = Inventory(
            product_id=tr.product_id,
            warehouse_id=tr.to_warehouse_id,
            quantity=0,
            reserved_quantity=0
        )
        db.add(to_inv)

    # Atomic stock modification
    from_inv.quantity -= tr.quantity
    to_inv.quantity += tr.quantity

    # Source Outgoing Transaction
    tx_out = Transaction(
        product_id=tr.product_id,
        warehouse_id=tr.from_warehouse_id,
        user_id=user_id,
        transaction_type="TRANSFER",
        quantity=-tr.quantity,
        reference_number=tr.reference_number,
        notes=f"Transfer OUT to {to_wh.name}. {tr.notes or ''}",
        transaction_date=datetime.utcnow()
    )
    # Destination Incoming Transaction
    tx_in = Transaction(
        product_id=tr.product_id,
        warehouse_id=tr.to_warehouse_id,
        user_id=user_id,
        transaction_type="TRANSFER",
        quantity=tr.quantity,
        reference_number=tr.reference_number,
        notes=f"Transfer IN from {from_wh.name}. {tr.notes or ''}",
        transaction_date=datetime.utcnow()
    )

    db.add(tx_out)
    db.add(tx_in)
    db.commit()

    # Re-evaluate alerts for both warehouses
    evaluate_inventory_alert(db, tr.product_id, tr.from_warehouse_id)
    evaluate_inventory_alert(db, tr.product_id, tr.to_warehouse_id)

    return {
        "message": f"Successfully transferred {tr.quantity} {product.unit} of {product.name} from {from_wh.name} to {to_wh.name}",
        "product_id": tr.product_id,
        "from_warehouse_id": tr.from_warehouse_id,
        "to_warehouse_id": tr.to_warehouse_id,
        "quantity": tr.quantity
    }
