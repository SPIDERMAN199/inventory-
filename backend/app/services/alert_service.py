from datetime import datetime
from sqlalchemy.orm import Session
from app.models.alert import Alert
from app.models.product import Product
from app.models.inventory import Inventory
from app.models.warehouse import Warehouse

def evaluate_inventory_alert(db: Session, product_id: int, warehouse_id: int) -> None:
    """
    Evaluates inventory status for a given product and warehouse.
    Creates LOW_STOCK or OUT_OF_STOCK alerts if needed.
    Auto-resolves existing alerts if stock level returns to healthy level.
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    warehouse = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    inventory = db.query(Inventory).filter(
        Inventory.product_id == product_id,
        Inventory.warehouse_id == warehouse_id
    ).first()

    if not product or not warehouse or not inventory:
        return

    available_qty = inventory.available_quantity
    reorder_lvl = product.reorder_level

    # Active alert query
    active_alert = db.query(Alert).filter(
        Alert.product_id == product_id,
        Alert.warehouse_id == warehouse_id,
        Alert.status == "ACTIVE"
    ).first()

    if available_qty <= 0:
        target_type = "OUT_OF_STOCK"
        msg = f"Product '{product.name}' (SKU: {product.sku}) is OUT OF STOCK at {warehouse.name}."
    elif available_qty <= reorder_lvl:
        target_type = "LOW_STOCK"
        msg = f"Stock level ({available_qty} {product.unit}) is at or below reorder level ({reorder_lvl} {product.unit}) for '{product.name}' at {warehouse.name}."
    else:
        # Healthy stock level - resolve any active alert
        if active_alert:
            active_alert.status = "RESOLVED"
            active_alert.resolved_at = datetime.utcnow()
            db.add(active_alert)
            db.commit()
        return

    # Create or update alert
    if active_alert:
        if active_alert.alert_type != target_type:
            # Upgrade or update alert type
            active_alert.alert_type = target_type
            active_alert.message = msg
            db.add(active_alert)
            db.commit()
    else:
        # Create brand new alert
        new_alert = Alert(
            product_id=product_id,
            warehouse_id=warehouse_id,
            alert_type=target_type,
            message=msg,
            status="ACTIVE",
            created_at=datetime.utcnow()
        )
        db.add(new_alert)
        db.commit()
