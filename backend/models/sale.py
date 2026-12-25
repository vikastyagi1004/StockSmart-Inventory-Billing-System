from sqlalchemy import (
    Column, Integer, String, Numeric,
    DateTime, ForeignKey
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.database import Base


class Sale(Base):

    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)

    invoice_number = Column(
        String(50), unique=True, nullable=False
    )

    customer_name = Column(String(150), nullable=False)
    customer_phone = Column(String(20), nullable=True)

    total_amount = Column(Numeric(12, 2), nullable=False)
    total_profit = Column(Numeric(12, 2), nullable=False)

    payment_method = Column(String(30), nullable=False)

    created_at = Column(
        DateTime, server_default=func.now()
    )

    items = relationship(
        "SaleItem",
        back_populates="sale",
        cascade="all, delete-orphan"
    )


class SaleItem(Base):

    __tablename__ = "sale_items"

    id = Column(Integer, primary_key=True, index=True)

    sale_id = Column(
        Integer,
        ForeignKey("sales.id"),
        nullable=False
    )

    product_id = Column(Integer, nullable=False)

    product_name = Column(String(150), nullable=False)

    quantity = Column(Integer, nullable=False)

    purchase_price = Column(Numeric(12, 2), nullable=False)

    selling_price = Column(Numeric(12, 2), nullable=False)

    subtotal = Column(Numeric(12, 2), nullable=False)

    profit = Column(Numeric(12, 2), nullable=False)

    sale = relationship(
        "Sale",
        back_populates="items"
    )