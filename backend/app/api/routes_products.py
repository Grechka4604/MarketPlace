from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse
from app.models.product import Product
from app.models.stock_item import StockItem

router = APIRouter()

@router.get("/products", response_model=list[ProductResponse])
def get_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    products = db.query(Product).filter(Product.is_active == True).offset(skip).limit(limit).all()
    return products

@router.get("/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id, Product.is_active == True).first()
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")
    return product

# Добавляем эндпоинт для получения остатков
@router.get("/products/{product_id}/stock")
def get_product_stock(product_id: int, db: Session = Depends(get_db)):
    stock_item = db.query(StockItem).filter(StockItem.product_id == product_id).first()
    if not stock_item:
        return {"quantity": 0}
    return {"quantity": stock_item.quantity}