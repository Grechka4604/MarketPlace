# Импортируем все модели для правильной регистрации в SQLAlchemy
from . import product
from . import stock_item
from . import user
from . import order

# Также импортируем Base, чтобы она была доступна
from .base import Base

__all__ = ['Base', 'Product', 'StockItem', 'User', 'Order']