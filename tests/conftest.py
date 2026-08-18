import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.database import Base, get_db
from app.core.security import get_password_hash
from app.models.user import User
from app.models.category import Category
from app.models.supplier import Supplier
from app.models.warehouse import Warehouse
from app.models.product import Product

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_smart_inventory.db"

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    
    # Create test users
    admin = User(id=1, name="Test Admin", email="testadmin@example.com", password_hash=get_password_hash("Password123"), role="admin", is_active=True)
    manager = User(id=2, name="Test Manager", email="testmanager@example.com", password_hash=get_password_hash("Password123"), role="manager", is_active=True)
    staff = User(id=3, name="Test Staff", email="teststaff@example.com", password_hash=get_password_hash("Password123"), role="staff", is_active=True)
    db.add_all([admin, manager, staff])
    
    # Create test category, supplier, warehouse
    cat = Category(id=1, name="Test Category", description="Test category desc")
    supp = Supplier(id=1, name="Test Supplier", contact_person="John", email="supp@test.com", phone="123456", address="Test Addr", status="ACTIVE")
    wh1 = Warehouse(id=1, name="Warehouse Alpha", location="NYC", manager_name="Bob", contact_number="111", status="ACTIVE")
    wh2 = Warehouse(id=2, name="Warehouse Beta", location="LA", manager_name="Alice", contact_number="222", status="ACTIVE")
    db.add_all([cat, supp, wh1, wh2])
    db.commit()

    # Create test product
    prod = Product(id=1, sku="TEST-SKU-001", name="Test Widget", description="Widget", category_id=1, supplier_id=1, unit_price=100.0, reorder_level=10, unit="pcs", status="ACTIVE")
    db.add(prod)
    db.commit()
    db.close()

    yield

    Base.metadata.drop_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def admin_auth_headers(client):
    res = client.post("/api/auth/login", data={"username": "testadmin@example.com", "password": "Password123"})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def staff_auth_headers(client):
    res = client.post("/api/auth/login", data={"username": "teststaff@example.com", "password": "Password123"})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
