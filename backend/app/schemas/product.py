from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field
from app.schemas.category import CategoryOut
from app.schemas.supplier import SupplierOut

class ProductBase(BaseModel):
    sku: str = Field(..., min_length=2, max_length=50)
    name: str = Field(..., min_length=2, max_length=150)
    description: Optional[str] = None
    category_id: int
    supplier_id: int
    unit_price: Decimal = Field(..., ge=0)
    reorder_level: int = Field(..., ge=0)
    unit: str = Field("pcs", max_length=20)
    status: str = Field("ACTIVE", pattern="^(ACTIVE|INACTIVE)$")

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    sku: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    category_id: Optional[int] = None
    supplier_id: Optional[int] = None
    unit_price: Optional[Decimal] = Field(None, ge=0)
    reorder_level: Optional[int] = Field(None, ge=0)
    unit: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(ACTIVE|INACTIVE)$")

class ProductOut(ProductBase):
    id: int
    category: Optional[CategoryOut] = None
    supplier: Optional[SupplierOut] = None
    total_quantity: Optional[int] = 0
    available_quantity: Optional[int] = 0
    stock_status: Optional[str] = "IN_STOCK" # IN_STOCK, LOW_STOCK, OUT_OF_STOCK
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
