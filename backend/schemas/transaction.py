from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime

class TransactionCreate(BaseModel):
    product_id: int = Field(..., gt=0)
    type: Literal["IN", "OUT"]
    quantity: int = Field(..., gt=0)
    note: Optional[str] = Field(None, max_length=255)

class TransactionResponse(BaseModel):
    id: int
    product_id: int
    user_id: Optional[int] = None
    type: str
    quantity: int
    note: Optional[str] = None
    created_at: datetime
    product_name: Optional[str] = None
    product_sku: Optional[str] = None
    username: Optional[str] = None

    class Config:
        from_attributes = True