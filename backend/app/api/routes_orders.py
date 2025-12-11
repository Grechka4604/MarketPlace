from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.order import OrderCreateRequest, OrderResponse
from app.models.order import Order, OrderItem
from app.models.user import User
from app.models.product import Product
from app.models.stock_item import StockItem
from app.api.routes_auth import get_current_user
from decimal import Decimal

router = APIRouter()

@router.post("/orders", response_model=OrderResponse)
def create_order(
    order_data: OrderCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Проверяем наличие товаров на складе
    for item in order_data.items:
        stock_item = db.query(StockItem).filter(StockItem.product_id == item.product_id).first()
        if not stock_item or stock_item.quantity < item.quantity:
            raise HTTPException(
                status_code=status.HTTP_40_BAD_REQUEST,
                detail=f"Недостаточно товара {item.product_id} на складе"
            )
    
    # Вычисляем общую сумму заказа
    total_amount = Decimal('0')
    for item in order_data.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if product:
            total_amount += product.price * item.quantity
    
    # Создаем заказ
    db_order = Order(
        user_id=current_user.id,
        status="created",
        total_amount=total_amount,
        payment_status="pending"
    )
    
    db.add(db_order)
    db.flush()  # Получаем ID заказа для создания позиций
    
    # Создаем позиции заказа и уменьшаем остатки на складе
    order_items = []
    for item in order_data.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if product:
            order_item = OrderItem(
                order_id=db_order.id,
                product_id=item.product_id,
                quantity=item.quantity,
                price=product.price
            )
            db.add(order_item)
            order_items.append(order_item)
            
            # Уменьшаем остаток на складе
            stock_item = db.query(StockItem).filter(StockItem.product_id == item.product_id).first()
            if stock_item:
                stock_item.quantity -= item.quantity
    
    db.commit()
    db.refresh(db_order)
    
    # Обновляем позиции заказа с информацией о товарах
    order_items_with_details = []
    for item in order_items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        item_response = OrderItemResponse(
            id=item.id,
            product_id=item.product_id,
            quantity=item.quantity,
            price=item.price,
            total=item.quantity * item.price
        )
        order_items_with_details.append(item_response)
    
    # Возвращаем созданный заказ
    return OrderResponse(
        id=db_order.id,
        user_id=db_order.user_id,
        status=db_order.status,
        total_amount=db_order.total_amount,
        created_at=db_order.created_at,
        paid_at=db_order.paid_at,
        payment_status=db_order.payment_status,
        payment_reference=db_order.payment_reference,
        items=order_items_with_details
    )

@router.get("/orders", response_model=list[OrderResponse])
def get_user_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    orders = db.query(Order).filter(Order.user_id == current_user.id).all()
    result = []
    for order in orders:
        items = []
        for order_item in order.items:
            item = OrderItemResponse(
                id=order_item.id,
                product_id=order_item.product_id,
                quantity=order_item.quantity,
                price=order_item.price,
                total=order_item.quantity * order_item.price
            )
            items.append(item)
        
        order_response = OrderResponse(
            id=order.id,
            user_id=order.user_id,
            status=order.status,
            total_amount=order.total_amount,
            created_at=order.created_at,
            paid_at=order.paid_at,
            payment_status=order.payment_status,
            payment_reference=order.payment_reference,
            items=items
        )
        result.append(order_response)
    
    return result

@router.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id, Order.user_id == current_user.id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    
    items = []
    for order_item in order.items:
        item = OrderItemResponse(
            id=order_item.id,
            product_id=order_item.product_id,
            quantity=order_item.quantity,
            price=order_item.price,
            total=order_item.quantity * order_item.price
        )
        items.append(item)
    
    return OrderResponse(
        id=order.id,
        user_id=order.user_id,
        status=order.status,
        total_amount=order.total_amount,
        created_at=order.created_at,
        paid_at=order.paid_at,
        payment_status=order.payment_status,
        payment_reference=order.payment_reference,
        items=items
    )

@router.post("/orders/{order_id}/pay")
def pay_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id, Order.user_id == current_user.id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    
    if order.payment_status == "success":
        raise HTTPException(status_code=400, detail="Заказ уже оплачен")
    
    # Имитация оплаты
    order.payment_status = "success"
    order.status = "paid"
    order.paid_at = db.query(db.func.now()).scalar()
    
    db.commit()
    db.refresh(order)
    
    return {"message": "Заказ успешно оплачен", "order_id": order.id}