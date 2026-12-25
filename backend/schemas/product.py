from pydantic import BaseModel, Field, ConfigDict
from decimal import Decimal
from datetime import datetime


class ProductBase(BaseModel):

    name: str = Field(min_length=1, max_length=150)
    sku: str = Field(min_length=1, max_length=50)
    category: str = Field(min_length=1, max_length=100)

    purchase_price: Decimal = Field(
        ge=0, max_digits=12, decimal_places=2
    )

    selling_price: Decimal = Field(
        gt=0, max_digits=12, decimal_places=2
    )

    quantity: int = Field(default=0, ge=0)
    low_stock_limit: int = Field(default=5, ge=0)


class ProductCreate(ProductBase):
    pass


class ProductUpdate(ProductBase):
    pass


class ProductResponse(ProductBase):

    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)