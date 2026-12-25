from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, timedelta

from backend.database import get_db
from backend.models.product import Product
from backend.models.sale import Sale, SaleItem


router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"]
)


# Dashboard Summary
@router.get("/summary")
def dashboard_summary(
    db: Session = Depends(get_db)
):

    total_products = db.query(Product).count()

    total_stock = db.query(
        func.sum(Product.quantity)
    ).scalar() or 0

    total_sales = db.query(Sale).count()

    total_revenue = db.query(
        func.sum(Sale.total_amount)
    ).scalar() or 0

    total_profit = db.query(
        func.sum(Sale.total_profit)
    ).scalar() or 0

    low_stock_products = db.query(Product).filter(
        Product.quantity <= Product.low_stock_limit
    ).count()

    inventory_value = db.query(
        func.sum(
            Product.purchase_price * Product.quantity
        )
    ).scalar() or 0

    today = date.today()

    today_revenue = db.query(
        func.sum(Sale.total_amount)
    ).filter(
        func.date(Sale.created_at) == today
    ).scalar() or 0

    today_sales = db.query(Sale).filter(
        func.date(Sale.created_at) == today
    ).count()

    return {
        "total_products": total_products,
        "total_stock": int(total_stock),
        "total_sales": total_sales,
        "total_revenue": float(total_revenue),
        "total_profit": float(total_profit),
        "low_stock_products": low_stock_products,
        "inventory_value": float(inventory_value),
        "today_revenue": float(today_revenue),
        "today_sales": today_sales
    }


# Last 7 Days Sales
@router.get("/daily-sales")
def daily_sales(
    db: Session = Depends(get_db)
):

    today = date.today()
    start_date = today - timedelta(days=6)

    results = db.query(
        func.date(Sale.created_at).label("day"),
        func.sum(Sale.total_amount).label("revenue"),
        func.sum(Sale.total_profit).label("profit"),
        func.count(Sale.id).label("orders")
    ).filter(
        func.date(Sale.created_at) >= start_date,
        func.date(Sale.created_at) <= today
    ).group_by(
        func.date(Sale.created_at)
    ).all()

    sales_map = {
        str(row.day): row
        for row in results
    }

    data = []

    for i in range(7):

        current_date = start_date + timedelta(days=i)

        row = sales_map.get(str(current_date))

        data.append({
            "date": str(current_date),
            "day": current_date.strftime("%a"),
            "revenue": float(row.revenue) if row else 0,
            "profit": float(row.profit) if row else 0,
            "orders": int(row.orders) if row else 0
        })

    return data


# Monthly Sales
@router.get("/monthly-sales")
def monthly_sales(
    db: Session = Depends(get_db)
):

    current_year = date.today().year

    results = db.query(
        func.month(Sale.created_at).label("month"),
        func.sum(Sale.total_amount).label("revenue"),
        func.sum(Sale.total_profit).label("profit"),
        func.count(Sale.id).label("orders")
    ).filter(
        func.year(Sale.created_at) == current_year
    ).group_by(
        func.month(Sale.created_at)
    ).all()

    sales_map = {
        int(row.month): row
        for row in results
    }

    data = []

    for month in range(1, 13):

        row = sales_map.get(month)

        data.append({
            "month": date(
                current_year, month, 1
            ).strftime("%b"),

            "revenue": float(row.revenue) if row else 0,

            "profit": float(row.profit) if row else 0,

            "orders": int(row.orders) if row else 0
        })

    return data


# Best Selling Products
@router.get("/top-products")
def top_products(
    db: Session = Depends(get_db)
):

    results = db.query(
        SaleItem.product_id,
        SaleItem.product_name,
        func.sum(
            SaleItem.quantity
        ).label("units_sold"),

        func.sum(
            SaleItem.subtotal
        ).label("revenue"),

        func.sum(
            SaleItem.profit
        ).label("profit")

    ).group_by(
        SaleItem.product_id,
        SaleItem.product_name

    ).order_by(
        func.sum(SaleItem.quantity).desc()

    ).limit(5).all()

    return [
        {
            "product_id": row.product_id,
            "product_name": row.product_name,
            "units_sold": int(row.units_sold),
            "revenue": float(row.revenue),
            "profit": float(row.profit)
        }
        for row in results
    ]


# Category Wise Inventory
@router.get("/categories")
def category_inventory(
    db: Session = Depends(get_db)
):

    results = db.query(
        Product.category,

        func.count(
            Product.id
        ).label("products"),

        func.sum(
            Product.quantity
        ).label("stock")

    ).group_by(
        Product.category
    ).all()

    return [
        {
            "category": row.category,
            "products": int(row.products),
            "stock": int(row.stock or 0)
        }
        for row in results
    ]


# Payment Method Analytics
@router.get("/payment-methods")
def payment_methods(
    db: Session = Depends(get_db)
):

    results = db.query(
        Sale.payment_method,

        func.count(
            Sale.id
        ).label("orders"),

        func.sum(
            Sale.total_amount
        ).label("revenue")

    ).group_by(
        Sale.payment_method
    ).all()

    return [
        {
            "payment_method": row.payment_method,
            "orders": int(row.orders),
            "revenue": float(row.revenue)
        }
        for row in results
    ]


# Recent Transactions
@router.get("/recent-sales")
def recent_sales(
    db: Session = Depends(get_db)
):

    sales = db.query(Sale).order_by(
        Sale.id.desc()
    ).limit(5).all()

    return [
        {
            "id": sale.id,
            "invoice_number": sale.invoice_number,
            "customer_name": sale.customer_name,
            "total_amount": float(sale.total_amount),
            "payment_method": sale.payment_method,
            "created_at": sale.created_at
        }
        for sale in sales
    ]
