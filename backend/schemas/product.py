from pydantic import BaseModel, Field
from typing import Optional
from decimal import Decimal
from datetime import datetime
from schemas.category import CategoryResponse

class ProductBase(BaseModel):
    sku: str = Field(..., min_length=3, max_length=30)
    name: str = Field(..., min_length=2, max_length=150)
    category_id: int = Field(..., gt=0)
    stock: int = Field(0, ge=0)
    min_stock: int = Field(5, ge=0)
    price: Decimal = Field(..., gt=0)
    unit: str = Field("Unit", min_length=1, max_length=20)
    location: Optional[str] = Field(None, max_length=50)

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    sku: Optional[str] = Field(None, min_length=3, max_length=30)
    name: Optional[str] = Field(None, min_length=2, max_length=150)
    category_id: Optional[int] = Field(None, gt=0)
    stock: Optional[int] = Field(None, ge=0)
    min_stock: Optional[int] = Field(None, ge=0)
    price: Optional[Decimal] = Field(None, gt=0)
    unit: Optional[str] = Field(None, min_length=1, max_length=20)
    location: Optional[str] = Field(None, max_length=50)

class ProductResponse(ProductBase):
    id: int
    category: Optional[CategoryResponse] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True