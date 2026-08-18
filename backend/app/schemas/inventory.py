from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class InventoryBase(BaseModel):
    product_id: int
    warehouse_id: int
    quantity: int = Field(..., ge=0)
    reserved_quantity: int = Field(0, ge=0)

class InventoryCreate(InventoryBase):
    pass

class StockOperation(BaseModel):
    product_id: int
    warehouse_id: int
    quantity: int = Field(..., gt=0)
    reference_number: str = Field(..., min_length=2, max_length=100)
    notes: Optional[str] = None

class StockAdjustment(BaseModel):
    product_id: int
    warehouse_id: int
    new_quantity: int = Field(..., ge=0)
    reference_number: str = Field(..., min_length=2, max_length=100)
    notes: str = Field(..., min_length=2, description="Reason for stock adjustment required")

class StockTransfer(BaseModel):
    product_id: int
    from_warehouse_id: int
    to_warehouse_id: int
    quantity: int = Field(..., gt=0)
    reference_number: str = Field(..., min_length=2, max_length=100)
    notes: Optional[str] = None

class InventoryOut(InventoryBase):
    id: int
    available_quantity: int
    last_updated: datetime
    product_name: Optional[str] = None
    product_sku: Optional[str] = None
    warehouse_name: Optional[str] = None

    class Config:
        from_attributes = True
