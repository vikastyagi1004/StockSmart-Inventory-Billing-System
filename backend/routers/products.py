from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError

from backend.database import get_db
from backend.models.product import Product
from backend.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse
)

router = APIRouter(
    prefix="/api/products",
    tags=["Products"]
)


# Add Product
@router.post("/", response_model=ProductResponse, status_code=201)
def add_product(
    product: ProductCreate,
    db: Session = Depends(get_db)
):

    new_product = Product(**product.model_dump())

    try:
        db.add(new_product)
        db.commit()
        db.refresh(new_product)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Product SKU already exists"
        )

    return new_product


# Get All Products
@router.get("/", response_model=list[ProductResponse])
def get_products(db: Session = Depends(get_db)):

    return db.query(Product).order_by(
        Product.id.desc()
    ).all()


# Search Products
@router.get("/search", response_model=list[ProductResponse])
def search_products(
    keyword: str,
    db: Session = Depends(get_db)
):

    return db.query(Product).filter(
        or_(
            Product.name.contains(keyword, autoescape=True),
            Product.category.contains(keyword, autoescape=True),
            Product.sku.contains(keyword, autoescape=True)
        )
    ).all()


# Low Stock Products
@router.get("/low-stock", response_model=list[ProductResponse])
def low_stock_products(db: Session = Depends(get_db)):

    return db.query(Product).filter(
        Product.quantity <= Product.low_stock_limit
    ).all()


# Get Single Product
@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    db: Session = Depends(get_db)
):

    product = db.get(Product, product_id)

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product


# Update Product
@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    updated_product: ProductUpdate,
    db: Session = Depends(get_db)
):

    product = db.get(Product, product_id)

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    for key, value in updated_product.model_dump().items():
        setattr(product, key, value)

    try:
        db.commit()
        db.refresh(product)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Product SKU already exists"
        )

    return product


# Delete Product
@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
):

    product = db.get(Product, product_id)

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    db.delete(product)
    db.commit()

    return {
        "message": "Product deleted successfully"
    }