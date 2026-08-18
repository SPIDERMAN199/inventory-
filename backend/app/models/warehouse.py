from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from app.core.database import Base

class Warehouse(Base):
    __tablename__ = "warehouses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True, nullable=False)
    location = Column(String(200), nullable=False)
    manager_name = Column(String(100), nullable=False)
    contact_number = Column(String(30), nullable=False)
    status = Column(String(20), default="ACTIVE", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    inventory_items = relationship("Inventory", back_populates="warehouse", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="warehouse")
    alerts = relationship("Alert", back_populates="warehouse")
