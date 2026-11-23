
from contextlib import asynccontextmanager
from decimal import Decimal
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.database import Base, engine, SessionLocal
from app import models as m
from app.routers import router
from app.services.auth_service import hash_pw


# Добавление начальных данных
def seed():
    db = SessionLocal()

    try:
        # Добавление товаров
        if not db.query(m.Product).first():
            products = [
                m.Product(
                    name="Молоко 3,2%, 1 л",
                    article="ML-001",
                    price=Decimal("5.00"),
                    quantity=80,
                    min_stock=5
                ),
                m.Product(
                    name="Хлеб",
                    article="BR-001",
                    price=Decimal("2.50"),
                    quantity=40,
                    min_stock=12
                ),
                m.Product(
                    name="Сахар",
                    article="SG-001",
                    price=Decimal("3.75"),
                    quantity=75,
                    min_stock=5
                ),
                m.Product(
                    name="Соль",
                    article="SL-001",
                    price=Decimal("1.30"),
                    quantity=30,
                    min_stock=3
                )
            ]

            db.add_all(products)

        # Создание администратора
        admin = db.query(m.User).filter(
            m.User.login == "admin"
        ).first()

        if not admin:
            admin = m.Administrator(
                login="admin",
                password_hash=hash_pw("admin123")
            )

            db.add(admin)

        # Создание кассира
        cashier = db.query(m.User).filter(
            m.User.login == "cashier"
        ).first()

        if not cashier:
            cashier = m.Cashier(
                login="cashier",
                password_hash=hash_pw("cashier123")
            )
            db.add(cashier)

        # Создание владельца
        owner = db.query(m.User).filter(
            m.User.login == "owner"
        ).first()

        if not owner:
            owner = m.Owner(
                login="owner",
                password_hash=hash_pw("owner123")
            )
            db.add(owner)

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# Жизненный цикл приложения
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed()

    yield


# Создание FastAPI
app = FastAPI(
    title="RetailStock",
    lifespan=lifespan
)


# Пути к frontend
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


# Подключение API
app.include_router(router)


# Подключение статических файлов
app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)


# Главная страница
@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


# Проверка работы приложения
@app.get("/health")
def health():
    return {"message": "RetailStock API работает"}
