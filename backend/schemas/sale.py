from pydantic import BaseModel, Field, ConfigDict
from decimal import Decimal
from datetime import datetime
from typing import Literal


class SaleItemCreate(BaseModel):

    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class SaleCreate(BaseModel):

    customer_name: str = Field(
        min_length=1, max_length=150
    )

    customer_phone: str | None = Field(
        default=None, max_length=20
    )

    payment_method: Literal[
        "Cash", "UPI", "Card"
    ] = "Cash"

    items: list[SaleItemCreate] = Field(
        min_length=1
    )


class SaleItemResponse(BaseModel):

    id: int
    product_id: int
    product_name: str
    quantity: int
    purchase_price: Decimal
    selling_price: Decimal
    subtotal: Decimal
    profit: Decimal

    model_config = ConfigDict(
        from_attributes=True
    )


class SaleResponse(BaseModel):

    id: int
    invoice_number: str
    customer_name: str
    customer_phone: str | None
    total_amount: Decimal
    total_profit: Decimal
    payment_method: str
    created_at: datetime

    items: list[SaleItemResponse]

    model_config = ConfigDict(
        from_attributes=True
    )