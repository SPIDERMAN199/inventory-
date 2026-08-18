# Smart Inventory Management System

A production-grade, full-stack **Smart Inventory Management System** built with Python (FastAPI), SQLAlchemy ORM, Pydantic, MySQL 8+, JWT Authentication, HTML5, Vanilla CSS3, and JavaScript (Fetch API + Chart.js).

Designed for business inventory tracking across multiple warehouses, supplier management, atomic stock movements (Stock-In, Stock-Out, Adjustment, Warehouse Transfers), automated low-stock alerts, complete transaction audit history, and real-time dashboard analytics.

---

## 🌟 Key Features

* **Authentication & Role-Based Access Control (RBAC)**: Secure JWT authentication with role enforcement across `Admin`, `Manager`, and `Staff`.
* **Product Catalog & Category Management**: Full CRUD operations, SKU uniqueness enforcement, category & supplier associations, price & reorder level validation.
* **Supplier & Warehouse Directory**: Manage vendor details, contact information, warehouse locations, stock unit distribution, and soft deactivation.
* **Real-Time Stock Operations**:
  * **Stock In**: Increase inventory, log `STOCK_IN` transaction, evaluate alert resolution.
  * **Stock Out**: Prevent negative stock, validate available quantity (`quantity - reserved_quantity`), log `STOCK_OUT` transaction.
  * **Stock Adjustment**: Reconcile physical inventory counts with required audit reasons.
  * **Inter-Warehouse Transfer**: Atomically transfer stock from Source Warehouse to Destination Warehouse in a single database transaction.
* **Automated Low-Stock Alert System**: Real-time evaluation triggering `LOW_STOCK` or `OUT_OF_STOCK` alerts when stock falls below reorder levels, preventing duplicate active alerts and auto-resolving when stock is replenished.
* **Transaction History & Audit Trail**: Comprehensive immutability logging of every stock movement with reference numbers, timestamps, and user accountability.
* **Interactive SaaS Dashboard**: Live KPI cards and Chart.js visual analytics (7-day stock movement, category breakdown, warehouse stock distribution, low stock watchlist).

---

## 🛠️ Technology Stack

| Layer | Technologies Used |
|---|---|
| **Backend Framework** | Python 3.11+, FastAPI, Uvicorn |
| **ORM & Database Client** | SQLAlchemy 2.0+, PyMySQL, SQLite (dev fallback) |
| **Data Validation** | Pydantic v2, Pydantic-Settings |
| **Security & Auth** | JWT (python-jose), Passlib, Bcrypt password hashing |
| **Database** | MySQL 8.0+ (Relational design, FKs, Indexes, Constraints) |
| **Frontend UI** | HTML5, Vanilla CSS3 (Custom SaaS Design System), JavaScript (ES6+ Fetch API) |
| **Data Visualization** | Chart.js CDN |
| **Testing** | Pytest, HTTPX TestClient |

---

## 🏗️ System Architecture

```text
  [ Web Browser / Mobile ]
            │
            ▼ (HTTP / REST APIs - Fetch API + JSON)
  [ FastAPI REST Server (Port 8000) ]
            │
            ├── OAuth2 / JWT Auth Middleware
            ├── Pydantic Input Validation
            ├── Business Logic Services (Inventory, Alert, Dashboard)
            │
            ▼ (SQLAlchemy ORM)
  [ MySQL 8+ Database / SQLite ]
```

---

## 🔑 Demo Account Credentials

| Role | Email Address | Password | Permissions |
|---|---|---|---|
| **Admin** | `admin@example.com` | `Admin@123` | Full access: Users, Products, Suppliers, Warehouses, Inventory, Alerts |
| **Manager** | `manager@example.com` | `Manager@123` | Manage Products, Suppliers, Warehouses, Inventory & Alerts |
| **Staff** | `staff@example.com` | `Staff@123` | View Catalog, Perform Stock In / Out / Transfers, View History |

---

## 🚀 Quick Start & Installation

### 1. Clone & Set Up Repository
```bash
git clone <repository-url>
cd smart-inventory-management
```

### 2. Set Up Virtual Environment & Dependencies
```bash
python -m venv backend/venv

# Activate on Windows
backend\venv\Scripts\activate

# Install requirements
pip install -r backend/requirements.txt
```

### 3. Database Configuration
Copy `.env.example` to `.env` inside `backend/`:
```bash
cp backend/.env.example backend/.env
```

#### Option A: MySQL Database (Production / Standard)
1. Ensure MySQL 8 service is running.
2. Execute schema & seed scripts:
   ```bash
   mysql -u root -p < database/schema.sql
   mysql -u root -p < database/seed.sql
   ```
3. Update `DATABASE_URL` in `backend/.env`:
   ```ini
   DATABASE_URL=mysql+pymysql://root:password@localhost:3306/smart_inventory
   ```

#### Option B: SQLite Database (Zero-Config Out-of-the-Box Development)
If MySQL is not installed locally, the backend automatically falls back to `sqlite:///./smart_inventory.db` and auto-seeds initial demo data on boot!

### 4. Run Backend Server
```bash
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
- API Endpoint: `http://127.0.0.1:8000`
- Interactive OpenAPI Docs: `http://127.0.0.1:8000/docs`
- ReDoc API Docs: `http://127.0.0.1:8000/redoc`

### 5. Access Frontend Application
Open `http://127.0.0.1:8000/login.html` or `frontend/login.html` in your web browser.

---

## 🧪 Running Automated Tests

Run the Pytest suite covering Auth, Products, Inventory, Transactions, and RBAC:
```bash
pytest -v tests
```

---

## 🧠 How This Project Works (Viva & Interview Guide)

When presenting this project during a technical interview or project viva, explain the end-to-end flow as follows:

```text
User Action (UI) ──► Fetch API Call ──► FastAPI Router ──► Pydantic Schema ──► Service Layer ──► SQLAlchemy ORM ──► MySQL DB
                                                                                                                      │
JSON Response Display ◄── Global Error Handler ◄── Database Transaction Commit ◄─────────────────────────────────────────────┘
```

1. **Authentication Flow**:
   - User submits email & password on `login.html`.
   - `POST /api/auth/login` verifies password using `passlib` (Bcrypt hash).
   - Server returns a signed JWT token containing `sub` (User ID) and `role`.
   - Frontend stores JWT in `localStorage` and attaches `Authorization: Bearer <token>` to all subsequent Fetch requests.

2. **Inventory Stock Movement & Atomicity**:
   - When performing a **Warehouse Transfer** (`Warehouse A` -> `Warehouse B`), `inventory_service.py` runs a single atomic database transaction.
   - It checks available stock at Source (`available_quantity >= transfer_qty`).
   - If valid, it decrements Source inventory, increments Destination inventory, creates outgoing and incoming transaction logs, and evaluates low-stock alerts for both warehouses. If any step fails, the entire transaction rolls back (`ROLLBACK`).

3. **Automated Alert Recalculation**:
   - Whenever inventory changes, `alert_service.py` evaluates `available_quantity` against `reorder_level`.
   - If `available_quantity <= reorder_level`, a `LOW_STOCK` alert is created. If zero, an `OUT_OF_STOCK` alert is created.
   - If stock rises above reorder level after Stock-In, existing active alerts automatically switch to `RESOLVED`.

---

## ❓ Frequently Asked Viva / Interview Questions & Answers

**Q1: Why was FastAPI chosen instead of Flask or Django?**
> *Answer*: FastAPI offers asynchronous performance comparable to NodeJS/Go, automatic request validation using Pydantic, typed python hinting, and automatic OpenAPI Swagger documentation generation.

**Q2: How is data consistency maintained during stock operations?**
> *Answer*: Database operations use SQLAlchemy session transactions. In operations like warehouse transfers, modifications to source stock, destination stock, transaction logs, and alert triggers occur within a single `db.commit()` block, ensuring ACID compliance.

**Q3: How does Stock-Out prevent negative inventory?**
> *Answer*: The backend evaluates `available_quantity = quantity - reserved_quantity` before applying changes. If the requested quantity exceeds available stock, FastAPI immediately raises HTTP 400 Bad Request with "Insufficient available stock".

**Q4: How does JWT authentication work in this application?**
> *Answer*: Upon login, the backend issues an HS256-signed JWT token containing user ID, role, and expiration timestamp. Protected routes use FastAPI dependencies (`Depends(get_current_user)`) to decode the header token and verify privileges.

**Q5: Why soft-deactivate suppliers or warehouses instead of deleting them?**
> *Answer*: Deleting records with historical transactions breaks relational integrity and audit trails. Setting `status = INACTIVE` retains foreign key references in past transactions while hiding inactive items from new operations.
