from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.base import Base

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String, default="created")  # "created", "paid", "cancelled"
    total_amount = Column(Numeric(precision=10, scale=2), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    paid_at = Column(DateTime(timezone=True), nullable=True)
    payment_status = Column(String, default="pending")  # "pending", "success", "failed"
    payment_reference = Column(String, nullable=True)  # Имитация ссылки на платёж

    # Связь с User
    user = relationship("User", back_populates="orders")
    # Связь с OrderItem
    items = relationship("OrderItem", back_populates="order")


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    price = Column(Numeric(precision=10, scale=2), nullable=False)  # Цена на момент заказа

    # Связь с Order
    order = relationship("Order", back_populates="items")
    # Связь с Product
    product = relationship("Product")