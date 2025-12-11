from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse
from app.models.product import Product
from app.models.stock_item import StockItem
from app.models.order import Order
from app.models.user import User
from app.api.routes_auth import get_current_user

router = APIRouter()

def check_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав для выполнения операции"
        )
    return current_user

# CRUD для товаров
@router.post("/admin/products", response_model=ProductResponse, dependencies=[Depends(check_admin)])
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db)
):
    # Проверяем, существует ли уже товар с таким SKU
    existing_product = db.query(Product).filter(Product.sku == product_data.sku).first()
    if existing_product:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Товар с таким артикулом уже существует"
        )
    
    db_product = Product(
        name=product_data.name,
        description=product_data.description,
        price=product_data.price,
        sku=product_data.sku,
        is_active=product_data.is_active
    )
    
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    
    # Создаем запись в StockItem с нулевым остатком
    stock_item = StockItem(
        product_id=db_product.id,
        quantity=0
    )
    db.add(stock_item)
    db.commit()
    
    return db_product

@router.put("/admin/products/{product_id}", response_model=ProductResponse, dependencies=[Depends(check_admin)])
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: Session = Depends(get_db)
):
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Товар не найден")
    
    # Обновляем поля товара
    if product_data.name is not None:
        db_product.name = product_data.name
    if product_data.description is not None:
        db_product.description = product_data.description
    if product_data.price is not None:
        db_product.price = product_data.price
    if product_data.sku is not None:
        db_product.sku = product_data.sku
    if product_data.is_active is not None:
        db_product.is_active = product_data.is_active
    
    db.commit()
    db.refresh(db_product)
    
    return db_product

@router.delete("/admin/products/{product_id}", dependencies=[Depends(check_admin)])
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Товар не найден")
    
    db.delete(db_product)
    db.commit()
    
    return {"message": "Товар успешно удален"}

# Управление остатками
@router.post("/admin/stock", dependencies=[Depends(check_admin)])
def update_stock(
    product_id: int,
    quantity: int,
    db: Session = Depends(get_db)
):
    stock_item = db.query(StockItem).filter(StockItem.product_id == product_id).first()
    if not stock_item:
        raise HTTPException(status_code=404, detail="Запись об остатках не найдена")
    
    stock_item.quantity = quantity
    db.commit()
    
    return {"message": f"Остаток товара {product_id} обновлен до {quantity}"}

# Просмотр всех заказов
@router.get("/admin/orders", dependencies=[Depends(check_admin)])
def get_all_orders(db: Session = Depends(get_db)):
    orders = db.query(Order).all()
    result = []
    for order in orders:
        items = []
        for order_item in order.items:
            items.append({
                "id": order_item.id,
                "product_id": order_item.product_id,
                "quantity": order_item.quantity,
                "price": order_item.price
            })
        
        result.append({
            "id": order.id,
            "user_id": order.user_id,
            "status": order.status,
            "total_amount": order.total_amount,
            "created_at": order.created_at,
            "paid_at": order.paid_at,
            "payment_status": order.payment_status,
            "payment_reference": order.payment_reference,
            "items": items
        })
    
    return result

# Изменение статуса заказа
@router.patch("/admin/orders/{order_id}", dependencies=[Depends(check_admin)])
def update_order_status(
    order_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    
    # Проверяем, допустим ли статус
    allowed_statuses = ["created", "paid", "cancelled"]
    if status not in allowed_statuses:
        raise HTTPException(status_code=400, detail="Недопустимый статус заказа")
    
    order.status = status
    if status == "paid":
        order.payment_status = "success"
    elif status == "cancelled":
        order.payment_status = "failed"
    
    db.commit()
    db.refresh(order)
    
    return {"message": f"Статус заказа {order_id} обновлен до {status}"}