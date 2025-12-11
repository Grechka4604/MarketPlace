from pydantic import BaseModel
from typing import List, Optional
from decimal import Decimal
from datetime import datetime

class OrderItemBase(BaseModel):
    product_id: int
    quantity: int

class OrderItemRequest(OrderItemBase):
    pass

class OrderItemResponse(OrderItemBase):
    id: int
    price: Decimal
    total: Decimal  # quantity * price

    class Config:
        from_attributes = True

class OrderBase(BaseModel):
    status: str
    total_amount: Decimal
    payment_status: str

class OrderCreateRequest(BaseModel):
    items: List[OrderItemRequest]

class OrderResponse(OrderBase):
    id: int
    user_id: int
    created_at: datetime
    paid_at: Optional[datetime] = None
    payment_reference: Optional[str] = None
    items: List[OrderItemResponse]

    class Config:
        from_attributes = True