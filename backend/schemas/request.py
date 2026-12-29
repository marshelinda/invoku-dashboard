from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime


class RequestCreate(BaseModel):
    product_id: int
    quantity: int = Field(..., ge=1)
    note: Optional[str] = ""


class RequestReject(BaseModel):
    reason: str = Field(..., min_length=1)


class RequestOut(BaseModel):
    id: int
    request_code: str
    user_id: int
    username: str
    product_id: int
    product_name: str
    sku: str
    category: Optional[str] = "-"
    quantity: int
    note: Optional[str] = ""
    status: str
    rejection_reason: Optional[str] = None
    fulfilled_tx_id: Optional[int] = None
    history: List[Any] = []
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True