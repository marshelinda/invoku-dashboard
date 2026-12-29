from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from core.database import Base


class ProductRequest(Base):
    __tablename__ = "product_requests"

    id = Column(Integer, primary_key=True, index=True)
    request_code = Column(String(30), unique=True, index=True, nullable=False)  # e.g. REQ-1001
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    username = Column(String(100), nullable=False)

    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    product_name = Column(String(200), nullable=False)
    sku = Column(String(100), nullable=False)
    category = Column(String(100), default="-")

    quantity = Column(Integer, nullable=False)
    note = Column(Text, default="")
    status = Column(String(30), default="Pending", nullable=False)  # Pending | Approved | Rejected | Completed
    rejection_reason = Column(Text, nullable=True)
    fulfilled_tx_id = Column(Integer, ForeignKey("transactions.id"), nullable=True)
    history = Column(JSON, default=list)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())