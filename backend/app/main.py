import os
import logging
from datetime import datetime, date, timedelta
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import engine, Base, SessionLocal
from app.routers import (
    auth_router, users_router, categories_router, suppliers_router,
    warehouses_router, products_router, inventory_router,
    transactions_router, alerts_router, dashboard_router
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("smart_inventory")

def seed_initial_sqlite_data(db):
    from app.models.user import User
    from app.models.category import Category
    from app.models.supplier import Supplier
    from app.models.warehouse import Warehouse
    from app.models.product import Product
    from app.models.inventory import Inventory
    from app.models.transaction import Transaction
    from app.models.alert import Alert

    if db.query(User).first() is not None:
        return

    logger.info("Seeding initial demo data into database...")

    # Users
    admin_user = User(
        id=1, name="System Administrator", email="admin@example.com",
        password_hash="$2b$12$VV45LnxqEg9pQVDcCZDSIe3voeMCa4JxFg5uMw/Nchh93rQHnEMu.", role="admin", is_active=True
    )
    manager_user = User(
        id=2, name="Inventory Manager", email="manager@example.com",
        password_hash="$2b$12$6MGEo90mUoh.njhHDK47dObXWLehHUFR7uclKpH1k0Qv.i7QwGtCK", role="manager", is_active=True
    )
    staff_user = User(
        id=3, name="Warehouse Staff", email="staff@example.com",
        password_hash="$2b$12$mEaNIRknMY6eEi8kLFQoRudM5FTkU3IvCVL/LbGYVa3QxfzQOIA3m", role="staff", is_active=True
    )
    db.add_all([admin_user, manager_user, staff_user])
    db.commit()

    # Categories
    cats = [
        Category(id=1, name="Electronics", description="Consumer electronics, laptops, monitors and IT gadgets"),
        Category(id=2, name="Office Supplies", description="Paper, stationery, desk organizers, and printing materials"),
        Category(id=3, name="Furniture", description="Ergonomic chairs, standing desks, conference tables and cabinets"),
        Category(id=4, name="Networking", description="Routers, switches, patch cables and enterprise server gear"),
        Category(id=5, name="Accessories", description="Keyboards, mice, docks, webcams, and cables"),
    ]
    db.add_all(cats)
    db.commit()

    # Suppliers
    supps = [
        Supplier(id=1, name="TechWorld Logistics Inc", contact_person="Sarah Jenkins", email="contact@techworld.com", phone="+1 (555) 234-5678", address="100 Silicon Way, San Jose, CA 95134", status="ACTIVE"),
        Supplier(id=2, name="Global Office Supplies Co", contact_person="Michael Chang", email="sales@globaloffice.com", phone="+1 (555) 876-5432", address="450 Commercial Ave, Chicago, IL 60607", status="ACTIVE"),
        Supplier(id=3, name="Apex Furniture Ltd", contact_person="Robert Vance", email="support@apexfurniture.com", phone="+1 (555) 345-6789", address="789 Industrial Blvd, Grand Rapids, MI 49503", status="ACTIVE"),
        Supplier(id=4, name="CyberGear Solutions", contact_person="Emily Watson", email="orders@cybergear.io", phone="+1 (555) 901-2345", address="320 Tech Plaza, Austin, TX 78701", status="ACTIVE"),
        Supplier(id=5, name="Prime Distribution Network", contact_person="David Miller", email="info@primedist.com", phone="+1 (555) 654-3210", address="120 Logistics Way, Atlanta, GA 30301", status="ACTIVE"),
    ]
    db.add_all(supps)
    db.commit()

    # Warehouses
    whs = [
        Warehouse(id=1, name="Central Warehouse NY", location="100 Logistics Blvd, Newark, NJ 07102", manager_name="James Wilson", contact_number="+1 (555) 111-2233", status="ACTIVE"),
        Warehouse(id=2, name="West Coast Hub LA", location="850 Harbor Ave, Long Beach, CA 90802", manager_name="Elena Rostova", contact_number="+1 (555) 444-5566", status="ACTIVE"),
        Warehouse(id=3, name="Midwest Center Chicago", location="500 Cargo Rd, Elgin, IL 60123", manager_name="Marcus Thorne", contact_number="+1 (555) 777-8899", status="ACTIVE"),
    ]
    db.add_all(whs)
    db.commit()

    # Products
    prods = [
        Product(id=1, sku="PROD-1001", name='Dell UltraSharp 27" 4K Monitor', description='27-inch 4K UHD IPS USB-C Monitor', category_id=1, supplier_id=1, unit_price=450.00, reorder_level=15, unit="units", status="ACTIVE"),
        Product(id=2, sku="PROD-1002", name="Logitech MX Master 3S Mouse", description="Wireless Performance Mouse 8K DPI", category_id=5, supplier_id=4, unit_price=99.99, reorder_level=25, unit="units", status="ACTIVE"),
        Product(id=3, sku="PROD-1003", name="Ergonomic Mesh Office Chair", description="Breathable Mesh Chair with Lumbar Support", category_id=3, supplier_id=3, unit_price=280.00, reorder_level=10, unit="units", status="ACTIVE"),
        Product(id=4, sku="PROD-1004", name="Cisco Catalyst 24-Port Switch", description="Managed Enterprise Gigabit PoE Switch", category_id=4, supplier_id=1, unit_price=750.00, reorder_level=5, unit="units", status="ACTIVE"),
        Product(id=5, sku="PROD-1005", name="Premium Recycled Copy Paper Box", description="Case of 10 Reams 8.5x11 Copy Paper", category_id=2, supplier_id=2, unit_price=45.00, reorder_level=30, unit="boxes", status="ACTIVE"),
        Product(id=6, sku="PROD-1006", name='MacBook Pro 16" M3 Max', description="Apple Laptop 36GB RAM, 1TB SSD", category_id=1, supplier_id=1, unit_price=2499.00, reorder_level=8, unit="units", status="ACTIVE"),
        Product(id=7, sku="PROD-1007", name="Electric Standing Desk 60x30", description="Dual-Motor Height Adjustable Desk", category_id=3, supplier_id=3, unit_price=420.00, reorder_level=12, unit="units", status="ACTIVE"),
        Product(id=8, sku="PROD-1008", name="Anker USB-C 10-in-1 Hub", description="Multi-Port Adapter with HDMI & Ethernet", category_id=5, supplier_id=4, unit_price=65.00, reorder_level=20, unit="units", status="ACTIVE"),
        Product(id=9, sku="PROD-1009", name="Cat6 Shielded Ethernet Cable 100ft", description="High Speed Pure Copper Cable", category_id=4, supplier_id=4, unit_price=24.50, reorder_level=40, unit="rolls", status="ACTIVE"),
        Product(id=10, sku="PROD-1010", name="Heavy Duty Gel Ink Pens (Pack of 12)", description="Smooth 0.7mm Black Ink Pens", category_id=2, supplier_id=2, unit_price=14.99, reorder_level=50, unit="packs", status="ACTIVE"),
        Product(id=11, sku="PROD-1011", name="Ubiquiti UniFi 6 Pro Access Point", description="Wi-Fi 6 Dual-Band Enterprise AP", category_id=4, supplier_id=5, unit_price=179.00, reorder_level=15, unit="units", status="ACTIVE"),
        Product(id=12, sku="PROD-1012", name="Mechanical RGB Keyboard Wireless", description="Hot-Swappable Tactile Keyboard", category_id=5, supplier_id=4, unit_price=129.99, reorder_level=15, unit="units", status="ACTIVE"),
    ]
    db.add_all(prods)
    db.commit()

    # Inventory
    invs = [
        Inventory(id=1, product_id=1, warehouse_id=1, quantity=45, reserved_quantity=2),
        Inventory(id=2, product_id=1, warehouse_id=2, quantity=30, reserved_quantity=0),
        Inventory(id=3, product_id=2, warehouse_id=1, quantity=80, reserved_quantity=5),
        Inventory(id=4, product_id=2, warehouse_id=3, quantity=60, reserved_quantity=0),
        Inventory(id=5, product_id=3, warehouse_id=1, quantity=25, reserved_quantity=0),
        Inventory(id=6, product_id=4, warehouse_id=1, quantity=12, reserved_quantity=1),
        Inventory(id=7, product_id=5, warehouse_id=2, quantity=18, reserved_quantity=0),
        Inventory(id=8, product_id=6, warehouse_id=1, quantity=5, reserved_quantity=1),
        Inventory(id=9, product_id=7, warehouse_id=3, quantity=8, reserved_quantity=0),
        Inventory(id=10, product_id=8, warehouse_id=2, quantity=14, reserved_quantity=2),
        Inventory(id=11, product_id=9, warehouse_id=1, quantity=0, reserved_quantity=0),
        Inventory(id=12, product_id=11, warehouse_id=2, quantity=0, reserved_quantity=0),
    ]
    db.add_all(invs)
    db.commit()

    # Alerts
    alerts = [
        Alert(id=1, product_id=5, warehouse_id=2, alert_type="LOW_STOCK", message="Stock level (18 boxes) is below reorder threshold (30 boxes) at West Coast Hub LA", status="ACTIVE"),
        Alert(id=2, product_id=6, warehouse_id=1, alert_type="LOW_STOCK", message="Stock level (5 units) is below reorder threshold (8 units) at Central Warehouse NY", status="ACTIVE"),
        Alert(id=3, product_id=7, warehouse_id=3, alert_type="LOW_STOCK", message="Stock level (8 units) is below reorder threshold (12 units) at Midwest Center Chicago", status="ACTIVE"),
        Alert(id=4, product_id=8, warehouse_id=2, alert_type="LOW_STOCK", message="Stock level (14 units) is below reorder threshold (20 units) at West Coast Hub LA", status="ACTIVE"),
        Alert(id=5, product_id=9, warehouse_id=1, alert_type="OUT_OF_STOCK", message="Product Cat6 Shielded Ethernet Cable 100ft is completely OUT OF STOCK at Central Warehouse NY", status="ACTIVE"),
        Alert(id=6, product_id=11, warehouse_id=2, alert_type="OUT_OF_STOCK", message="Product Ubiquiti UniFi 6 Pro Access Point is completely OUT OF STOCK at West Coast Hub LA", status="ACTIVE"),
    ]
    db.add_all(alerts)
    db.commit()

    # Transactions with realistic past 7 days dates
    now = datetime.utcnow()
    txs = [
        Transaction(id=1, product_id=1, warehouse_id=1, user_id=1, transaction_type="STOCK_IN", quantity=50, reference_number="PO-2026-001", notes="Initial stock intake", transaction_date=now - timedelta(days=6)),
        Transaction(id=2, product_id=2, warehouse_id=1, user_id=3, transaction_type="STOCK_IN", quantity=100, reference_number="PO-2026-004", notes="Bulk peripheral intake", transaction_date=now - timedelta(days=5)),
        Transaction(id=3, product_id=1, warehouse_id=1, user_id=2, transaction_type="STOCK_OUT", quantity=5, reference_number="SO-2026-089", notes="Dispatched to IT team", transaction_date=now - timedelta(days=4)),
        Transaction(id=4, product_id=2, warehouse_id=1, user_id=2, transaction_type="STOCK_OUT", quantity=20, reference_number="SO-2026-092", notes="Fulfillment for engineering", transaction_date=now - timedelta(days=3)),
        Transaction(id=5, product_id=5, warehouse_id=2, user_id=3, transaction_type="STOCK_OUT", quantity=22, reference_number="SO-2026-104", notes="Stationery distribution", transaction_date=now - timedelta(days=2)),
        Transaction(id=6, product_id=6, warehouse_id=1, user_id=2, transaction_type="STOCK_OUT", quantity=3, reference_number="SO-2026-112", notes="Hardware allocation", transaction_date=now - timedelta(days=1)),
        Transaction(id=7, product_id=10, warehouse_id=1, user_id=1, transaction_type="STOCK_IN", quantity=40, reference_number="PO-2026-015", notes="Pens intake", transaction_date=now),
    ]
    db.add_all(txs)
    db.commit()
    logger.info("Database seeding completed successfully.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB tables
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_initial_sqlite_data(db)
    finally:
        db.close()
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Production-grade Smart Inventory Management System REST APIs with Role-Based Access Control and MySQL support.",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(categories_router)
app.include_router(suppliers_router)
app.include_router(warehouses_router)
app.include_router(products_router)
app.include_router(inventory_router)
app.include_router(transactions_router)
app.include_router(alerts_router)
app.include_router(dashboard_router)

# Serve Frontend Static Files
frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend"))

if os.path.exists(frontend_dir):
    app.mount("/css", StaticFiles(directory=os.path.join(frontend_dir, "css")), name="css")
    app.mount("/js", StaticFiles(directory=os.path.join(frontend_dir, "js")), name="js")

    @app.get("/")
    def read_root():
        return FileResponse(os.path.join(frontend_dir, "index.html"))

    @app.get("/{page}.html")
    def read_page(page: str):
        file_path = os.path.join(frontend_dir, f"{page}.html")
        if os.path.exists(file_path):
            return FileResponse(file_path)
        return JSONResponse(status_code=404, content={"detail": "Page not found"})
