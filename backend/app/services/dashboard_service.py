from datetime import datetime, date, timedelta
from sqlalchemy import func, case
from sqlalchemy.orm import Session
from app.models.product import Product
from app.models.supplier import Supplier
from app.models.warehouse import Warehouse
from app.models.inventory import Inventory
from app.models.category import Category
from app.models.transaction import Transaction
from app.models.alert import Alert

def get_dashboard_summary(db: Session) -> dict:
    total_products = db.query(func.count(Product.id)).filter(Product.status == "ACTIVE").scalar() or 0
    total_suppliers = db.query(func.count(Supplier.id)).filter(Supplier.status == "ACTIVE").scalar() or 0
    total_warehouses = db.query(func.count(Warehouse.id)).filter(Warehouse.status == "ACTIVE").scalar() or 0

    total_inventory_units = db.query(func.coalesce(func.sum(Inventory.quantity), 0)).scalar() or 0

    low_stock_count = db.query(func.count(Alert.id)).filter(
        Alert.alert_type == "LOW_STOCK", Alert.status == "ACTIVE"
    ).scalar() or 0

    out_of_stock_count = db.query(func.count(Alert.id)).filter(
        Alert.alert_type == "OUT_OF_STOCK", Alert.status == "ACTIVE"
    ).scalar() or 0

    today_start = datetime.combine(date.today(), datetime.min.time())
    today_transactions_count = db.query(func.count(Transaction.id)).filter(
        Transaction.transaction_date >= today_start
    ).scalar() or 0

    return {
        "total_products": total_products,
        "total_suppliers": total_suppliers,
        "total_warehouses": total_warehouses,
        "total_inventory_units": total_inventory_units,
        "low_stock_count": low_stock_count,
        "out_of_stock_count": out_of_stock_count,
        "today_transactions_count": today_transactions_count
    }


def get_inventory_by_category(db: Session) -> list:
    results = db.query(
        Category.id.label("category_id"),
        Category.name.label("category_name"),
        func.count(func.distinct(Product.id)).label("product_count"),
        func.coalesce(func.sum(Inventory.quantity), 0).label("total_stock")
    ).outerjoin(Product, Category.id == Product.category_id)\
     .outerjoin(Inventory, Product.id == Inventory.product_id)\
     .group_by(Category.id, Category.name).all()

    return [
        {
            "category_id": r.category_id,
            "category_name": r.category_name,
            "product_count": r.product_count,
            "total_stock": r.total_stock
        } for r in results
    ]


def get_stock_movement_stats(db: Session, days: int = 7) -> list:
    end_date = date.today()
    start_date = end_date - timedelta(days=days - 1)

    movement_map = { (start_date + timedelta(days=i)).strftime("%Y-%m-%d"): {"stock_in": 0, "stock_out": 0} for i in range(days) }

    txs = db.query(
        func.date(Transaction.transaction_date).label("tx_date"),
        Transaction.transaction_type,
        func.sum(func.abs(Transaction.quantity)).label("total_qty")
    ).filter(
        Transaction.transaction_date >= datetime.combine(start_date, datetime.min.time()),
        Transaction.transaction_type.in_(["STOCK_IN", "STOCK_OUT"])
    ).group_by(func.date(Transaction.transaction_date), Transaction.transaction_type).all()

    for tx in txs:
        raw_date = tx.tx_date
        if hasattr(raw_date, "strftime"):
            d_str = raw_date.strftime("%Y-%m-%d")
        else:
            d_str = str(raw_date).split(" ")[0].split("T")[0]

        if d_str in movement_map:
            if tx.transaction_type == "STOCK_IN":
                movement_map[d_str]["stock_in"] = int(tx.total_qty or 0)
            elif tx.transaction_type == "STOCK_OUT":
                movement_map[d_str]["stock_out"] = int(tx.total_qty or 0)

    return [
        {"date": d_str, "stock_in": data["stock_in"], "stock_out": data["stock_out"]}
        for d_str, data in movement_map.items()
    ]


def get_warehouse_statistics(db: Session) -> list:
    results = db.query(
        Warehouse.id.label("warehouse_id"),
        Warehouse.name.label("warehouse_name"),
        func.count(func.distinct(Inventory.product_id)).label("product_count"),
        func.coalesce(func.sum(Inventory.quantity), 0).label("total_stock")
    ).outerjoin(Inventory, Warehouse.id == Inventory.warehouse_id)\
     .filter(Warehouse.status == "ACTIVE")\
     .group_by(Warehouse.id, Warehouse.name).all()

    return [
        {
            "warehouse_id": r.warehouse_id,
            "warehouse_name": r.warehouse_name,
            "product_count": r.product_count,
            "total_stock": r.total_stock
        } for r in results
    ]


def get_low_stock_products_list(db: Session) -> list:
    active_alerts = db.query(Alert).filter(Alert.status == "ACTIVE").order_by(Alert.created_at.desc()).all()

    items = []
    for alert in active_alerts:
        inv = db.query(Inventory).filter(
            Inventory.product_id == alert.product_id,
            Inventory.warehouse_id == alert.warehouse_id
        ).first()
        prod = db.query(Product).filter(Product.id == alert.product_id).first()
        wh = db.query(Warehouse).filter(Warehouse.id == alert.warehouse_id).first()

        if inv and prod and wh:
            items.append({
                "product_id": prod.id,
                "product_sku": prod.sku,
                "product_name": prod.name,
                "warehouse_name": wh.name,
                "available_quantity": inv.available_quantity,
                "reorder_level": prod.reorder_level,
                "stock_status": alert.alert_type
            })
    return items
