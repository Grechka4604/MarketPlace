from sqlalchemy import Column, Integer, ForeignKey, Integer as SqlInteger
from sqlalchemy.orm import relationship
from app.models.base import Base

class StockItem(Base):
    __tablename__ = "stock_items"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(SqlInteger, default=0)  # Количество на складе

    # Связь с Product
    product = relationship("Product", back_populates="stock_item")