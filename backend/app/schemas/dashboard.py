from typing import List, Dict, Any
from pydantic import BaseModel

class DashboardSummary(BaseModel):
    total_products: int
    total_suppliers: int
    total_warehouses: int
    total_inventory_units: int
    low_stock_count: int
    out_of_stock_count: int
    today_transactions_count: int

class CategoryDistribution(BaseModel):
    category_id: int
    category_name: str
    product_count: int
    total_stock: int

class StockMovementPoint(BaseModel):
    date: str
    stock_in: int
    stock_out: int

class WarehouseStat(BaseModel):
    warehouse_id: int
    warehouse_name: str
    product_count: int
    total_stock: int

class LowStockProductItem(BaseModel):
    product_id: int
    product_sku: str
    product_name: str
    warehouse_name: str
    available_quantity: int
    reorder_level: int
    stock_status: str
