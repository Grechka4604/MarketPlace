# MarketPlace - Интернет-магазин

Это учебный проект интернет-магазина, реализованный с использованием Python (FastAPI), PostgreSQL и фронтенда на HTML/CSS/JavaScript.

## Описание

Интернет-магазин предоставляет следующие возможности:
- Просмотр каталога товаров (публичный доступ)
- Регистрация и аутентификация пользователей
- Создание и просмотр заказов
- Управление товарами и остатками (административный интерфейс)
- Имитация безналичной оплаты

## Технологический стек

- **Бэкенд**: Python 3.12+, FastAPI
- **База данных**: PostgreSQL
- **ORM**: SQLAlchemy
- **Аутентификация**: JWT
- **Фронтенд**: HTML, CSS, JavaScript (без фреймворков)

## Установка и запуск

### Подготовка

1. Установите Python 3.12+ и PostgreSQL

2. Склонируйте репозиторий:
   ```bash
   git clone <URL_РЕПОЗИТОРИЯ>
   cd marketplace
   ```

3. Создайте виртуальное окружение и установите зависимости:
   ```bash
   python -m venv venv
   source venv/bin/activate  # На Windows: venv\Scripts\activate
   pip install fastapi uvicorn sqlalchemy psycopg2-binary python-jose[cryptography] passlib[bcrypt] python-multipart pydantic-settings
   ```

4. Создайте файл `.env` на основе `.env.example`:
   ```bash
   cp .env.example .env
   ```
   
   Отредактируйте `.env`, указав параметры подключения к вашей базе данных:
   ```
   DATABASE_URL=postgresql://username:password@localhost:5432/marketplace_db
   JWT_SECRET_KEY=your-secret-key-here
   JWT_ALGORITHM=HS256
   JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```

### Настройка базы данных

1. Примените миграции базы данных:
   ```bash
   # Запустите сервер FastAPI, чтобы автоматически создать таблицы
   uvicorn app.main:app --reload
   ```

2. Или вручную создайте таблицы:
   ```python
   from backend.app.db.base import engine
   from backend.app.models import user, product, order, stock_item
   
   # Создание всех таблиц
   from backend.app.db.base import Base
   Base.metadata.create_all(bind=engine)
   ```

### Запуск бэкенда

```bash
uvicorn backend.app.main:app --reload
```

После запуска API будет доступен по адресу: `http://localhost:8000`

Документация API: `http://localhost:8000/docs`

### Запуск фронтенда

Фронтенд реализован как статические файлы и может быть запущен несколькими способами:

1. Через локальный сервер:
   ```bash
   cd frontend
   python -m http.server 8080
   ```
   
   Затем откройте в браузере: `http://localhost:8080`

2. Или откройте файл `frontend/index.html` напрямую в браузере (обратите внимание, что при этом могут возникнуть проблемы с CORS при запросах к API)

### Примеры использования

1. **Публичный доступ**:
   - Просмотр каталога товаров: `GET /api/products`
   - Просмотр деталей товара: `GET /api/products/{id}`

2. **Регистрация пользователя**:
   ```
   POST /api/auth/register
   {
     "email": "user@example.com",
     "password": "password123",
     "full_name": "Иван Иванов"
   }
   ```

3. **Аутентификация**:
   ```
   POST /api/auth/login
   {
     "email": "user@example.com",
     "password": "password123"
   }
   ```

4. **Создание заказа** (требует аутентификации):
   ```
   POST /api/orders
   {
     "items": [
       {
         "product_id": 1,
         "quantity": 2
       }
     ]
   }
   ```

## Структура проекта

```
.
├── backend/                 # Бэкенд на FastAPI
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # Точка входа приложения
│   │   ├── api/             # API маршруты
│   │   ├── core/            # Конфигурация и безопасность
│   │   ├── db/              # Работа с базой данных
│   │   ├── models/          # Модели SQLAlchemy
│   │   ├── schemas/         # Pydantic схемы
│   │   └── services/        # Бизнес-логика
│   ├── alembic/             # Миграции базы данных
│   │   ├── env.py
│   │   └── versions/        # Файлы миграций
│   │       ├── 001_initial_migration.py
│   │       └── 002_add_image_url_and_sample_data.py
│   ├── static/              # Статические файлы (изображения товаров)
│   │   └── images/
│   └── alembic.ini         # Конфигурация Alembic
├── frontend/                # Фронтенд
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│   │   └── main.js
├── docker-compose.yml       # Конфигурация для запуска с Docker
├── Dockerfile.backend       # Dockerfile для бэкенда
├── Dockerfile.frontend      # Dockerfile для фронтенда
├── nginx.conf              # Конфигурация Nginx
├── requirements.txt        # Зависимости Python
├── .env.example            # Пример файла конфигурации
├── .gitignore
└── README.md
```

## Запуск с использованием Docker

Для запуска приложения с использованием Docker и Docker Compose:

1. Убедитесь, что у вас установлены Docker и Docker Compose

2. Соберите и запустите приложение:
   ```bash
   docker-compose up --build
   ```

3. После запуска:
   - Фронтенд будет доступен по адресу: `http://localhost:8080`
   - API будет доступен по адресу: `http://localhost:8000`
   - Документация API: `http://localhost:8000/docs`

4. Для остановки приложения нажмите `Ctrl+C`

5. Для полной остановки и удаления контейнеров:
   ```bash
   docker-compose down
   ```

## Административные функции

Для доступа к административным функциям (управление товарами, просмотр всех заказов и т.д.) создайте пользователя с ролью "admin" напрямую в базе данных:

```sql
UPDATE users SET role = 'admin' WHERE email = 'your-admin-email@example.com';
```

Административные эндпоинты:
- `POST /api/admin/products` - создание товара
- `PUT /api/admin/products/{id}` - обновление товара
- `DELETE /api/admin/products/{id}` - удаление товара
- `POST /api/admin/stock` - обновление остатков
- `GET /api/admin/orders` - просмотр всех заказов
- `PATCH /api/admin/orders/{id}` - изменение статуса заказа