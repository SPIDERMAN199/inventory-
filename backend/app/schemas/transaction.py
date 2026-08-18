from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class TransactionOut(BaseModel):
    id: int
    product_id: int
    warehouse_id: int
    user_id: int
    transaction_type: str # STOCK_IN, STOCK_OUT, ADJUSTMENT, TRANSFER
    quantity: int
    reference_number: str
    notes: Optional[str] = None
    transaction_date: datetime
    product_name: Optional[str] = None
    product_sku: Optional[str] = None
    warehouse_name: Optional[str] = None
    user_name: Optional[str] = None

    class Config:
        from_attributes = True
