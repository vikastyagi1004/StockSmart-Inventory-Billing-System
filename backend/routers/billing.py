from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from decimal import Decimal
from datetime import datetime
from uuid import uuid4

from backend.database import get_db
from backend.models.product import Product
from backend.models.sale import Sale, SaleItem

from backend.schemas.sale import (
    SaleCreate,
    SaleResponse
)

from backend.services.invoice import generate_invoice


router = APIRouter(
    prefix="/api/sales",
    tags=["Billing"]
)


# Create New Sale
@router.post(
    "/",
    response_model=SaleResponse,
    status_code=201
)
def create_sale(
    sale_data: SaleCreate,
    db: Session = Depends(get_db)
):

    total_amount = Decimal("0.00")
    total_profit = Decimal("0.00")

    invoice_number = (
        "INV-"
        + datetime.now().strftime("%Y%m%d")
        + "-"
        + uuid4().hex[:12].upper()
    )

    new_sale = Sale(
        invoice_number=invoice_number,
        customer_name=sale_data.customer_name,
        customer_phone=sale_data.customer_phone,
        payment_method=sale_data.payment_method,
        total_amount=0,
        total_profit=0
    )

    try:

        # Combine duplicate product entries
        requested = {}

        for item in sale_data.items:
            requested[item.product_id] = (
                requested.get(item.product_id, 0)
                + item.quantity
            )

        db.add(new_sale)
        db.flush()

        for product_id in sorted(requested):

            quantity = requested[product_id]

            # Lock product during billing
            product = db.execute(
                select(Product)
                .where(Product.id == product_id)
                .with_for_update()
            ).scalar_one_or_none()

            if not product:
                raise HTTPException(
                    status_code=404,
                    detail=f"Product {product_id} not found"
                )

            if product.quantity < quantity:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Insufficient stock for "
                        f"{product.name}"
                    )
                )

            subtotal = (
                product.selling_price * quantity
            )

            profit = (
                product.selling_price
                - product.purchase_price
            ) * quantity

            sale_item = SaleItem(
                product_id=product.id,
                product_name=product.name,
                quantity=quantity,
                purchase_price=product.purchase_price,
                selling_price=product.selling_price,
                subtotal=subtotal,
                profit=profit
            )

            new_sale.items.append(sale_item)

            # Automatic stock deduction
            product.quantity -= quantity

            total_amount += subtotal
            total_profit += profit

        new_sale.total_amount = total_amount
        new_sale.total_profit = total_profit

        db.commit()
        db.refresh(new_sale)

        return new_sale

    except Exception:
        db.rollback()
        raise


# Get All Sales
@router.get(
    "/",
    response_model=list[SaleResponse]
)
def get_sales(
    db: Session = Depends(get_db)
):

    return db.query(Sale).options(
        selectinload(Sale.items)
    ).order_by(
        Sale.id.desc()
    ).all()


# Get Single Sale
@router.get(
    "/{sale_id}",
    response_model=SaleResponse
)
def get_sale(
    sale_id: int,
    db: Session = Depends(get_db)
):

    sale = db.get(Sale, sale_id)

    if not sale:
        raise HTTPException(
            status_code=404,
            detail="Sale not found"
        )

    return sale


# Download PDF Invoice
@router.get("/{sale_id}/invoice")
def download_invoice(
    sale_id: int,
    db: Session = Depends(get_db)
):

    sale = db.get(Sale, sale_id)

    if not sale:
        raise HTTPException(
            status_code=404,
            detail="Sale not found"
        )

    pdf = generate_invoice(sale)

    return StreamingResponse(
        pdf,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
                f'attachment; filename="{sale.invoice_number}.pdf"'
        }
    )