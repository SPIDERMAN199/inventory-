from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class WarehouseBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    location: str = Field(..., min_length=3, max_length=200)
    manager_name: str = Field(..., min_length=2, max_length=100)
    contact_number: str = Field(..., min_length=5, max_length=30)
    status: str = Field("ACTIVE", pattern="^(ACTIVE|INACTIVE)$")

class WarehouseCreate(WarehouseBase):
    pass

class WarehouseUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    manager_name: Optional[str] = None
    contact_number: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(ACTIVE|INACTIVE)$")

class WarehouseOut(WarehouseBase):
    id: int
    product_count: Optional[int] = 0
    total_stock: Optional[int] = 0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
