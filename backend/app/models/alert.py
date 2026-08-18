from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from app.core.database import Base

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id", ondelete="CASCADE"), nullable=False, index=True)
    alert_type = Column(String(20), nullable=False, index=True) # LOW_STOCK, OUT_OF_STOCK
    message = Column(Text, nullable=False)
    status = Column(String(20), default="ACTIVE", nullable=False, index=True) # ACTIVE, RESOLVED
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    resolved_at = Column(DateTime, nullable=True)

    product = relationship("Product", back_populates="alerts")
    warehouse = relationship("Warehouse", back_populates="alerts")
