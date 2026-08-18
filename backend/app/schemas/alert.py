from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class AlertOut(BaseModel):
    id: int
    product_id: int
    warehouse_id: int
    alert_type: str # LOW_STOCK, OUT_OF_STOCK
    message: str
    status: str # ACTIVE, RESOLVED
    created_at: datetime
    resolved_at: Optional[datetime] = None
    product_name: Optional[str] = None
    product_sku: Optional[str] = None
    warehouse_name: Optional[str] = None

    class Config:
        from_attributes = True
