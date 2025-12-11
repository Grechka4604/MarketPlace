"""add image_url column to products and initial data

Revision ID: 002
Revises: 001
Create Date: 2025-12-11 15:38:0.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade():
    # Добавляем колонку image_url к таблице products, если она не существует
    # Проверяем, существует ли колонка перед добавлением
    conn = op.get_bind()
    inspector = sa.inspect(conn)
    columns = [col['name'] for col in inspector.get_columns('products')]
    
    if 'image_url' not in columns:
        op.add_column('products', sa.Column('image_url', sa.String(), nullable=True))
    
    # Обновляем существующие записи, добавляем изображения
    op.execute(
        "UPDATE products SET image_url = '/static/images/laptop.jpg' WHERE id = 1;"
    )
    op.execute(
        "UPDATE products SET image_url = '/static/images/iphone.jpg' WHERE id = 2;"
    )
    op.execute(
        "UPDATE products SET image_url = '/static/images/ipad.jpg' WHERE id = 3;"
    )
    op.execute(
        "UPDATE products SET image_url = '/static/images/headphones.jpg' WHERE id = 4;"
    )
    op.execute(
        "UPDATE products SET image_url = '/static/images/watch.jpg' WHERE id = 5;"
    )
    
    # Обновляем цены, если они некорректны
    op.execute(
        "UPDATE products SET price = 59999.99 WHERE id = 1 AND price = 5999.99;"
    )
    op.execute(
        "UPDATE products SET price = 34990.00 WHERE id = 5 AND price = 3490.00;"
    )
    
    # Добавляем остатки для товаров, если они не существуют
    # Проверяем, есть ли записи в stock_items для наших товаров
    result = conn.execute(sa.text("SELECT COUNT(*) FROM stock_items WHERE product_id IN (1,2,3,4,5)")).fetchone()
    if result[0] == 0:
        op.execute(
            "INSERT INTO stock_items (product_id, quantity) VALUES "
            "(1, 15), (2, 20), (3, 12), (4, 25), (5, 18);"
        )


def downgrade():
    # Удаляем колонку image_url из таблицы products
    op.drop_column('products', 'image_url')