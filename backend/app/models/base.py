from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import declarative_base
from sqlalchemy import MetaData

# Используем кастомную метадату с установленным конвенциональным именованием
convention = {
    "ix": 'ix_%(column_0_label)s',
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s"
}

metadata = MetaData(naming_convention=convention)
Base = declarative_base(metadata=metadata)

# Импортируем все модели здесь, чтобы они были зарегистрированы до создания связей
from . import product
from . import stock_item
from . import user
from . import order


# Обеспечиваем, что все модели будут доступны для миграций
__all__ = ['Base', 'Product', 'StockItem', 'User', 'Order']