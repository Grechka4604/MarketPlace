from sqlalchemy import Column, Integer, String, Text, Numeric, Boolean, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    price = Column(Numeric(precision=10, scale=2), nullable=False)
    sku = Column(String, unique=True, nullable=False)  # Артикул
    is_active = Column(Boolean, default=True)
    image_url = Column(String, nullable=True)  # Путь к изображению
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Связь с StockItem
    stock_item = relationship("StockItem", back_populates="product", uselist=False, cascade="all, delete-orphan")